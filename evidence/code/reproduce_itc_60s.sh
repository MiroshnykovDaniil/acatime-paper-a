#!/bin/bash
# Paper A evidence package — reproduce the ITC 2019 60 s arm `ga_lns_roompolish`
# (and optionally the progression arms ga_base_itcinc / ga_lns_itcinc).
#
# Prerequisites:
#   - .NET 9 SDK
#   - clone of the AcaTime repository at commit 6f56580
#     (branch learned-decision-models), path in $REPO
#   - AC power with lowpowermode=0 for timing parity (sudo pmset -a lowpowermode 0)
#
# Usage:  REPO=/path/to/AcaTime.Common bash code/reproduce_itc_60s.sh
set -euo pipefail
REPO=${REPO:?set REPO to the AcaTime.Common checkout}
PKG=$(cd "$(dirname "$0")/.." && pwd)
cd "$REPO"
dotnet build itc2019-benchmark/runner/AcaTime.ItcRunner.csproj -c Release -v quiet
BIN="$REPO/itc2019-benchmark/runner/bin/Release/net9.0/AcaTime.ItcRunner"
PY=${PY:-python3}

ARMS=${ARMS:-"ga_lns_roompolish"}
SEEDS=${SEEDS:-"1 2 3"}
TIMEOUT=${TIMEOUT:-60}
OUT=$PKG/repro/itc-${TIMEOUT}s
mkdir -p "$OUT"

for DS in tg-fal17 tg-spr18; do
  case $DS in
    tg-fal17) DATA=$PKG/data/itc2019/api-scheduledata-roomaware-tg-fal17.json
              SEEDF=$PKG/data/itc2019/seed-7800-run.json
              META=$PKG/data/itc2019/meta-tg-fal17.json
              XML=$PKG/data/itc2019/tg-fal17_reduced.xml ;;
    tg-spr18) DATA=$PKG/data/itc2019/api-scheduledata-roomaware-tg-spr18.json
              SEEDF=$PKG/data/itc2019/seed-23148-run.json
              META=$PKG/data/itc2019/meta-tg-spr18.json
              XML=$PKG/data/itc2019/tg-spr18_reduced.xml ;;
  esac
  ds_dir="$OUT/$DS"; mkdir -p "$ds_dir"
  for seed in $SEEDS; do
    for arm in $ARMS; do
      case $arm in
        ga_base_itcinc)  EXTRA="ExtraItcOperators=4 EvictChainTopologyHeuristic=true EvictChainSingleClone=true ItcMetaFile=$META ItcJointRoomEnabled=true" ;;
        ga_lns_itcinc)   EXTRA="ExtraItcOperators=6 EvictChainTopologyHeuristic=true EvictChainSingleClone=true ItcMetaFile=$META ItcJointRoomEnabled=true" ;;
        ga_lns_roompolish) EXTRA="ExtraItcOperators=6 EvictChainTopologyHeuristic=true EvictChainSingleClone=true ItcMetaFile=$META ItcJointRoomEnabled=true ItcRoomPolishPeriod=12 ItcRoomPolishMaxClasses=96 ItcRoomPolishBudgetMs=5" ;;
        *) echo "unknown arm $arm"; exit 1 ;;
      esac
      run_dir="$ds_dir/run-${arm}-s${seed}"; rm -rf "$run_dir"; mkdir -p "$run_dir"
      echo "== $DS $arm seed=$seed"
      "$BIN" "$DATA" "$run_dir" genetic \
        MaxIterations=1 TimeoutInSeconds=$TIMEOUT ResultsCount=1 \
        InitialPopulationSize=1 GeneticIterations=1000000 IgnoreClassrooms=true \
        Adapter=itc RandomSeed=$seed SeedSchedule=$SEEDF $EXTRA > "$run_dir/stdout.log" 2>&1
      grep "STATS " "$run_dir/stdout.log" | tail -1
    done
  done
  "$PY" "$PKG/code/scoring/score_itc_roomopt.py" \
    --dir "$ds_dir" --instance-xml "$XML" --meta "$META" \
    --out "$ds_dir/scores-roomopt.jsonl" --rs-time 3 --fb-time 10 --ro-time 8 --seed 1 || \
    echo "scoring needs the repo tools layout; see code/README.md"
done
echo "Done. Compare $OUT/*/scores-roomopt.jsonl with results/itc-60s/ab-roompolish-60s/*/scores-roomopt.jsonl"
echo "and with results/unitime-h2h/out/REPORT.md (official score.py, exact=True)."
