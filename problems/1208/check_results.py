#!/usr/bin/env python3
"""Erdős #1208 / OEIS A271490, A193838: consistency check of the stored run outputs.

Re-reads results/ (Node.js program) and results/gpu-machine/ (C and CUDA programs) and checks every
equality claimed in WRITEUP.md.  For each file it checks that the parameters inside the file (k, n,
first_c, prefix) are the expected ones, that all tasks were done, and that the per-depth counts add up
to the reported total.  Exit code 0 iff everything agrees.

Depth conventions: the C and Node.js programs report nodes of depth >= 3 (their tasks are the depth-3
prefixes); the CUDA program reports nodes of depth >= 4 and, separately, the depth 1..4 counts of its
CPU prefix generation.  "Full" totals below are for depth >= 1.
"""
import json, os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
G = os.path.join(D, "gpu-machine")
bad = 0
def check(cond, msg):
    global bad
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond: bad += 1
    return cond
def sols_in(text, k, n):
    """solutions printed in a C/CUDA output, each re-verified here from its coordinates"""
    out = []
    for line in text.splitlines():
        if not line.startswith("SOL"): continue
        pts = [(int(a), int(b)) for a, b in re.findall(r"\((\d+),(\d+)\)", line)]
        out.append((tuple(sorted(pts)), good(pts, k, n)))
    return out
def good(pts, k, n):
    if len(pts) != n or len(set(pts)) != n or any(not (0 <= r < k and 0 <= c < k) for r, c in pts): return False
    d = [(a[0]-b[0])**2 + (a[1]-b[1])**2 for i, a in enumerate(pts) for b in pts[i+1:]]
    return len(set(d)) == len(d)
def parse(name, k, n, c, prefix):
    """returns (fields, nodes_by_depth, cpu_prefix_counts or None, text); parameters are checked"""
    t = open(os.path.join(G, name)).read()
    lines = [l for l in t.splitlines() if l.startswith("RESULT")]
    if len(lines) != 1 or "MISMATCH" in t or "ERROR" in t:
        check(False, f"{name}: exactly one RESULT line, no MISMATCH/ERROR"); return None
    r = dict(re.findall(r"(\w+)=(-?[\d.]+)", lines[0]))
    bd = [int(x) for x in re.search(r"nodes_by_depth:(.*)", t).group(1).split()]
    cp = re.search(r"cpu_prefix_nodes_by_depth:(.*)", t)
    cp = [int(x) for x in cp.group(1).split()] if cp else None
    ok = (int(r["k"]) == k and int(r["n"]) == n and int(r["first_c"]) == c and int(r.get("prefix", 3)) == prefix
          and int(r["tasks"]) > 0 and r.get("done", r["tasks"]) == r["tasks"]
          and sum(bd) == int(r["nodes"]) and bd[0] == int(r["tasks"]) and len(bd) == n - prefix + 1
          and r.get("unverified", "0") == "0")
    if cp is not None: ok = ok and len(cp) == prefix and cp[-1] == bd[0]
    if not check(ok, f"{name}: parameters k={k} n={n} first_c={c} prefix={prefix}, all tasks done, counts add up"): return None
    return r, bd, cp, t
def node(k, n, c):
    name = f"node_k{k}_n{n}.json" if c == -1 else f"node_k{k}_n{n}_c{c}.json"
    j = json.load(open(os.path.join(D, name)))
    ok = (j["k"] == k and j["n"] == n and j["first_c"] == c and j["prefix"] == 3 and j["done"] == j["tasks"]
          and j["solutions"] == len(j["sols"]) and sum(int(v) for v in j["nodes_by_first_c"].values()) == int(j["nodes"]))
    check(ok, f"{name}: parameters k={k} n={n} first_c={c}, all tasks done, counts add up")
    return j
def gpu_equals_c(g, cc):             # same tree: C depth >= 3 against GPU depth >= 4 plus its prefix counts
    return cc[1][1:] == g[1] and cc[1][0] == g[2][-2] and cc[0]["solutions"] == g[0]["solutions"]
def full(g): return int(g[0]["nodes"]) + sum(g[2][:-1])          # nodes of depth >= 1 from a GPU output

print("== main search: 18 x 18, n = 15")
total = 0
for c in range(9):
    g = parse(f"gpu_k18_n15_c{c}.txt", 18, 15, c, 4)
    if not g: continue
    check(g[0]["solutions"] == "0", f"  slice {c}: 0 solutions, {g[0]['nodes']} nodes of depth >= 4")
    total += full(g)
    second = False
    if os.path.exists(os.path.join(G, f"gpu2_k18_n15_c{c}.txt")):
        g2 = parse(f"gpu2_k18_n15_c{c}.txt", 18, 15, c, 4)
        second = check(bool(g2) and g2[1] == g[1] and g2[2] == g[2] and g2[0]["solutions"] == "0"
                       and g2[0]["threads"] != g[0]["threads"],
                       f"  slice {c}: GPU pass 2 (different thread count) has identical per-depth counts, 0 solutions")
    if os.path.exists(os.path.join(G, f"cpu_k18_n15_c{c}.txt")):
        cc = parse(f"cpu_k18_n15_c{c}.txt", 18, 15, c, 3)
        second = check(bool(cc) and gpu_equals_c(g, cc) and cc[0]["solutions"] == "0",
                       f"  slice {c}: C program has identical per-depth counts, 0 solutions") or second
    check(second, f"  slice {c}: confirmed by a second run")
check(total == 1531037516841, f"total nodes of depth >= 1: {total}")
slices = [parse(f"gpu_k18_n15_c{c}.txt", 18, 15, c, 4) for c in range(9)]
if all(slices):
    deep = sum(g[1][12 - 4] for g in slices); deeper = sum(sum(g[1][13 - 4:]) for g in slices)
    check(deep == 61 and deeper == 0, f"nodes with 12 points: {deep}; with 13 or more: {deeper}")
j = node(18, 15, 8); cc = parse("cpu_k18_n15_c8.txt", 18, 15, 8, 3)
check(bool(cc) and j["nodes"] == cc[0]["nodes"] and j["solutions"] == 0, "slice 8: Node.js total (depth >= 3) equals C total, 0 solutions")

print("== smaller grids: C = GPU per depth, Node.js total = C total")
for k, n, nsol in ((10, 10, 0), (11, 10, 6), (12, 11, 0), (14, 12, 0), (15, 13, 0), (16, 14, 0)):
    g = parse(f"gpu_k{k}_n{n}.txt", k, n, -1, 4); cc = parse(f"cpu_k{k}_n{n}.txt", k, n, -1, 3)
    if not (g and cc): continue
    check(gpu_equals_c(g, cc) and int(g[0]["solutions"]) == nsol, f"{k}x{k} n={n}: C = GPU at every depth, {nsol} solutions")
    sg, sc = sols_in(g[3], k, n), sols_in(cc[3], k, n)
    check(len(sg) == len(sc) == nsol and all(v for _, v in sg + sc) and {s for s, _ in sg} == {s for s, _ in sc},
          f"{k}x{k} n={n}: same {nsol} solution(s) from C and GPU, each re-verified here")
    if (k, n) != (16, 14):
        j = node(k, n, -1)
        sj = {tuple(sorted(map(tuple, s["points"]))) for s in j["sols"]}
        check(j["nodes"] == cc[0]["nodes"] and j["solutions"] == nsol and sj == {s for s, _ in sc}
              and all(good([tuple(p) for p in s["points"]], k, n) for s in j["sols"]),
              f"{k}x{k} n={n}: Node.js total equals C total, same solutions")
g = parse("gpu_k17_n14.txt", 17, 14, -1, 4)
check(bool(g) and g[0]["solutions"] == "0", "17x17 n=14: GPU, 0 solutions")

print("== odd chain behind the 17 x 17 control (Node.js; 15 x 15 also C and GPU above), 0 solutions each")
for k, n in ((5, 6), (7, 8), (9, 9), (11, 11), (13, 12), (15, 13)):   # 3 x 3: only 5 distinct distances, so at most 3 points
    j = node(k, n, -1); check(j["solutions"] == 0 and j["tasks"] > 0, f"{k}x{k} n={n}: 0 solutions, {j['nodes']} nodes of depth >= 3")

print("== 18 x 18, n = 14, slices 4..8 (single Node.js runs): no solution with first point (0,c), c >= 4")
for c in (4, 5, 6, 7, 8):
    j = node(18, 14, c); check(j["solutions"] == 0 and j["tasks"] > 0, f"slice {c}: 0 solutions, {j['nodes']} nodes of depth >= 3")

print("== chain of base cases (Node.js), 0 solutions each")
for k, n in ((4, 5), (6, 7), (8, 8), (10, 10), (12, 11), (14, 12)):
    j = node(k, n, -1); check(j["solutions"] == 0 and j["tasks"] > 0, f"{k}x{k} n={n}: 0 solutions, {j['nodes']} nodes of depth >= 3")

w = os.path.join(D, "witness_k18_n14.txt")
if os.path.exists(w):
    print("== 14-point witness in the 18 x 18 grid")
    pts = [tuple(map(int, l.split())) for l in open(w) if l.strip() and not l.startswith("#")]
    check(good(pts, 18, 14), f"witness_k18_n14.txt: 14 points of the 18 x 18 grid, 91 distinct distances: {pts}")
print("ALL CHECKS PASSED" if not bad else f"{bad} CHECK(S) FAILED"); sys.exit(1 if bad else 0)
