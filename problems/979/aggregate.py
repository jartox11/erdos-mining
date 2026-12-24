#!/usr/bin/env python3
"""Aggregate the JSON-lines output of enum4.py (value windows) or enum4_mod.py (classes).

Usage: python aggregate.py FILE [FILE ...]      (standard library only)
Prints the global statistics: N, T, c[m], S[m] and the sorted list of integers with
at least 4 representations.  Two runs covering the same range must print the same thing.
"""
import sys, json

M = 2 ** 64


def aggregate(files):
    N = T = 0
    c, S, lst = {}, {}, []
    spans = []
    for fn in files:
        for line in open(fn):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            N += r["N"]
            T = (T + r["T"]) % M
            for m, v in r["c"].items():
                c[int(m)] = c.get(int(m), 0) + v
            for m, v in r["S"].items():
                S[int(m)] = (S.get(int(m), 0) + v) % M
            lst += [tuple(x) for x in r["list"]]
            if "lo" in r:
                spans.append((r["lo"], r["hi"]))
    out = {"N": N, "T": T, "c": {m: c[m] for m in sorted(c)}, "S": {m: S[m] for m in sorted(S)},
           "list": sorted(lst)}
    if spans:
        spans.sort()
        for a, b in zip(spans, spans[1:]):
            assert a[1] == b[0], ("windows are not contiguous", a, b)
        out["range"] = [spans[0][0], spans[-1][1]]
    return out


if __name__ == "__main__":
    a = aggregate(sys.argv[1:])
    for k in ("range", "N", "T", "c", "S"):
        if k in a:
            print(k, "=", a[k])
    print("integers with >= 4 representations:", len(a["list"]))
    for n, m in a["list"]:
        print(n, m)
