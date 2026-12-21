#!/usr/bin/env python3
"""Erdős #357 — independent verifier (Python standard library only; shares no code with the C engines).

It checks, from the files in results/ alone:
  1. every witness (results/witnesses.json) by brute force: strictly increasing, inside {1..N}, and all
     n(n+1)/2 segment sums pairwise distinct;
  2. every exhaustive-search log listed in results/manifest.json:
       - the list of tasks (pairs (s_1, s_2)) and the number of top nodes are recomputed here from the
         search rule and must equal the log's task lines, each present exactly once;
       - every task must be "none" and top_nodes + sum(task nodes) must equal the RESULT total;
       - logs of different engines implementing the same rule must agree task by task;
       - the sha256 of each log must match the manifest;
  3. small cases, re-searched here in pure Python with both rules ("basic" = room + cap, the rule of the
     reference engine of the Frontier Atlas; "chain" = the rule of seg_chain.c): verdicts must reproduce
     A364132(3..16), basic node counts must equal the published ones, chain node counts must equal the
     ones recorded by the C engines in results/small_counts.json;
  4. planted failures, which must all be rejected.
Usage: python verify.py [results_dir]
"""
import json, os, sys, hashlib, tempfile

# ---------- brute force ----------
def all_segment_sums(seq):
    out = []
    for i in range(len(seq)):
        s = 0
        for k in range(i, len(seq)):
            s += seq[k]; out.append(s)
    return out

def check_witness(n, N, seq):
    if len(seq) != n: return "wrong length"
    if any(type(x) is not int for x in seq): return "non-integer"
    if seq[0] < 1 or seq[-1] > N: return "out of range"
    if any(seq[i] >= seq[i + 1] for i in range(n - 1)): return "not increasing"
    ss = all_segment_sums(seq)
    if len(set(ss)) != len(ss): return "repeated segment sum"
    return None

# ---------- the two search rules, written from their definitions ----------
def children_basic(prefix, n, N):
    j = len(prefix); last = prefix[-1] if prefix else 0
    D = set(all_segment_sums(prefix)); ends = [sum(prefix[a:]) for a in range(j + 1)]   # includes 0
    if sum(1 for v in range(last + 1, N + 1) if v not in D) < n - j: return []
    return [x for x in range(last + 1, N - (n - j - 1) + 1) if all(e + x not in D for e in ends)]

def children_chain(prefix, n, N):
    j = len(prefix); r = n - j; last = prefix[-1] if prefix else 0
    D = set(all_segment_sums(prefix)); ends = [sum(prefix[a:]) for a in range(j + 1)]   # tv[a], includes 0
    blocked = lambda b: any(e + b in D for e in ends)
    C = [v for v in range(last + 1, N + 1) if v not in D]
    if r == 1: return [x for x in C if not blocked(x)]
    L = {}
    for u in reversed(C):
        L[u] = 1 + max([L[v] for v in C if v > u and u + v not in D], default=0)
    return [x for x in C if not blocked(x) and any(v > x and L[v] >= r - 1 and not blocked(x + v) for v in C)]

def search(n, N, children, limit=3 * 10**6):
    nodes = 0
    def rec(prefix):
        nonlocal nodes
        nodes += 1
        if nodes > limit: raise RuntimeError("node limit")
        if len(prefix) == n: return list(prefix)
        for x in children(prefix, n, N):
            got = rec(prefix + [x])
            if got: return got
        return None
    return rec([]), nodes

def frontier(n, N, children):
    """tasks (s1, s2) and number of nodes at depths 0 and 1"""
    tasks, top = [], 1
    for x1 in children([], n, N):
        top += 1
        for x2 in children([x1], n, N): tasks.append((x1, x2))
    return tasks, top

RULE = {"seg_fwd": children_basic, "seg_tab": children_basic, "seg_fast": children_basic,
        "seg_chain": children_chain, "seg_chain_ref": children_chain, "seg_chain_js": children_chain}

# ---------- logs ----------
def parse_log(path):
    """Strict parser: exactly one header and at most one RESULT line, nothing unrecognised."""
    head, tasks, result, problems = None, [], None, []
    with open(path, encoding="ascii", errors="replace") as f:
        for line in f:
            p = line.split()
            if not p: continue
            if p[0] in RULE:
                if head is not None: problems.append("second header")
                head = dict(kv.split("=") for kv in p[1:] if "=" in kv); head["engine"] = p[0]
            elif p[0] == "task":
                if len(p) != 5 or not all(x.isdigit() for x in p[1:4]) or int(p[3]) < 1:
                    problems.append("malformed task line"); continue
                tasks.append((int(p[1]), int(p[2]), int(p[3]), p[4]))
            elif p[0] == "RESULT":
                if result is not None: problems.append("second RESULT line")
                result = p[1:]
            else: problems.append("unrecognised line")
    return head, tasks, result, problems

def check_none_log(path, n, N, engine):
    head, tasks, result, problems = parse_log(path)
    if problems: return problems[0], None
    if head is None or result is None: return "incomplete log", None
    if head["engine"] != engine: return "engine name mismatch", None
    if int(head["n"]) != n or int(head["N"]) != N: return "wrong parameters", None
    if len(result) != 5 or result[0] != "none" or result[1] != "m" or int(result[2]) != n or int(result[3]) != N:
        return "RESULT line is not a full 'none' verdict", None
    exp, top = frontier(n, N, RULE[engine])
    got = [(a, b) for a, b, _, _ in tasks]
    if len(got) != len(set(got)): return "duplicated task", None
    if set(got) != set(exp): return "task list differs from the recomputed frontier", None
    if any(st != "none" for *_, st in tasks): return "a task is not 'none'", None
    if int(head["top_nodes"]) != top: return "top_nodes mismatch", None
    if top + sum(c for _, _, c, _ in tasks) != int(result[4]): return "node total mismatch", None
    return None, {(a, b): c for a, b, c, _ in tasks}

# published node counts of the reference engine segsum.c (techno-optimist/erdos-frontier-atlas, RESULT.json)
PUBLISHED_BASIC = {(3, 3): 3, (4, 4): 3, (5, 6): 7, (6, 9): 29, (7, 11): 57, (8, 12): 50, (9, 14): 90, (10, 17): 330,
                   (11, 20): 1538, (12, 23): 5358, (13, 24): 4116, (14, 28): 29063, (15, 29): 21445, (16, 32): 70558,
                   (17, 35): 204579, (18, 37): 308642, (19, 40): 895132, (20, 46): 12851475, (21, 49): 31641628,
                   (22, 51): 46355697, (23, 55): 186084296, (24, 59): 711795858, (25, 62): 1655411905,
                   (26, 66): 5938503642, (27, 68): 8443190723}
A364132 = [1, 2, 4, 5, 7, 10, 12, 13, 15, 18, 21, 24, 25, 29, 30, 33, 36, 38, 41, 47, 50, 52, 56, 60, 63, 67, 69, 75, 79]
# what the write-up claims: (n, N, minimal number of distinct engines with complete agreeing logs)
THEOREM_NONE = [(30, 81, 2), (31, 83, 1)]   # (31, 83): raise to 2 once the engine-B log is in results/
THEOREM_WITNESS = [(30, 82)]

def main():
    rd = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    fails = 0
    def report(ok, msg):
        nonlocal fails
        print(("PASS " if ok else "FAIL ") + msg)
        if not ok: fails += 1
    # 3. small cases
    for (n, N), cnt in PUBLISHED_BASIC.items():
        if cnt > 100000: continue
        w, nodes = search(n, N, children_basic)
        report(w is None and nodes == cnt, f"python/basic: none at n={n}, N={N}; {nodes} nodes (published: {cnt})")
    for n, a in enumerate(A364132, 1):
        if n < 3 or n > 16: continue
        for name, ch in (("basic", children_basic), ("chain", children_chain)):
            w1, _ = search(n, a - 1, ch); w2, _ = search(n, a, ch)
            report(w1 is None and w2 is not None and check_witness(n, a, w2) is None, f"python/{name}: A364132({n}) = {a}")
    sc = os.path.join(rd, "small_counts.json")
    if os.path.exists(sc):
        for e in json.load(open(sc)):
            if e["nodes"] > 400000: continue
            w, nodes = search(e["n"], e["N"], children_chain)
            report(w is None and nodes == e["nodes"], f"python/chain: none at n={e['n']}, N={e['N']}; {nodes} nodes (C engines: {e['nodes']})")
    # 3b. regression file produced by the C engines (one RESULT line per engine and case)
    rg = os.path.join(rd, "regress.txt")
    if os.path.exists(rg):
        basic, chain, found = {}, {}, {}
        for line in open(rg):
            p = line.split()
            if len(p) < 6 or p[1] != "RESULT": continue
            eng, verdict, n, N = p[0], p[2], int(p[4]), int(p[5])
            if verdict == "none":
                (basic if RULE[eng] is children_basic else chain).setdefault((n, N), {})[eng] = int(p[6])
            else:
                found.setdefault((n, N), {})[eng] = [int(x) for x in line.split(":")[1].split()]
        okb = all(set(d.values()) == {PUBLISHED_BASIC.get(k)} for k, d in basic.items())
        report(okb and len(basic) >= 20, f"regress.txt: basic engines give the published node counts on {len(basic)} 'none' searches "
               f"({sum(len(d) for d in basic.values())} runs, largest {max(max(d.values()) for d in basic.values())} nodes)")
        okc = all(len(set(d.values())) == 1 for d in chain.values()) and all(k[1] == A364132[k[0] - 1] - 1 for k in chain)
        two = [k for k, d in chain.items() if len(d) >= 2]
        report(okc and len(chain) >= 24, f"regress.txt: chain engines find none at N = A364132(n) - 1 for {len(chain)} values of n; "
               f"engines A and B give identical node counts on {len(two)} of them (largest {max(chain[k]['seg_chain'] for k in two)} nodes)")
        okf = all(k[1] == A364132[k[0] - 1] and all(check_witness(k[0], k[1], w) is None for w in d.values()) for k, d in found.items())
        report(okf and len(found) >= 24, f"regress.txt: chain engines find a valid sequence at N = A364132(n) for {len(found)} values of n")
        for e in (json.load(open(sc)) if os.path.exists(sc) else []):
            k = (e["n"], e["N"])
            if k in chain: report(set(chain[k].values()) == {e["nodes"]}, f"regress.txt agrees with small_counts.json at {k}")
    # 1. witnesses
    wit = json.load(open(os.path.join(rd, "witnesses.json")))
    for w in wit:
        err = check_witness(w["n"], w["N"], w["seq"])
        report(err is None, f"witness n={w['n']} in [1,{w['N']}]: " + (err or f"increasing, all {w['n']*(w['n']+1)//2} segment sums distinct"))
    # 2. logs
    man = json.load(open(os.path.join(rd, "manifest.json")))
    per = {}
    for e in man["none_logs"]:
        path = os.path.join(rd, e["file"])
        err, counts = check_none_log(path, e["n"], e["N"], e["engine"])
        report(err is None, f"{e['file']} ({e['engine']}): none at n={e['n']}, N={e['N']}: " + (err or f"complete ({len(counts)} tasks), total consistent"))
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        report(sha == e.get("sha256"), f"{e['file']}: sha256 matches the manifest")
        if counts is not None: per.setdefault((e["n"], e["N"], RULE[e["engine"]].__name__), []).append((e["file"], counts))
    for key, lst in sorted(per.items()):
        for i in range(1, len(lst)):
            report(lst[0][1] == lst[i][1], f"n={key[0]} N={key[1]}: {lst[0][0]} and {lst[i][0]} agree task by task ({key[2]})")
    # partial logs of a further engine: every task they contain must agree with a complete log
    for e in man.get("partial_logs", []):
        head, tasks, result, problems = parse_log(os.path.join(rd, e["file"]))
        ref = [c for (n_, N_, _), lst in per.items() if (n_, N_) == (e["n"], e["N"]) for _, c in lst]
        ok = bool(ref) and head is not None and not problems and all(st == "none" and ref[0].get((a, b)) == c for a, b, c, st in tasks)
        report(ok, f"{e['file']} ({head['engine'] if head else '?'}, partial): {len(tasks)} tasks of n={e['n']}, N={e['N']} agree with the complete log")
    # the theorem: required searches and witnesses must be present (not merely whatever the manifest lists)
    for (n, N, need) in THEOREM_NONE:
        engines = sorted({e["engine"] for e in man["none_logs"] if (e["n"], e["N"]) == (n, N)})
        counts = [c for (n_, N_, _), lst in per.items() if (n_, N_) == (n, N) for _, c in lst]
        ok = len(engines) >= need and len(counts) >= need and all(c == counts[0] for c in counts)
        report(ok, f"THEOREM: no {n}-term sequence in [1,{N}]: verified complete logs from {len(engines)} engine(s) {engines} (required: {need}), mutually consistent")
    for (n, N) in THEOREM_WITNESS:
        ok = any(w["n"] == n and w["seq"][-1] <= N and check_witness(n, N, w["seq"]) is None for w in wit)
        report(ok, f"THEOREM: a {n}-term sequence in [1,{N}] with distinct segment sums is present and valid")
    # 4. planted failures
    if wit:
        w = max(wit, key=lambda w: w["n"])
        bad = [1, 2, 3] + list(w["seq"][3:])
        report(check_witness(w["n"], w["N"], bad) is not None, "planted: witness starting 1, 2, 3 is rejected")
        bad = list(w["seq"]); bad[-1], bad[-2] = bad[-2], bad[-1]
        report(check_witness(w["n"], w["N"], bad) is not None, "planted: witness with two terms swapped is rejected")
        bad = list(w["seq"]); bad[-1] += 1
        report(check_witness(w["n"], w["N"], bad) is not None, "planted: witness exceeding N is rejected")
    if man["none_logs"]:
        e = man["none_logs"][0]; src = open(os.path.join(rd, e["file"])).read().splitlines()
        ti = [i for i, l in enumerate(src) if l.startswith("task")]
        def bump(line):
            p = line.split(); p[3] = str(int(p[3]) + 1); return " ".join(p)
        variants = {"a dropped task": src[:ti[3]] + src[ti[3] + 1:],
                    "a changed node count": src[:ti[5]] + [bump(src[ti[5]])] + src[ti[5] + 1:],
                    "a task marked FOUND": src[:ti[7]] + [src[ti[7]].replace("none", "FOUND")] + src[ti[7] + 1:],
                    "a duplicated task": src[:ti[2]] + [src[ti[2]]] + src[ti[2]:],
                    "a missing RESULT line": [l for l in src if not l.startswith("RESULT")],
                    "a second RESULT line": src + [l for l in src if l.startswith("RESULT")],
                    "a truncated tail": src[:len(src) // 2]}
        for name, lines in variants.items():
            with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as tf:
                tf.write("\n".join(lines) + "\n"); tp = tf.name
            err, _ = check_none_log(tp, e["n"], e["N"], e["engine"]); os.unlink(tp)
            report(err is not None, f"planted: a log with {name} is rejected ({err})")
    print("\nALL CHECKS PASSED" if fails == 0 else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
