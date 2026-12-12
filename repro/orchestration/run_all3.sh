#!/bin/bash
# Runs every experiment back to back and keeps going if one fails.
cd ~/cx/cache_ext
STATUS=~/cx/run_all3_status.txt
: > "$STATUS"
restore() { sudo swapon -a; echo on | sudo tee /sys/devices/system/cpu/smt/control >/dev/null; }
step() {
  echo "$(date '+%a %H:%M') START $1" | tee -a "$STATUS"
  if (cd "$(dirname "$2")" && ./"$(basename "$2")") > ~/cx/log3_$1.txt 2>&1; then r=OK; else r=FAILED; fi
  restore
  echo "$(date '+%a %H:%M') $r $1" | tee -a "$STATUS"
}
step a_fs_sizes     eval/filesearch/run_sweep2.sh
step b_ycsb_sweep   eval/ycsb/run_sweep2.sh
step c_twitter_more eval/twitter/run_more.sh
step d_twitter_pct  eval/twitter/run_pct.sh
step e_gs_long      eval/get-scan/run_gs_long.sh
step e_gs_5g        eval/get-scan/run_gs_5g.sh
echo "$(date '+%a %H:%M') ALL DONE" | tee -a "$STATUS"
