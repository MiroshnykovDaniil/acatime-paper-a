#!/bin/bash
# Master head-to-head benchmark: OUR ga_lns_roompolish vs UniTime cpsolver (ITC-2019).
# Sequential, AC power + lowpowermode=0 checked before every run.
set -u
NEW=/Users/daniilmiroshnykov/code/dotnet/AcaTime.Common
H2H=$NEW/experiments/learned-search/data/unitime-h2h
LOG=$H2H/runs/master.log
SEEDS="${SEEDS:-1 2 3}"
# T_seed = documented lower bound of our seed-construction pipeline (seconds):
#  tg-fal17 seed-7800: targeted LNS 120s + warm 240s + second warm ~240s = 600s
#  tg-spr18 seed-23148: full-soft LNS 120s + group LNS 300s = 420s
TSEED_FAL17=${TSEED_FAL17:-600}
TSEED_SPR18=${TSEED_SPR18:-420}

: > "$LOG"
echo "H2H-START $(date) seeds=$SEEDS tseed_fal17=$TSEED_FAL17 tseed_spr18=$TSEED_SPR18" >> "$LOG"

check_power() {
  local phase=$1
  local lpm src
  lpm=$(pmset -g | awk '/lowpowermode/ {print $2; exit}')
  src=$(pmset -g batt | head -1)
  if [ "$lpm" != "0" ] || ! echo "$src" | grep -q "AC Power"; then
    echo "ABORT-LPM/PWR phase=$phase lpm=$lpm batt='$src' $(date)" | tee -a "$LOG" >&2
    exit 2
  fi
}

run_unitime() { # ds xml timeout seed
  local ds=$1 xml=$2 timeout=$3 seed=$4
  local run=$H2H/runs/$ds/unitime-t${timeout}-s${seed}
  if [ -f "$run/meta.txt" ] && ls "$run"/out/*/solution.xml >/dev/null 2>&1; then
    echo "[unitime $ds t$timeout s$seed] already done, skip" >> "$LOG"; return 0
  fi
  check_power "before unitime $ds t$timeout s$seed"
  echo "[unitime $ds t$timeout s$seed] start $(date +%H:%M:%S)" >> "$LOG"
  "$H2H/tools/run_unitime.sh" "$xml" "$run" "$timeout" "$seed" >> "$LOG" 2>&1
  check_power "after unitime $ds t$timeout s$seed"
  python3 "$H2H/tools/score_unitime.py" "$run" "$xml" "$H2H/out/unitime-$ds.jsonl" >> "$LOG" 2>&1
  echo "[unitime $ds t$timeout s$seed] scored $(date +%H:%M:%S)" >> "$LOG"
}

run_ours() { # ds seed
  local ds=$1 seed=$2
  local run=$H2H/runs/$ds/ours/run-ga_lns_roompolish-s${seed}
  if [ -f "$run/meta.txt" ]; then
    echo "[ours $ds s$seed] already done, skip" >> "$LOG"; return 0
  fi
  check_power "before ours $ds s$seed"
  echo "[ours $ds s$seed] start $(date +%H:%M:%S)" >> "$LOG"
  "$H2H/tools/run_ours.sh" "$ds" "$seed" "$run" >> "$LOG" 2>&1
  check_power "after ours $ds s$seed"
  echo "[ours $ds s$seed] done $(date +%H:%M:%S)" >> "$LOG"
}

# ---------- OUR runs (60 s) ----------
for ds in tg-fal17 tg-spr18 tg-fal17-cold; do
  for s in $SEEDS; do run_ours "$ds" "$s"; done
done
for ds in tg-fal17 tg-spr18 tg-fal17-cold; do
  case $ds in
    tg-fal17|tg-fal17-cold) xml=$NEW/itc2019-benchmark/data/tg-fal17_reduced.xml; meta=$NEW/itc2019-benchmark/out/tg-fal17/meta.json;;
    tg-spr18) xml=$NEW/itc2019-benchmark/data/tg-spr18_reduced.xml; meta=$NEW/itc2019-benchmark/out/tg-spr18/meta.json;;
  esac
  python3 "$H2H/tools/score_ours.py" "$H2H/runs/$ds/ours" "$xml" "$meta" "$H2H/out/ours-$ds.jsonl" >> "$LOG" 2>&1
done

# ---------- UniTime runs ----------
for s in $SEEDS; do run_unitime tg-fal17 "$NEW/itc2019-benchmark/data/tg-fal17_reduced.xml" 60 "$s"; done
for s in $SEEDS; do run_unitime tg-fal17 "$NEW/itc2019-benchmark/data/tg-fal17_reduced.xml" $((TSEED_FAL17+60)) "$s"; done
for s in $SEEDS; do run_unitime tg-spr18 "$NEW/itc2019-benchmark/data/tg-spr18_reduced.xml" 60 "$s"; done
for s in $SEEDS; do run_unitime tg-spr18 "$NEW/itc2019-benchmark/data/tg-spr18_reduced.xml" $((TSEED_SPR18+60)) "$s"; done

echo "H2H-ALL-DONE $(date)" >> "$LOG"
echo "ALL DONE $(date)"
