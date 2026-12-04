# Paper A evidence package

**DOI: 10.5281/zenodo.24831898** (https://doi.org/10.5281/zenodo.24831898) — minted via the
GitHub release `v1.0-paper-a` of https://github.com/MiroshnykovDaniil/acatime-paper-a
(data/results under CC BY 4.0, see `LICENSE.txt`). — "The AcaTime Genetic Algorithm: Design, Engineering, and Faculty-Scale Evaluation"

Open data + code accompanying Paper A (Bulletin of Taras Shevchenko National University of Kyiv,
Physical and Mathematical Sciences). This package contains **only** the artifacts behind Paper A.
The learned meta-solver (JEV-JEPA / world-model / basin-escape experiments) is deliberately
**excluded** — it belongs to the separate companion paper; in the source code all of its
parameters (`MoveJevJepa*`, `MetaControllerEnabled`, `RestartEnabled`, `ItcBasinEscape*`,
`ItcMacroLnsTraceFile`, skip/backoff flags) default to **off**, so the reproduce scripts below
run exactly the non-learned configurations reported in the paper.

- **Code:** this repository (AcaTime.PaperA), branch `main` —
  (branch `learned-decision-models`). Build: `dotnet build itc2019-benchmark/runner/AcaTime.ItcRunner.csproj -c Release`.
- **Machine used for all reported numbers:** macOS on Apple Silicon, 1 thread, AC power, `lowpowermode=0`.
- **ITC 2019 scoring:** official PATAT-2018 formulas (`code/scoring/score.py`, copied verbatim from
  `itc2019-benchmark/tools/`). Every reported 60 s run satisfies `exact=True`
  (C# `bestEstimate == 1_000_000 - score.py total`), `hard_violations=0`, `drifts=0`, `roomConf=0`.

## Layout

```
code/
  reproduce_itc_60s.sh       # reruns the ITC 60 s arms (ga_base_itcinc / ga_lns_itcinc / ga_lns_roompolish)
  reproduce_acatime_60s.sh   # reruns the AcaTime paired 60 s A/B (plain GA vs itc4) on the anonymized instances
  scoring/                   # score.py, roomsearch/roomfeedback/roomopt, score_itc_roomopt.py,
                             # run_to_sol.py, score_ours.py, report.py (verbatim copies)
data/
  itc2019/                   # competition-reduced DTU XMLs (DOI 10.11583/DTU.20014127), meta.json,
                             # feasible seed schedules, and the derived room-aware api-scheduledata JSONs
data/
  acatime-anonymized/        # two faculty season snapshots, anonymized (see ANONYMIZATION.md);
                             # inst1 = 830 series / 42 groups / 153 teachers / 7,485 lesson slots;
                             # inst2-s3 = 992 series / 54 groups / 178 teachers / 48 rooms / 10,363 slots
                             # + season13-rules/ (the C# estimation rule scripts) + anonymize_acatime.py
results/
  itc-60s/ab-itcinc-lns-60s/     # paired 60 s A/B: ga_base_itcinc vs ga_lns_itcinc, tg-fal17 + tg-spr18, seeds 1..3
  itc-60s/ab-roompolish-60s/     # paired 60 s A/B: ga_lns_itcinc vs ga_lns_roompolish, seeds 1..3
    each: ab-<ds>-t60.log (full console extracts), <ds>/scores-roomopt.jsonl (official score.py per run),
          <ds>/run-<arm>-s<seed>/ (raw run JSON, stdout.log, -rs-sol.json, -ro-sol.json)
  unitime-h2h/               # same-machine head-to-head vs UniTime cpsolver 1.4:
    out/REPORT.md            #   final tables (direct + roomopt, 3 seeds, 60 s / 660 s / 480 s / cold)
    out/H2H-FIX-NOTES.md     #   scorer-bug fix notes + T_feas measurements
    out/*.jsonl              #   per-run official score.py records (ours + UniTime)
    runs/<ds>/<run>/{cfg.cfg,meta.txt,stdout.log,solution.xml,solution-scorepy.json}  # UniTime runs
    runs/<ds>/ours/<run>/    # our runs (raw run JSON + console log + sol files)
    tools/, cfg/             # the h2h harness scripts (run_to_sol.py, score_ours.py, report.py, ...)
  acatime/                   # faculty-domain evidence:
    VALIDATION-RUNS.csv      #   frozen 17-run validation set (Default vs GA, per-run scores)
    portfolio-production-repeats.log, portfolio-bench-pilot.{log,json}
    portfolio-bench-production-faculty/{series-default,itc4}/  # config-bench run outputs (plain vs itc4)
    ab-paired-60s/           #   CLEAN paired 60 s A/B, plain GA vs itc4, 12 seeds x 2 instances,
                             #   no learned components (code/ab_paper_a_acatime_t60.sh)
MANIFEST.md                  # file inventory with roles
SHA256SUMS                   # checksums of every file in this package
LICENSE.txt                  # CC BY 4.0 for data/results; source code under the repository license
```

## Headline numbers (see the paper's Tables 3–6)

| Claim | Value | Evidence |
|---|---|---|
| ITC 60 s progression | 6,973 / 20,987 (base) → 6,386 / 20,164 (+OP:14 LNS) → room polish −2.5…−4.2% | `results/itc-60s/*/scores-roomopt.jsonl` |
| Records at 60 s | tg-fal17-cold best 5,626 (mean 5,981); tg-spr18 best 18,722 (mean 19,909) | `results/unitime-h2h/out/REPORT.md` |
| vs UniTime cpsolver, same machine | 60 s: 6,503 vs 8,193 (fal17), 19,909 vs 31,470 (spr18); UniTime at 660/480 s: 6,899 / 29,999 | `results/unitime-h2h/out/REPORT.md` |
| AcaTime paired 60 s (clean, no learned components) | itc4 vs plain GA: **+23.82%** (12/12, p<0.0001, t=9.63, CI [+18.4%, +29.3%]) inst1; **+200.5%** (12/12, p<0.0001, t=9.60, CI [+154.6%, +246.5%]) inst2-s3 | `results/acatime/ab-paired-60s/` |
| Faculty validation | 17/17 runs improved Default by 22.4–80.8% (median 43.3%) | `results/acatime/VALIDATION-RUNS.csv` |

## Reproduce

```bash
export REPO=/path/to/AcaTime.PaperA   # this repository
sudo pmset -a lowpowermode 0           # timing parity (macOS, AC power)
bash code/reproduce_itc_60s.sh         # ARMS="ga_base_itcinc ga_lns_itcinc ga_lns_roompolish" SEEDS="1 2 3"
bash code/reproduce_acatime_60s.sh     # SEEDS="1 2 3 4 5 6 7 8 9 10 11 12"
```

The AcaTime instances are anonymized (teacher/group/classroom names replaced by stable IDs;
`anonymize_acatime.py` included). Scores on the anonymized DTOs are identical to the raw ones
because rules key on IDs, not names.

## Privacy

Raw faculty season data and schedules are withheld (institutional/personal data). Only the
anonymized DTOs, rule scripts, and aggregate run outputs are published here; the frozen 17-run
validation evidence remains in the earlier package (DOI 10.5281/zenodo.24199144).
