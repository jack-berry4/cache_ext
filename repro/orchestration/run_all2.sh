#!/bin/bash
# Runs every experiment back to back and keeps going if one fails.
cd ~/cx/cache_ext
STATUS=~/cx/run_all2_status.txt
: > "$STATUS"
restore() { sudo swapon -a; echo on | sudo tee /sys/devices/system/cpu/smt/control >/dev/null; }
step() {
  echo "$(date '+%a %H:%M') START $1" | tee -a "$STATUS"
  if (cd "$(dirname "$2")" && ./"$(basename "$2")") > ~/cx/log2_$1.txt 2>&1; then r=OK; else r=FAILED; fi
  restore
  echo "$(date '+%a %H:%M') $r $1" | tee -a "$STATUS"
}
step e2_twitter_lfu_mglru eval/twitter/run_short_lfu.sh
step e1_ycsb       eval/ycsb/run_short.sh
step e4_getscan    eval/get-scan/run_short.sh
step e3_ycsb_sweep eval/ycsb/run_sweep.sh
step e2_twitter_s3fifo eval/twitter/run_short_s3fifo.sh
echo "$(date '+%a %H:%M') ALL DONE" | tee -a "$STATUS"
