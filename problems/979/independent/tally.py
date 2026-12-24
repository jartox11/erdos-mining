#!/usr/bin/env python3
"""Cumulative totals by powers of ten of a jsonl of windows (census31.py or the author's
files: same field names).  usage: python tally.py file.jsonl [file2.jsonl ...]"""
import sys, json

M = 1 << 64
rows = []
for fn in sys.argv[1:]:
    with open(fn) as f:
        rows += [json.loads(l) for l in f if l.strip()]
rows.sort(key=lambda r: r["lo"])
for a, b in zip(rows, rows[1:]):
    assert a["hi"] == b["lo"], ("gap or overlap", a["hi"], b["lo"])
N = T = 0
c, S, lst = {}, {}, []
print("range", rows[0]["lo"], rows[-1]["hi"], "windows", len(rows))
for r in rows:
    N += r["N"]
    T = (T + r["T"]) % M
    for m, x in r["c"].items():
        c[m] = c.get(m, 0) + x
    for m, x in r["S"].items():
        S[m] = (S.get(m, 0) + x) % M
    lst += r["list"]
    hi = r["hi"]
    s = str(hi)
    if s[0] == "1" and set(s[1:]) <= {"0"} or r is rows[-1]:
        print(json.dumps({"X": hi, "N": N, "T": T, "c": dict(sorted(c.items())),
                          "S": dict(sorted(S.items())), "n_list": len(lst)}))
assert N == sum(int(m) * x for m, x in c.items())
for n, m in sorted(lst):
    print(n, m)
