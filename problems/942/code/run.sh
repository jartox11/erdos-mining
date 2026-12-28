#!/bin/sh
# Build and run the sweep (resumable: one file per 2^32 block in res/, finished blocks are skipped).
# Usage: ./run.sh START END THREADS     e.g. ./run.sh 1 31622776601684 4
g++ -O3 -march=native -fopenmp -o e942a e942a.cpp && mkdir -p res && ./e942a "$1" "$2" "$3" res
