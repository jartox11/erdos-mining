#!/usr/bin/env python3
"""Recompute randomly chosen jobs of the Node.js census with the numpy program enum4.py.

For each sampled line of NODE.jsonl (a block [lo, hi) of consecutive value windows) the
census of exactly that block is recomputed by enum4.py (other language, binary search in
banded sorted lists, sorting instead of hashing) and the two records are compared:
N, T, c[m], S[m] for every m, and the list of integers with >= 4 representations.
One line "lo hi N OK" per verified job is appended to OUT.txt.

Usage: python sample_check.py NODE.jsonl OUT.txt how_many [seed] [processes] [lo_min]
       The jobs listing an integer with >= 5 representations are always recomputed.
"""
import sys, json, random, os, time
from multiprocessing import Pool
import enum4


def main():
    node, out = sys.argv[1], sys.argv[2]
    how_many = int(sys.argv[3])
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 979
    procs = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    lo_min = int(float(sys.argv[6])) if len(sys.argv) > 6 else 0
    jobs = [json.loads(l) for l in open(node) if l.strip()]
    jobs = [j for j in jobs if j["lo"] >= lo_min]
    done = set()
    if os.path.exists(out):
        done = {int(l.split()[0]) for l in open(out) if l.strip() and not l.startswith("#")}
    rng = random.Random(seed)
    must = [j for j in jobs if any(m >= 5 for n, m in j["list"])]
    pick = must + rng.sample(jobs, min(how_many, len(jobs)))
    seen, todo = set(), []
    for j in pick:
        if j["lo"] not in seen and j["lo"] not in done:
            seen.add(j["lo"]); todo.append(j)
    X1 = max(j["hi"] for j in jobs)
    print(f"{len(todo)} jobs to recompute ({len(must)} of them list an n with >= 5 representations)", flush=True)
    with Pool(procs, initializer=enum4._init, initargs=(X1,)) as pool, open(out, "a") as f:
        for j in todo:
            t = time.time()
            b = enum4.window_bounds(j["lo"], j["hi"], 1.2e8)
            parts = pool.map(enum4._work, [(i, b[i], b[i + 1]) for i in range(len(b) - 1)], chunksize=1)
            N = sum(p["N"] for p in parts)
            T = sum(p["T"] for p in parts) % 2 ** 64
            c, S, lst = {}, {}, []
            for p in parts:
                for m, v in p["c"].items():
                    c[m] = c.get(m, 0) + v
                for m, v in p["S"].items():
                    S[m] = (S.get(m, 0) + v) % 2 ** 64
                lst += p["list"]
            assert N == j["N"] and T == j["T"], ("N/T differ", j["lo"])
            assert c == {m: v for m, v in j["c"].items()}, ("c differs", j["lo"], c, j["c"])
            assert S == {m: v for m, v in j["S"].items()}, ("S differs", j["lo"])
            assert sorted(lst) == sorted(j["list"]), ("list differs", j["lo"])
            f.write(f"{j['lo']} {j['hi']} {N} OK\n"); f.flush()
            print(f"[{j['lo']}, {j['hi']}): N={N} identical ({time.time() - t:.0f}s)", flush=True)
    print("SAMPLE CHECK OK")


if __name__ == "__main__":
    main()
