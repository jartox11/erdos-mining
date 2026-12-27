#!/usr/bin/env bash
# Kernel replay of the 4136 modules: independent batches of 8, 10 at a time, waiting while less than 7 GB is available. Resumable.
T=/root/.elan/toolchains/leanprover--lean4---v4.34.1; export PATH=$T/bin:$PATH
export LEAN_PATH=/root/lean3/out:$(ls -d /root/lean3/ws/.lake/packages/*/.lake/build/lib/lean | tr "\n" ":"); export LEAN_NUM_THREADS=1
cd /root/lean3/ev3; mkdir -p rp; touch replay.log
grep '^ok ' replay.log | sort -u | awk '{print $2}' > done.txt; grep -vxFf done.txt mods.txt | shuf --random-source=mods.txt > todo.txt
one(){ while [ $(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo) -lt 7 ]; do sleep $((RANDOM%5+2)); done
 nice -n 19 lean --run Replay3.lean "$@" 2>&1 | grep --line-buffered -v '^$' >> replay.log; }
export -f one
xargs -P 10 -n 8 bash -c 'one "$@"' _ < todo.txt
echo "END ok=$(grep '^ok ' replay.log | sort -u | wc -l) other=$(grep -vc '^ok ' replay.log)"
