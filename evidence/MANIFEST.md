# MANIFEST — Paper A evidence package

307 files, ~346 MB. Full checksums in `SHA256SUMS`.

| Path | Contents |
|---|---|
| `README.md`, `LICENSE.txt`, `MANIFEST.md`, `SHA256SUMS` | package docs (CC BY 4.0 data; code under repo license) |
| `code/reproduce_itc_60s.sh` | reruns ITC 60 s arms (base / +LNS / +roompolish) |
| `code/reproduce_acatime_60s.sh` | reruns AcaTime paired 60 s A/B (plain vs itc4), no learned components |
| `code/scoring/` | official ITC 2019 `score.py`, roomsearch/roomfeedback/roomopt, `score_itc_roomopt.py`, h2h harness (`run_to_sol.py`, `score_ours.py`, `report.py`) |
| `data/itc2019/` | tg-fal17 / tg-spr18 reduced DTU XMLs, `meta-*.json`, feasible seeds, derived room-aware api-scheduledata JSONs |
| `data/acatime-anonymized/` | 2 anonymized faculty DTOs + `season13-rules/` (C# rule scripts) + `anonymize_acatime.py` + `ANONYMIZATION.md` |
| `results/itc-60s/ab-itcinc-lns-60s/` | paired 60 s A/B ga_base_itcinc vs ga_lns_itcinc (both datasets, seeds 1–3): logs, `scores-roomopt.jsonl`, raw run dirs |
| `results/itc-60s/ab-roompolish-60s/` | paired 60 s A/B ga_lns_itcinc vs ga_lns_roompolish: same layout |
| `results/unitime-h2h/` | same-machine head-to-head vs UniTime cpsolver 1.4: `out/REPORT.md`, `out/H2H-FIX-NOTES.md`, per-run `out/*.jsonl`, `runs/**` (cfg, meta, stdout, solution.xml, scorepy json, our raw run JSONs), `tools/`, `cfg/` |
| `results/acatime/` | `VALIDATION-RUNS.csv` (frozen 17 runs), portfolio bench logs + `portfolio-bench-production-faculty/{series-default,itc4}/` run outputs |
| `results/acatime/ab-paired-60s/` | clean paired 60 s A/B plain-vs-itc4 (12 seeds × 2 anonymized instances), produced by `code/ab_paper_a_acatime_t60.sh` |

## Excluded on purpose (companion Paper B territory)

All JEV-JEPA / world-model / meta-controller / basin-escape artifacts (model files,
`ab-stage3-*`, `ab-restart` jev arms, `macro-traces`, move-transition datasets) are NOT in
this package. In the source commit every learned parameter defaults to off.
