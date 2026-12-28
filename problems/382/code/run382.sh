#!/bin/bash
# Erdos #382 on the RTX 4070 Ti (WSL2). Run from this folder:  bash run382.sh
set -e
nvcc -O3 -arch=native -o g382 g382.cu
echo "== validation 1: x in [5e7,1e8]; exact check of every reported run of width >= 12"
rm -f val1.txt; ./g382 50000000 100000000 31 12 val1.txt 2> val1.log
python3 verify382.py val1.txt 12 > val1_verified.txt
grep -q MISMATCH val1_verified.txt && { echo "VAL1 FAILED"; grep MISMATCH val1_verified.txt; exit 1; }
for p in 60263207 64636549 74422237 78621691 83323327 90572723; do grep -q "^$p .*OK" val1_verified.txt || { echo "VAL1 FAILED: $p"; exit 1; }; done
echo "VAL1 OK ($(tail -1 val1.log))"
echo "== validation 2: x in [2e9, 2^32): known widths 18 (p=2085144781), 19 (3068131987), 20 (3752843851)"
rm -f val2.txt; ./g382 2000000000 4294967295 31 17 val2.txt 2> val2.log
grep -E '^(2085144781|3068131987|3752843851) ' val2.txt || true
for p in 3752843851 3068131987 2085144781; do grep -q "^$p " val2.txt || { echo "VAL2 FAILED: $p missing"; exit 1; }; done
echo "VAL2 OK ($(tail -1 val2.log))"
echo "== production: p from 2^32 to 4e10, windows of 6e9"
W=(4294967296 10000000000 16000000000 22000000000 28000000000 34000000000 40000000000)
for i in 0 1 2 3 4 5; do
  a=${W[$i]}; b=$((${W[$((i+1))]}-1))
  [ -f done_$a ] && continue
  ./g382 $a $b 31 17 cand.txt 2> win_$a.log && touch done_$a
  echo "window $a..$b: $(tail -1 win_$a.log); best: $(grep -v '^#' cand.txt | sort -k4 -n | tail -1)"
done
echo "== exact verification of candidates with width >= 19"
python3 verify382.py cand.txt 19 | tee verified.txt
