#!/bin/bash
# Paper A evidence package — CLEAN paired A/B at 60 s on AcaTime (no learned components):
#   plain GA (Adapter=series)  vs  itc4 (Adapter=itc ExtraItcOperators=4)
# 12 paired seeds, both anonymized faculty instances. Writes to results/acatime/ab-paired-60s/.
# Requires: AC power, lowpowermode=0 (sudo pmset -a lowpowermode 0), built Release runner.
set -euo pipefail
REPO=${REPO:?set REPO to the AcaTime.Common checkout}
PKG=$(cd "$(dirname "$0")/.." && pwd)
cd "$REPO"
BIN="$REPO/itc2019-benchmark/runner/bin/Release/net9.0/AcaTime.ItcRunner"
[ -x "$BIN" ] || dotnet build itc2019-benchmark/runner/AcaTime.ItcRunner.csproj -c Release -v quiet

cur=$(pmset -g | awk '/lowpowermode/ {print $2; exit}')
[ "$cur" = "0" ] || { echo "ABORT: lowpowermode=$cur, need 0 (sudo pmset -a lowpowermode 0)"; exit 2; }
pmset -g batt | grep -q "AC Power" || { echo "ABORT: not on AC power"; exit 2; }

OUT=$PKG/results/acatime/ab-paired-60s
mkdir -p "$OUT"
LOG=$OUT/ab-paired-t60.log
BASE="MaxIterations=1 TimeoutInSeconds=60 ResultsCount=1 InitialPopulationSize=1 GeneticIterations=100000 IgnoreClassrooms=true CheapEvaluation=true"
PLAIN="Adapter=series AdaptiveOperationPortfolio=true ExtraItcOperators=0"
ITC4="Adapter=itc ExtraItcOperators=4"

echo "AB-PAIRED-T60-START $(date) lpm=$cur" >> "$LOG"
for INST in inst1-2025-2026-sem1 inst2-s3-2024-2025-sem2; do
  DATA=$PKG/data/acatime-anonymized/${INST}-anonymized.json
  for seed in 1 2 3 4 5 6 7 8 9 10 11 12; do
    for arm in plain itc4; do
      params=$PLAIN; [ "$arm" = itc4 ] && params=$ITC4
      out=$OUT/$INST/run-${arm}-s$seed; rm -rf "$out"; mkdir -p "$out"
      echo "=== $INST $arm seed=$seed start $(date +%H:%M:%S)" >> "$LOG"
      "$BIN" "$DATA" "$out" genetic $BASE RandomSeed=$seed $params > "$out/console.log" 2>&1
      grep -E "STATS " "$out/console.log" | tail -1 | sed "s/^/[$INST $arm seed=$seed] /" >> "$LOG"
      echo "=== $INST $arm seed=$seed done $(date +%H:%M:%S)" >> "$LOG"
    done
  done
done
echo "AB-PAIRED-T60-DONE $(date)" >> "$LOG"
# paired summary
python3 - "$OUT" "$LOG" <<'PY'
import re, sys, statistics
out, log = sys.argv[1], sys.argv[2]
res = {}
for line in open(log, encoding='utf-8'):
    m = re.search(r'\[(\S+) (plain|itc4) seed=(\d+)\] STATS .*best=(\d+)', line)
    if m:
        res[(m.group(1), m.group(2), int(m.group(3)))] = int(m.group(4))
for inst in sorted({k[0] for k in res}):
    pairs = [(res[(inst,'plain',s)], res[(inst,'itc4',s)]) for s in range(1,13) if (inst,'plain',s) in res and (inst,'itc4',s) in res]
    if not pairs: continue
    gains = [(b-a)/a*100 for a,b in pairs]
    wins = sum(1 for a,b in pairs if b > a)
    print(f"{inst}: n={len(pairs)} plain_mean={statistics.mean(a for a,_ in pairs):.0f} "
          f"itc4_mean={statistics.mean(b for _,b in pairs):.0f} mean_gain={statistics.mean(gains):+.2f}% wins={wins}/{len(pairs)}")
PY
