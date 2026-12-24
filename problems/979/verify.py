#!/usr/bin/env python3
"""Checker for the Erdos #979 (k = 4) data in this folder.  Standard library only.

  A. Control: plain exhaustive enumeration of all quadruples of primes <= 668 reproduces
     the published table M_4(1..4) = 64, 726724, 141339844, 199898912404.
  B. Certificates: every line of results/multi4.txt (n, multiplicity, representations) is
     checked (primality by trial division, ordering, exact sum), and the complete list of
     representations of n is recomputed from scratch (reps4.py) and compared.
  C. The census outputs in results/ are aggregated and compared (number of quadruples,
     checksum of all sums, number and checksum of the integers with exactly m
     representations for every m, list of the integers with >= 4 representations):
     numpy windows (enum4.py) against Node.js (enum4.mjs) on [0, 10^16); numpy residue
     classes (enum4_mod.py) against Node.js on its range; the log of the Node.js jobs of
     [10^16, 10^17) that were recomputed with numpy is matched against the Node.js output;
     the second complete pass of [10^16, 10^17) (enum4.py, other window boundaries) against
     the Node.js one, on the totals of the decade; the lists must coincide with
     results/multi4.txt; the validation run of search5.mjs on [10^16, 10^17) must list
     exactly the integers of results/multi4.txt of that decade in its three classes mod 221.
  D. Prints the statements that follow.

Usage: python verify.py            (a few minutes)
What this checker does NOT do: it does not repeat the exhaustive enumerations
(run enum4.mjs / enum4.py / enum4_mod.py for that; see WRITEUP.md).
"""
import glob, os, sys, time
from aggregate import aggregate
from reps4 import PairTable, primes_upto, iroot4

HERE = os.path.dirname(os.path.abspath(__file__))
t00 = time.time()


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


# ---------------------------------------------------------------- A
pr = primes_upto(668)
assert len(pr) == 121 and pr[-1] == 661
w = [p ** 4 for p in pr]
cnt = {}
ntup = 0
for i in range(len(pr)):
    for j in range(i, len(pr)):
        a = w[i] + w[j]
        for k in range(j, len(pr)):
            b = a + w[k]
            for l in range(k, len(pr)):
                s = b + w[l]
                cnt[s] = cnt.get(s, 0) + 1
            ntup += len(pr) - k
assert ntup == 9381251
N0 = 199898912404
assert 673 ** 4 + 48 > N0            # 673 is the next prime: nothing below N0 is missed
first = {}
for s, c in cnt.items():
    for r in range(1, c + 1):
        if s < first.get(r, 1 << 62):
            first[r] = s
assert [first[r] for r in (1, 2, 3, 4)] == [64, 726724, 141339844, 199898912404], first
assert max(c for s, c in cnt.items() if s <= N0) == 4
print(f"A. control OK: M_4(1..4) = 64, 726724, 141339844, 199898912404   [{time.time() - t00:.0f}s]")
del cnt

# ---------------------------------------------------------------- B
rows = []
for line in open(os.path.join(HERE, "results", "multi4.txt")):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    head, _, tail = line.partition("  ")
    parts = line.split(" ", 2)
    n, m = int(parts[0]), int(parts[1])
    quads = [tuple(int(x) for x in q.split()) for q in parts[2].split(";")]
    rows.append((n, m, quads))
T = PairTable(iroot4(max(n for n, m, q in rows)))
seen_primes = set()
for n, m, quads in rows:
    assert len(quads) == m == len(set(quads)), n
    for q in quads:
        assert len(q) == 4 and list(q) == sorted(q), (n, q)
        assert sum(p ** 4 for p in q) == n, (n, q)
        seen_primes.update(q)
    assert T.reps(n) == sorted(quads), ("representation list differs", n)
for p in sorted(seen_primes):
    assert is_prime(p), p
by_mult = {}
for n, m, quads in rows:
    by_mult.setdefault(m, []).append(n)
print(f"B. certificates OK: {len(rows)} integers, multiplicities "
      f"{ {m: len(v) for m, v in sorted(by_mult.items())} }; each list of representations "
      f"recomputed and found complete   [{time.time() - t00:.0f}s]")

# ---------------------------------------------------------------- C
R = os.path.join(HERE, "results")
STAT = ("N", "T", "c", "S", "list")


def same(x, y, what):
    for key in STAT:
        assert x[key] == y[key], (what, "differ in", key)


np_low = aggregate([os.path.join(R, "census_0_1e16.jsonl")])              # numpy, value windows
seg_names = ["node_0_1e12", "node_1e12_1e13", "node_1e13_1e14", "node_1e14_1e15", "node_1e15_1e16",
             "node_1e16_1e17"]
seg = [aggregate([os.path.join(R, s + ".jsonl")]) for s in seg_names]     # Node.js, per decade
for a, b in zip(seg, seg[1:]):
    assert a["range"][1] == b["range"][0]
assert seg[0]["range"][0] == 0 and np_low["range"] == [0, 10 ** 16]
node_low = aggregate([os.path.join(R, s + ".jsonl") for s in seg_names[:5]])
same(np_low, node_low, "numpy and Node censuses of [0, 10^16)")
print("C1. numpy (enum4.py) and Node.js (enum4.mjs) censuses of [0, 10^16) are identical:")
print(f"    N = {np_low['N']}, T = {np_low['T']}, c = {np_low['c']}")
for f in sorted(glob.glob(os.path.join(R, "mod_*.jsonl"))):                 # numpy, residue classes
    Xm = int(float(os.path.basename(f)[4:-6]))
    part = aggregate([os.path.join(R, s + ".jsonl") for s, a in zip(seg_names, seg) if a["range"][1] <= Xm])
    assert part["range"] == [0, Xm]
    same(aggregate([f]), part, "residue-class census and Node census of [0, %d)" % Xm)
    print(f"C2. residue-class census (enum4_mod.py) of [0, {Xm}) identical to the Node.js one: N = {part['N']}")
full = aggregate([os.path.join(R, s + ".jsonl") for s in seg_names])
X = full["range"][1]
# sampled jobs of the upper range recomputed with numpy (sample_check.py)
hi_jobs = {}
import json
for line in open(os.path.join(R, "node_1e16_1e17.jsonl")):
    if line.strip():
        j = json.loads(line)
        hi_jobs[j["lo"]] = j
sample = [l.split() for l in open(os.path.join(R, "sample_check.txt")) if l.strip() and not l.startswith("#")]
covered = 0
for lo, hi, n, ok in sample:
    j = hi_jobs[int(lo)]
    assert j["hi"] == int(hi) and j["N"] == int(n) and ok == "OK"
    covered += j["N"]
print(f"C3. Node.js census of [10^16, {X}): N = {seg[5]['N']}; {len(sample)} of its {len(hi_jobs)} jobs "
      f"({100 * covered / seg[5]['N']:.1f}% of the quadruples) were recomputed with numpy and agreed "
      f"(log: results/sample_check.txt; not repeated by this checker)")
np_hi = aggregate([os.path.join(R, "census_np_1e16_1e17.jsonl")])         # numpy, second complete pass
assert np_hi["range"] == seg[5]["range"] == [10 ** 16, 10 ** 17]
same(np_hi, seg[5], "numpy and Node censuses of [10^16, 10^17)")           # other windows: decade totals
assert max(np_hi["c"]) == max(seg[5]["c"]) == 4
print("C3b. numpy (enum4.py) and Node.js (enum4.mjs) censuses of [10^16, 10^17) are identical on the decade:")
print(f"    N = {np_hi['N']}, T = {np_hi['T']}, c = {np_hi['c']}, same S[m], same list of {len(np_hi['list'])}")
below = sorted((n, m) for n, m, q in rows if n < X)
assert below == full["list"], "multi4.txt and the census lists differ"
print(f"C4. results/multi4.txt lists exactly the integers below {X} with >= 4 representations found by the census")
print("    cumulative table (Node.js census):   X, quadruples, integers with exactly 1, 2, 3, 4 representations")
cum = {"N": 0, 1: 0, 2: 0, 3: 0, 4: 0}
for a in seg:
    cum["N"] += a["N"]
    for m in a["c"]:
        cum[m] += a["c"][m]
    assert max(a["c"]) <= 4
    print(f"    {a['range'][1]:.0e}  {cum['N']}  {cum[1]}  {cum[2]}  {cum[3]}  {cum[4]}")

sv = aggregate([os.path.join(R, "search_valid_1e16_1e17.jsonl")])        # search5.mjs on a decade of known answer
assert sv["range"] == seg[5]["range"]
want = [(n, m) for n, m in below if n >= sv["range"][0] and n % 221 in (68, 170, 204)]
assert sv["list"] == want and max(sv["c"]) == 4, "search5.mjs validation run and multi4.txt differ"
print(f"C5. search5.mjs on [10^16, {X}) lists exactly the {len(want)} integers of results/multi4.txt of that "
      f"decade that are 68, 170 or 204 mod 221, and none with 5 representations")

# ---------------------------------------------------------------- D
mmax = max(full["c"])
print("D. consequences (given the exhaustive runs):")
print(f"   U_4(n) <= {mmax} for every n < {X}; exactly {full['c'][4]} integers below {X} have 4 representations")
for m in sorted(by_mult):
    v = sorted(by_mult[m])
    outside = [n for n in v if n >= X]
    if outside:
        print(f"   integers above the exhaustive bound with exactly {m} representations "
              f"(certified in B; minimality NOT claimed): {outside}")
print(f"ALL CHECKS PASSED   [{time.time() - t00:.0f}s]")
