#!/bin/bash
# Paper A evidence package — reproduce the AcaTime paired 60 s A/B:
#   plain GA (series-default)  vs  itc4 adapter config (Adapter=itc ExtraItcOperators=4)
# on the two anonymized faculty instances. NO learned/meta components are enabled
# (all MoveJevJepa*/MetaController*/Restart* parameters stay at their default = off).
#
# Prerequisites: .NET 9 SDK, $REPO = AcaTime.Common checkout at 6f56580...,
# AC power with lowpowermode=0.
#
# Usage:  REPO=/path/to/AcaTime.Common bash code/reproduce_acatime_60s.sh
set -euo pipefail
REPO=${REPO:?set REPO to the AcaTime.Common checkout}
PKG=$(cd "$(dirname "$0")/.." && pwd)
cd "$REPO"
dotnet build itc2019-benchmark/runner/AcaTime.ItcRunner.csproj -c Release -v quiet
BIN="$REPO/itc2019-benchmark/runner/bin/Release/net9.0/AcaTime.ItcRunner"

SEEDS=${SEEDS:-"1 2 3 4 5 6 7 8 9 10 11 12"}
TIMEOUT=${TIMEOUT:-60}
BASE="MaxIterations=1 TimeoutInSeconds=$TIMEOUT ResultsCount=1 InitialPopulationSize=1 GeneticIterations=100000 IgnoreClassrooms=true CheapEvaluation=true"
PLAIN="Adapter=series AdaptiveOperationPortfolio=true ExtraItcOperators=0"
ITC4="Adapter=itc ExtraItcOperators=4"

for INST in inst1-2025-2026-sem1 inst2-s3-2024-2025-sem2; do
  DATA=$PKG/data/acatime-anonymized/${INST}-anonymized.json
  for seed in $SEEDS; do
    for arm in plain itc4; do
      params=$PLAIN; [ "$arm" = itc4 ] && params=$ITC4
      out=$PKG/repro/acatime-${TIMEOUT}s/$INST/run-${arm}-s$seed
      mkdir -p "$out"
      echo "== $INST $arm seed=$seed"
      "$BIN" "$DATA" "$out" genetic $BASE RandomSeed=$seed $params > "$out/console.log" 2>&1
      grep "STATS " "$out/console.log" | tail -1
    done
  done
done
echo "Done. Paired comparison: same seeds, plain vs itc4 (see results/acatime/)."
