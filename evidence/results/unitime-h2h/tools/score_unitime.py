#!/usr/bin/env python3
"""Convert + score one UniTime run dir (produced by run_unitime.sh).
Usage: score_unitime.py <run_dir> <instance.xml> <out.jsonl(append)>
Reads newest <run_dir>/out/*/solution.xml, converts, scores with tools/score.py.
"""
import glob
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Users/daniilmiroshnykov/code/dotnet/AcaTime.Common")
H2H = ROOT / "experiments/learned-search/data/unitime-h2h"
TOOLS = ROOT / "itc2019-benchmark" / "tools"


def main():
    run_dir = Path(sys.argv[1])
    xml_path = sys.argv[2]
    out_jsonl = sys.argv[3]

    sol_xmls = sorted(glob.glob(str(run_dir / "out" / "*" / "solution.xml")))
    if not sol_xmls:
        print(f"{run_dir}: NO solution.xml", file=sys.stderr)
        return 1
    sol_xml = sol_xmls[-1]
    conv_json = run_dir / "solution-scorepy.json"
    p = subprocess.run([sys.executable, str(H2H / "tools/unitime_sol_to_json.py"), xml_path, sol_xml, str(conv_json)],
                       capture_output=True, text=True)
    conv_info = json.loads(p.stdout) if p.stdout.strip().startswith("{") else {}
    conv_rc = p.returncode  # 2 = some unassigned classes

    s = subprocess.run([sys.executable, str(TOOLS / "score.py"), xml_path, str(conv_json)],
                       capture_output=True, text=True)
    t = s.stdout.strip()
    rep = json.loads(t[t.find("{"):t.rfind("}") + 1])
    cost = rep["cost"]
    meta = {}
    mp = run_dir / "meta.txt"
    if mp.is_file():
        meta = dict(l.split("=", 1) for l in mp.read_text().splitlines() if "=" in l)
    # cpsolver's own best line from stdout.log
    best_line = ""
    sl = run_dir / "stdout.log"
    if sl.is_file():
        for line in sl.read_text(errors="ignore").splitlines():
            if "**BEST[" in line:
                best_line = line.strip()
    rec = dict(
        name=run_dir.name,
        variant="unitime",
        unitime_solution_xml=sol_xml,
        unitime_runtime_attr=conv_info.get("unitime_runtime_ms"),
        unitime_unmatched=conv_info.get("unmatched"),
        wall_s=meta.get("wall"),
        rc=meta.get("rc"),
        feasible=bool(rep["feasible"]),
        hard_violations=rep["hard_violations"],
        n_violations=rep["n_violations"],
        violation_codes=sorted(set(v[0] for v in rep["violations"])),
        cost_time=cost["time"], cost_room=cost["room"], cost_dist=cost["distribution"],
        cost_total=cost["total"], weights=cost["weights"],
        cpsolver_best_line=best_line,
        conv_rc=conv_rc,
    )
    with open(out_jsonl, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps({k: rec[k] for k in ("name", "feasible", "hard_violations", "cost_total", "cost_time", "cost_room", "cost_dist", "unitime_unmatched", "wall_s")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
