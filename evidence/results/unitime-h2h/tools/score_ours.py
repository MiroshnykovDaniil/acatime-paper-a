#!/usr/bin/env python3
"""Score our GA run-* dirs: 'direct' (roomsearch output scored by score.py)
and '+roomopt' (roomsearch -> [roomfeedback] -> roomopt -> score.py).
Writes JSONL with one record per (run_dir, variant).

Usage: score_ours.py <runs_dir> <instance.xml> <meta.json> <out.jsonl>
       [--rs-time 3 --fb-time 10 --ro-time 8 --seed 1]
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Users/daniilmiroshnykov/code/dotnet/AcaTime.Common")
TOOLS = ROOT / "itc2019-benchmark" / "tools"
H2H = ROOT / "experiments/learned-search/data/unitime-h2h"
NUMPY_PY = "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3"
CONFLICTS_RE = re.compile(r"'conflicts':\s*(\d+)")
MOVED_RE = re.compile(r"\bmoved=(\d+)")
EXCLUDED = ("-sol.json", "-rs-sol.json", "-ro-sol.json", "-fb-run.json", ".sol.json")


def run_cmd(cmd, capture=False):
    p = subprocess.run(cmd, cwd=str(ROOT), text=True,
                       stdout=subprocess.PIPE if capture else None,
                       stderr=subprocess.PIPE,
                       env={**os.environ, "PYTHONPATH": str(TOOLS)})
    if p.returncode != 0:
        raise RuntimeError(f"cmd failed {p.returncode}: {' '.join(cmd)}\n{p.stderr}\n{p.stdout or ''}")
    return p.stdout if capture else ""


def parse_score(out):
    t = out.strip()
    return json.loads(t[t.find("{"):t.rfind("}") + 1])


def main():
    runs_dir = Path(sys.argv[1])
    xml_path = sys.argv[2]
    meta_path = sys.argv[3]
    out_path = sys.argv[4]
    rs_time = float(sys.argv[sys.argv.index("--rs-time") + 1]) if "--rs-time" in sys.argv else 3.0
    fb_time = float(sys.argv[sys.argv.index("--fb-time") + 1]) if "--fb-time" in sys.argv else 10.0
    ro_time = float(sys.argv[sys.argv.index("--ro-time") + 1]) if "--ro-time" in sys.argv else 8.0
    seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 1

    recs = []
    for rdir in sorted(p for p in runs_dir.iterdir() if p.is_dir() and p.name.startswith("run-")):
        cands = [p for p in rdir.glob("run-genetic-*.json")
                 if not any(p.name.endswith(s) for s in EXCLUDED)]
        if not cands:
            print(f"{rdir.name}: no raw run json, skip", file=sys.stderr)
            continue
        run_json = sorted(cands, key=lambda p: (p.stat().st_mtime, p.name))[-1]
        stem = run_json.name[:-5]
        rs_sol = rdir / f"{stem}-rs-sol.json"
        fb_run = rdir / f"{stem}-fb-run.json"
        ro_sol = rdir / f"{stem}-ro-sol.json"

        rs_out = run_cmd([sys.executable, str(TOOLS / "roomsearch.py"), meta_path, str(run_json),
                          str(rs_sol), f"Seed={seed}", f"TimeLimit={rs_time}", "Verbose=0"], capture=True)
        conflicts = int(CONFLICTS_RE.search(rs_out).group(1))

        # direct = RAW run converted to sol (run_to_sol, slot rooms + exact candidate
        # pin), scored by score.py. NOT the roomsearch output: roomsearch reassigns
        # rooms and on dense instances (tg-spr18) that inflates SameRoom/dist
        # (artifact 33,849 instead of the real ~18.7-20.8k).
        direct_sol = rdir / f"{stem}-direct-sol.json"
        run_cmd([sys.executable, str(H2H / "tools" / "run_to_sol.py"), str(run_json), meta_path, str(direct_sol)], capture=True)
        rep_direct = parse_score(run_cmd([sys.executable, str(TOOLS / "score.py"), xml_path, str(direct_sol)], capture=True))
        recs.append(dict(name=rdir.name, variant="direct", feasible=rep_direct["feasible"],
                         hard_violations=rep_direct["hard_violations"], n_violations=rep_direct["n_violations"],
                         roomsearch_conflicts=conflicts, **{f"cost_{k}": v for k, v in rep_direct["cost"].items() if k != "weights"}))

        # +roomopt = [roomfeedback] -> roomopt -> score
        active_run, used_fb, fb_moved = run_json, False, None
        if conflicts > 0:
            fb_out = run_cmd([NUMPY_PY, str(TOOLS / "roomfeedback.py"), meta_path, str(run_json), str(rs_sol),
                              str(fb_run), f"Seed={seed}", f"TimeLimit={fb_time}", "Verbose=0"], capture=True)
            m = MOVED_RE.search(fb_out)
            fb_moved = int(m.group(1)) if m else None
            fb_init = Path(f"{fb_run}.sol.json")
            rs_args = [sys.executable, str(TOOLS / "roomsearch.py"), meta_path, str(fb_run), str(rs_sol),
                       f"Seed={seed}", "TimeLimit=5.0", "Verbose=0"]
            if fb_init.is_file():
                rs_args.append(f"InitSol={fb_init}")
            rs_out2 = run_cmd(rs_args, capture=True)
            conflicts = int(CONFLICTS_RE.search(rs_out2).group(1))
            active_run, used_fb = fb_run, True
        if conflicts == 0:
            run_cmd([sys.executable, str(TOOLS / "roomopt.py"), meta_path, str(active_run), str(rs_sol),
                     str(ro_sol), f"Seed={seed}", f"TimeLimit={ro_time}", "Verbose=0"])
            final_sol = ro_sol
            roomopt_skipped = False
        else:
            final_sol = rs_sol
            roomopt_skipped = True
        rep_ro = parse_score(run_cmd([sys.executable, str(TOOLS / "score.py"), xml_path, str(final_sol)], capture=True))
        recs.append(dict(name=rdir.name, variant="+roomopt", feasible=rep_ro["feasible"],
                         hard_violations=rep_ro["hard_violations"], n_violations=rep_ro["n_violations"],
                         roomsearch_conflicts=conflicts, used_roomfeedback=used_fb, fb_moved=fb_moved,
                         roomopt_skipped=roomopt_skipped,
                         **{f"cost_{k}": v for k, v in rep_ro["cost"].items() if k != "weights"}))
        print(f"{rdir.name}: direct feas={rep_direct['feasible']} total={rep_direct['cost']['total']} | "
              f"+roomopt feas={rep_ro['feasible']} total={rep_ro['cost']['total']} conf={conflicts}")

    with open(out_path, "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    print("wrote", out_path)


if __name__ == "__main__":
    main()
