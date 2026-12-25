#!/bin/sh
# Quick referee run (about 1-2 min on 1 core): certificates + exact k=3 frontier up to B=529 with engine B.
set -e
g++ -O3 -march=native -o engB engB.cpp
python3 check279.py tabla-k3.txt
for r in "76 172" "80 186" "90 238" "110 300" "120 $(sed -n 's/^k=3 A=120 maxB=\([0-9]*\).*/\1/p' tabla-k3.txt)" "139 479" "147 529" "155 571"; do ./engB 3 $r; done
