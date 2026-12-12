#!/bin/bash
# Runs every experiment back to back and keeps going if one fails.
cd ~/cx/cache_ext
STATUS=~/cx/run_all4_status.txt
: > "$STATUS"
restore() { sudo swapon -a; echo on | sudo tee /sys/devices/system/cpu/smt/control >/dev/null; }
step() {
  echo "$(date '+%a %H:%M') START $1" | tee -a "$STATUS"
  if (cd "$(dirname "$2")" && ./"$(basename "$2")") > ~/cx/log4_$1.txt 2>&1; then r=OK; else r=FAILED; fi
  restore
  echo "$(date '+%a %H:%M') $r $1" | tee -a "$STATUS"
}
step f1_ycsb_rerun  eval/ycsb/run_sweep_rerun.sh
step f2_twitter_same eval/twitter/run_same.sh
step f3_fs_all      eval/filesearch/run_sweep3.sh
echo "$(date '+%a %H:%M') ALL DONE" | tee -a "$STATUS"
