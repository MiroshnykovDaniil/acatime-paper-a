#!/bin/bash
# Run OUR champion ga_lns_roompolish (exact ab_ga_jev_jepa.sh arm) for 60 s.
# Usage: run_ours.sh <tg-fal17|tg-fal17-cold|tg-spr18> <seed> <run_dir>
set -u
NEW=/Users/daniilmiroshnykov/code/dotnet/AcaTime.Common
BIN="$NEW/itc2019-benchmark/runner/bin/Release/net9.0/AcaTime.ItcRunner"
DS=$1; SEED=$2; RUN=$3
TIMEOUT=${TIMEOUT:-60}

case "$DS" in
  tg-fal17)
    DATA="$NEW/itc2019-benchmark/out/tg-fal17/api-scheduledata-roomaware.json"
    DS_EXTRA="SeedSchedule=$NEW/itc2019-benchmark/out/tg-fal17/seed-7800-run.json"
    ITC_XML="$NEW/itc2019-benchmark/data/tg-fal17_reduced.xml"
    ITC_META="$NEW/itc2019-benchmark/out/tg-fal17/meta.json"
    ;;
  tg-fal17-cold)
    DATA="$NEW/itc2019-benchmark/out/tg-fal17/api-scheduledata-roomaware.json"
    DS_EXTRA="SeedSchedule=$NEW/itc2019-benchmark/out/tg-fal17/seed-feasibility-run.json"
    ITC_XML="$NEW/itc2019-benchmark/data/tg-fal17_reduced.xml"
    ITC_META="$NEW/itc2019-benchmark/out/tg-fal17/meta.json"
    ;;
  tg-spr18)
    DATA="$NEW/itc2019-benchmark/out/tg-spr18/api-scheduledata-roomaware.json"
    DS_EXTRA="SeedSchedule=$NEW/itc2019-benchmark/out/tg-spr18/seed-23148-run.json"
    ITC_XML="$NEW/itc2019-benchmark/data/tg-spr18_reduced.xml"
    ITC_META="$NEW/itc2019-benchmark/out/tg-spr18/meta.json"
    ;;
  *) echo "unknown ds=$DS" >&2; exit 1;;
esac

ARM="ExtraItcOperators=6 EvictChainTopologyHeuristic=true EvictChainSingleClone=true ItcMetaFile=$ITC_META ItcJointRoomEnabled=true ItcRoomPolishPeriod=12 ItcRoomPolishMaxClasses=96 ItcRoomPolishBudgetMs=5"

mkdir -p "$RUN"
START=$(date +%s)
(cd "$NEW" && "$BIN" "$DATA" "$RUN" genetic \
  MaxIterations=1 TimeoutInSeconds="$TIMEOUT" ResultsCount=1 \
  InitialPopulationSize=1 GeneticIterations=1000000 IgnoreClassrooms=true \
  Adapter=itc RandomSeed="$SEED" $DS_EXTRA $ARM > "$RUN/stdout.log" 2>&1)
RC=$?
END=$(date +%s)
{
  echo "rc=$RC wall=$((END-START))s ds=$DS seed=$SEED timeout=$TIMEOUT"
  echo "xml=$ITC_XML meta=$ITC_META"
  grep -E "STATS " "$RUN/stdout.log" | tail -1
} > "$RUN/meta.txt"
echo "ours rc=$RC wall=$((END-START))s ds=$DS seed=$SEED"
