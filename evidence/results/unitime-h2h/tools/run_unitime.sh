#!/bin/bash
# Run UniTime cpsolver (ITC-2019 plug-in) on an ITC-2019 instance XML.
# Usage: run_unitime.sh <instance.xml> <run_dir> <timeout_sec> <seed> [extra props k=v ...]
# Writes cfg under <run_dir>/cfg.cfg, runs java, leaves output in <run_dir>/out/<timestamp>/
set -u
H2H=/Users/daniilmiroshnykov/code/dotnet/AcaTime.Common/experiments/learned-search/data/unitime-h2h
PLUGIN=$H2H/../cpsolver-itc2019
INST=$1
RUN=$2
TIMEOUT=$3
SEED=$4
shift 4

mkdir -p "$RUN"
CFG="$RUN/cfg.cfg"
cp "$H2H/cfg/base.cfg" "$CFG"
cat >> "$CFG" <<EOF
Termination.TimeOut=$TIMEOUT
General.Seed=$SEED
EOF
for kv in "$@"; do echo "$kv" >> "$CFG"; done

cd "$PLUGIN"
START=$(date +%s)
java -jar target/cpsolver-itc2019-1.0-SNAPSHOT.jar "$CFG" "$INST" "$RUN/out" > "$RUN/stdout.log" 2>&1
RC=$?
END=$(date +%s)
echo "rc=$RC wall=$((END-START))s cfg=$CFG" > "$RUN/meta.txt"
# locate newest output subdir
OUT=$(ls -dt "$RUN"/out/*/ 2>/dev/null | head -1)
echo "outdir=$OUT" >> "$RUN/meta.txt"
echo "rc=$RC wall=$((END-START))s out=$OUT"
