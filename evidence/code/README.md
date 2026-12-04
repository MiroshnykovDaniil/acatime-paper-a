# Code and reproduction

The solver is this repository (AcaTime.PaperA), branch `main`:

```bash
git clone <repo-url> && cd AcaTime.PaperA
dotnet build itc2019-benchmark/runner/AcaTime.ItcRunner.csproj -c Release
# runner binary: itc2019-benchmark/runner/bin/Release/net9.0/AcaTime.ItcRunner
```

Then run:

- `bash code/reproduce_itc_60s.sh` — ITC 2019 60 s arms on `data/itc2019/` (XML + meta + seeds),
  scored with the official `code/scoring/score.py` via `score_itc_roomopt.py`
  (roomsearch → roomfeedback → roomopt → score, same pipeline as `results/itc-60s/`).
- `bash code/reproduce_acatime_60s.sh` — AcaTime paired 60 s A/B (plain GA vs `itc4`)
  on the anonymized instances in `data/acatime-anonymized/`.

`code/scoring/` contains verbatim copies of the scoring tools so the package is
self-contained: `score.py` (official ITC 2019 scorer), `roomsearch.py`,
`roomfeedback.py`, `roomopt.py`, `score_itc_roomopt.py` (4-stage pipeline),
and the head-to-head harness `run_to_sol.py`, `score_ours.py`, `report.py`
(used for `results/unitime-h2h/`).

All learned/meta-solver parameters are OFF by default in this commit; the reproduce
scripts never enable them.

Timing-protocol note: all reported wall-clock results were measured on one machine
(macOS, Apple Silicon, single thread, AC power, `lowpowermode=0`). On macOS use
`sudo pmset -a lowpowermode 0` before timing runs.
