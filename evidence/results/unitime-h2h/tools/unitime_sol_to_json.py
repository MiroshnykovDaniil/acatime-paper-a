#!/usr/bin/env python3
"""Convert a UniTime cpsolver ITC-2019 solution.xml into the solution JSON
format expected by itc2019-benchmark/tools/score.py.

UniTime solution.xml:
  <solution name=... runtime=... >
    <class id="1" days="1000000" start="164" weeks="00001000000000" room="4"/>
    ...
  </solution>
(no `length` attribute: candidate is identified by (days,start,weeks), which is
 unique per class in the ITC-2019 instances -- verified for tg-fal17/tg-spr18.)

score.py JSON:
  {"instance": ..., "classes": [{"classId","candidate","days","start","length",
                                 "weeks","room","roomPenalty"}], "runtime": {...}}

Usage: unitime_sol_to_json.py <instance.xml> <unitime-solution.xml> <out.json>
"""
import json
import sys
import xml.etree.ElementTree as ET


def main():
    inst_path, sol_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    root = ET.parse(inst_path).getroot()
    nr_days = int(root.get("nrDays"))
    nr_weeks = int(root.get("nrWeeks"))

    classes = {}
    for crs in root.find("courses").findall("course"):
        for cfg in crs.findall("config"):
            for sub in cfg.findall("subpart"):
                for c in sub.findall("class"):
                    cid = int(c.get("id"))
                    rooms = {}
                    for r in c.findall("room"):
                        rooms[int(r.get("id"))] = int(r.get("penalty", "0") or 0)
                    if not rooms and c.get("room") not in (None, "false"):
                        rooms = {int(x): 0 for x in c.get("room").split(",") if x}
                    times = []
                    for t in c.findall("time"):
                        times.append(dict(
                            days=(t.get("days") or "").ljust(nr_days, "0"),
                            start=int(t.get("start")),
                            length=int(t.get("length")),
                            weeks=(t.get("weeks") or "").ljust(nr_weeks, "0"),
                            penalty=int(t.get("penalty", "0") or 0),
                        ))
                    classes[cid] = dict(rooms=rooms, times=times)

    sroot = ET.parse(sol_path).getroot()
    out_classes = []
    unmatched = []
    for cel in sroot.findall("class"):
        cid = int(cel.get("id"))
        if cid not in classes:
            unmatched.append((cid, "unknown class"))
            continue
        c = classes[cid]
        if cel.get("days") is None:
            # unassigned class in UniTime output -> emit with candidate 0, room None;
            # score.py will flag it (missing/invalid) -- we keep it explicit instead.
            unmatched.append((cid, "unassigned in unitime solution"))
            continue
        days = (cel.get("days") or "").ljust(nr_days, "0")
        start = int(cel.get("start"))
        weeks = (cel.get("weeks") or "").ljust(nr_weeks, "0")
        idx = None
        for i, t in enumerate(c["times"]):
            if t["days"] == days and t["start"] == start and t["weeks"] == weeks:
                idx = i
                break
        if idx is None:
            unmatched.append((cid, f"no candidate for days={days} start={start} weeks={weeks}"))
            continue
        t = c["times"][idx]
        room = int(cel.get("room")) if cel.get("room") is not None else None
        out_classes.append(dict(
            classId=cid, candidate=idx,
            days=t["days"], start=t["start"], length=t["length"], weeks=t["weeks"],
            room=room, roomPenalty=c["rooms"].get(room, 0) if room is not None else 0,
        ))

    sol = {
        "instance": root.get("name"),
        "classes": out_classes,
        "runtime": {
            "source": "unitime-cpsolver",
            "unitime_runtime_ms": sroot.get("runtime"),
            "unitime_cores": sroot.get("cores"),
            "unmatched": unmatched,
        },
    }
    with open(out_path, "w") as f:
        json.dump(sol, f)
    print(json.dumps({
        "out": out_path,
        "classes_written": len(out_classes),
        "unmatched": len(unmatched),
        "unmatched_examples": unmatched[:10],
        "unitime_runtime_ms": sroot.get("runtime"),
    }, indent=1))
    if unmatched:
        sys.exit(2)


if __name__ == "__main__":
    main()
