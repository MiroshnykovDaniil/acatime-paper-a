#!/usr/bin/env python3
"""Convert a raw C# run-genetic-*.json DIRECTLY to a score.py solution JSON.

'direct' = the schedule exactly as the C# solver produced it (slot rooms),
NOT the roomsearch output (roomsearch reassigns rooms and on dense instances
like tg-spr18 that inflates SameRoom/dist -> the old 33,849 artifact).

Candidate pinning matches pin_candidates (roomsearch/post.py): cell set
(week, day, pair) of the class's slots == candidate cells. Verified: meta has
no duplicate (days,start,weeks) candidates, so the match is unique.

Usage: run_to_sol.py <run.json> <meta.json> <out-sol.json>
"""
import json
import sys
import datetime
from collections import defaultdict
from pathlib import Path


def main():
    run_path, meta_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    run = json.loads(Path(run_path).read_text())
    meta = json.loads(Path(meta_path).read_text())
    results = run.get("results", [])
    if not results:
        raise SystemExit("no results in run file")
    best = max(results, key=lambda r: r.get("totalEstimation", -10**18))

    classes = {c["classId"]: c for c in meta["classes"]}
    starts = meta["starts"]
    spair = {s: i + 1 for i, s in enumerate(starts)}
    base = tuple(meta["baseDate"])

    per_class = defaultdict(list)
    for s in best["slots"]:
        per_class[s["classId"]].append(s)

    sol_classes = []
    missing = []
    for cid, c in classes.items():
        ss = per_class.get(cid, [])
        if len(ss) != c["meetings"]:
            missing.append(cid)
            continue
        cells = set()
        for s in ss:
            y, m, d = map(int, s["date"].split("-"))
            day_ix = (datetime.date(y, m, d) - datetime.date(*base)).days
            cells.add((day_ix // 7, day_ix % 7, s["pair"]))
        pick = None
        for k, t in enumerate(c["times"]):
            cand_cells = set()
            for wi, chw in enumerate(t["weeks"]):
                if chw == "1":
                    for di, chd in enumerate(t["days"]):
                        if chd == "1":
                            cand_cells.add((wi, di, spair[t["start"]]))
            if cand_cells == cells:
                pick = k
                break
        if pick is None:
            missing.append(cid)
            continue
        t = c["times"][pick]
        sol_classes.append(dict(
            classId=cid,
            candidate=pick,
            days=t["days"],
            start=t["start"],
            length=t["length"],
            weeks=t["weeks"],
            room=ss[0]["room"],
        ))
    if missing:
        print(f"WARNING: {len(missing)} classes not pinnable: {missing[:8]}", file=sys.stderr)
    Path(out_path).write_text(json.dumps({"classes": sol_classes}))
    print(f"wrote {out_path}: {len(sol_classes)} classes, totalEstimation={best.get('totalEstimation')}")


if __name__ == "__main__":
    main()
