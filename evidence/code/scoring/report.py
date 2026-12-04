#!/usr/bin/env python3
"""Aggregate head-to-head results into a markdown table.
Usage: report.py > report.md
Reads: unitime-h2h/out/unitime-*.jsonl and ours-*.jsonl
"""
import glob
import json
import os
from collections import defaultdict

H2H = "/Users/daniilmiroshnykov/code/dotnet/AcaTime.Common/experiments/learned-search/data/unitime-h2h/out"


def load(pat):
    recs = []
    for f in sorted(glob.glob(os.path.join(H2H, pat))):
        for line in open(f):
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    return recs


unitime = load("unitime-*.jsonl")
ours = load("ours-*.jsonl")

# group unitime by dataset+timeout
ug = defaultdict(list)
for r in unitime:
    ds = r["name"].split("/")[0] if "/" in r["name"] else None
    # name is run dir name: unitime-t60-s1 under runs/<ds>/... but we stored name=run_dir.name only.
    # recover ds from file name instead
    pass

# reload with dataset from filename
ug = defaultdict(list)
for f in sorted(glob.glob(os.path.join(H2H, "unitime-*.jsonl"))):
    ds = os.path.basename(f)[len("unitime-"):-len(".jsonl")]
    for line in open(f):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        m = __import__("re").match(r"unitime-t(\d+)-s(\d+)", r["name"])
        timeout, seed = int(m.group(1)), int(m.group(2))
        r["ds"], r["timeout"], r["seed"] = ds, timeout, seed
        ug[(ds, timeout)].append(r)

og = defaultdict(list)
for f in sorted(glob.glob(os.path.join(H2H, "ours-*.jsonl"))):
    ds = os.path.basename(f)[len("ours-"):-len(".jsonl")]
    for line in open(f):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        m = __import__("re").search(r"s(\d+)$", r["name"])
        r["ds"], r["seed"] = ds, int(m.group(1))
        og[(ds, r["variant"])].append(r)


def stats(recs, key="cost_total"):
    vals = [r[key] for r in recs if r.get("feasible") and r.get(key) is not None]
    allv = [r.get(key) for r in recs if r.get(key) is not None]
    if not vals:
        return dict(n=len(recs), feas=sum(1 for r in recs if r.get("feasible")), mean=None, best=None)
    return dict(n=len(recs), feas=sum(1 for r in recs if r.get("feasible")),
                mean=round(sum(vals) / len(vals), 1), best=min(vals))


print("# Head-to-head: AcaTime ga_lns_roompolish vs UniTime cpsolver (ITC-2019 plug-in)")
print()
print("Machine: macOS aarch64, AC Power, lowpowermode=0, 1 thread both sides.")
print("Referee: itc2019-benchmark/tools/score.py (official PATAT-2018 formulas) on the same competition-reduced DTU XMLs.")
print("UniTime: cpsolver-itc2019 (tomas-muller/cpsolver-itc2019) on locally built UniTime/cpsolver 1.4-SNAPSHOT;")
print("  cfg = default.cfg + Termination.TimeOut=<budget> + General.Seed=<s> + Parallel.NrSolvers=1.")
print("Ours: ga_lns_roompolish arm of ab_ga_jev_jepa.sh (genetic, TimeoutInSeconds=60, seeded),")
print("  direct = RAW C# run converted by tools/run_to_sol.py (slot rooms, exact candidate pin) + score.py;
  +roomopt = roomsearch->roomopt pipeline + score.py.")
print()

for ds in ("tg-fal17", "tg-spr18"):
    print(f"## {ds}")
    print()
    print("| config | per-seed (feasible, hard, total [time/room/dist]) | mean | best |")
    print("|---|---|---:|---:|")
    for (d, timeout), recs in sorted(ug.items()):
        if d != ds:
            continue
        per = "; ".join(
            f"s{r['seed']}: {'F' if r['feasible'] else 'X'},{r['hard_violations']},{r['cost_total']}"
            f"[{r['cost_time']}/{r['cost_room']}/{r.get('cost_dist', r.get('cost_distribution'))}]" for r in sorted(recs, key=lambda x: x["seed"]))
        st = stats(recs)
        label = f"UniTime TimeOut={timeout}s"
        print(f"| {label} | {per} | {st['mean']} | {st['best']} |")
    for variant in ("direct", "+roomopt"):
        recs = og.get((ds, variant), [])
        if not recs:
            continue
        per = "; ".join(
            f"s{r['seed']}: {'F' if r['feasible'] else 'X'},{r['hard_violations']},{r['cost_total']}"
            f"[{r['cost_time']}/{r['cost_room']}/{r.get('cost_dist', r.get('cost_distribution'))}]" for r in sorted(recs, key=lambda x: x["seed"]))
        st = stats(recs)
        print(f"| ours ga_lns_roompolish 60s {variant} | {per} | {st['mean']} | {st['best']} |")
    print()

# cold start
print("## tg-fal17 cold start (our seed-feasibility + 60s GA vs UniTime cold)")
print()
print("| config | per-seed (feasible, hard, total [time/room/dist]) | mean | best |")
print("|---|---|---:|---:|")
recs = og.get(("tg-fal17-cold", "direct"), [])
if recs:
    per = "; ".join(f"s{r['seed']}: {'F' if r['feasible'] else 'X'},{r['hard_violations']},{r['cost_total']}"
                    f"[{r['cost_time']}/{r['cost_room']}/{r.get('cost_dist', r.get('cost_distribution'))}]" for r in sorted(recs, key=lambda x: x["seed"]))
    st = stats(recs)
    print(f"| ours tg-fal17-cold 60s direct | {per} | {st['mean']} | {st['best']} |")
recs = og.get(("tg-fal17-cold", "+roomopt"), [])
if recs:
    per = "; ".join(f"s{r['seed']}: {'F' if r['feasible'] else 'X'},{r['hard_violations']},{r['cost_total']}"
                    f"[{r['cost_time']}/{r['cost_room']}/{r.get('cost_dist', r.get('cost_distribution'))}]" for r in sorted(recs, key=lambda x: x["seed"]))
    st = stats(recs)
    print(f"| ours tg-fal17-cold 60s +roomopt | {per} | {st['mean']} | {st['best']} |")
recs = ug.get(("tg-fal17", 60), [])
if recs:
    per = "; ".join(f"s{r['seed']}: {'F' if r['feasible'] else 'X'},{r['hard_violations']},{r['cost_total']}"
                    f"[{r['cost_time']}/{r['cost_room']}/{r.get('cost_dist', r.get('cost_distribution'))}]" for r in sorted(recs, key=lambda x: x["seed"]))
    st = stats(recs)
    print(f"| UniTime cold TimeOut=60s | {per} | {st['mean']} | {st['best']} |")
print()

# raw detail
print("## Raw records")
print()
for r in unitime:
    print(json.dumps(r))
for r in ours:
    print(json.dumps(r))
