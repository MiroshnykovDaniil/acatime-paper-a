# AcaTime.PaperA — open code + data for Paper A

Standalone, runnable release of the **genetic-algorithm solver only** that backs Paper A
("The AcaTime Genetic Algorithm: Design, Engineering, and Faculty-Scale Evaluation",
Bulletin of Taras Shevchenko National University of Kyiv, Physical and Mathematical Sciences).

This repository deliberately contains **no learned meta-solver code**: all JEV-JEPA /
world-model / meta-controller / basin-escape classes from the development history are
excluded. The solver is the pure GA (memetic post-optimiser with exact incremental
evaluation of user rule scripts, copy-on-write cloning, ITC-2019 adapter with OP:14
macro-LNS and in-search room polish). Everything is driven by plain `key=value`
parameters; there are no model files and nothing to train.

## Contents

- `AcaTime.Algorithm.Genetic/` (+ `Default`, `Alternative`, `ScheduleCommon`,
  `ScriptModels`, `ScheduleGenerator`) — the solver and platform libraries.
- `AcaTime.Algorithm.Genetic.Tests/` — unit tests (26) for the GA core.
- `itc2019-benchmark/runner/` — CLI runner used for all benchmark runs.
- `itc2019-benchmark/tools/` — official ITC 2019 scorer (`score.py`) + room pipeline.
- `itc2019-benchmark/data/` — competition-reduced DTU instances used (`tg-fal17`,
  `tg-spr18`; DOI 10.11583/DTU.20014127).
- `itc2019-benchmark/out/tg-*/` — derived room-aware DTOs, `meta.json`, feasible seeds.
- `evidence/` — the full evidence package for the paper (see `evidence/README.md`):
  anonymized faculty datasets, rule scripts, all 60 s benchmark logs and scores,
  the UniTime head-to-head, and reproduction scripts.

## Build & run

```bash
dotnet build itc2019-benchmark/runner/AcaTime.ItcRunner.csproj -c Release
BIN=itc2019-benchmark/runner/bin/Release/net9.0/AcaTime.ItcRunner

# ITC 2019, 60 s, ga_lns_roompolish arm (Paper A headline config), seed 1:
$BIN itc2019-benchmark/out/tg-fal17/api-scheduledata-roomaware.json /tmp/out genetic \
  MaxIterations=1 TimeoutInSeconds=60 ResultsCount=1 InitialPopulationSize=1 \
  GeneticIterations=1000000 IgnoreClassrooms=true Adapter=itc RandomSeed=1 \
  SeedSchedule=itc2019-benchmark/out/tg-fal17/seed-7800-run.json \
  ExtraItcOperators=6 EvictChainTopologyHeuristic=true EvictChainSingleClone=true \
  ItcMetaFile=itc2019-benchmark/out/tg-fal17/meta.json ItcJointRoomEnabled=true \
  ItcRoomPolishPeriod=12 ItcRoomPolishMaxClasses=96 ItcRoomPolishBudgetMs=5

# score with the official ITC 2019 scorer (see evidence/code/scoring/)
PYTHONPATH=itc2019-benchmark/tools python3 itc2019-benchmark/tools/score.py \
  itc2019-benchmark/data/tg-fal17_reduced.xml /tmp/out/<run>-sol.json
```

Full reproduction scripts: `evidence/code/reproduce_itc_60s.sh`,
`evidence/code/reproduce_acatime_60s.sh`, `evidence/code/ab_paper_a_acatime_t60.sh`.

All timing numbers in the paper were measured on macOS / Apple Silicon / 1 thread /
AC power / `lowpowermode=0`.

## Citation / DOI

- Code release: GitHub `MiroshnykovDaniil/acatime-paper-a` tag `v1.0-paper-a` — https://github.com/MiroshnykovDaniil/acatime-paper-a/releases/tag/v1.0-paper-a
- Evidence package (this `evidence/` directory): Zenodo **DOI 10.5281/zenodo.24831898** — https://doi.org/10.5281/zenodo.24831898 (CC BY 4.0)

## License

Code: see repository license of the upstream AcaTime project.
Data and results under `evidence/`: CC BY 4.0 (see `evidence/LICENSE.txt`).
ITC 2019 datasets: (c) Technical University of Denmark, DOI 10.11583/DTU.20014127.
