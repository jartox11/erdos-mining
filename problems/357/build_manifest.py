#!/usr/bin/env python3
"""Build results/manifest.json and results/witnesses.json from the raw logs in results/ (run after copying logs).
A log named <tag>_<n>_<N>.log with tag A = seg_chain, B = seg_chain_ref, F = seg_fast, T = seg_tab, W = seg_fwd."""
import os, re, json, hashlib, sys
rd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
none_logs, wit, found_logs = [], {}, []
for fn in sorted(os.listdir(rd)):
    m = re.fullmatch(r"([A-Z])_(\d+)_(\d+)\.log", fn)
    if not m: continue
    n, N = int(m.group(2)), int(m.group(3))
    lines = open(os.path.join(rd, fn)).read().splitlines()
    engine = lines[0].split()[0]
    res = [l for l in lines if l.startswith("RESULT")]
    if not res: print("no RESULT in", fn); continue
    p = res[0].split()
    if p[1] == "none" and len(p) == 6:
        none_logs.append({"file": fn, "engine": engine, "n": n, "N": N, "nodes": int(p[5]),
                          "sha256": hashlib.sha256(open(os.path.join(rd, fn), "rb").read()).hexdigest()})
    elif p[1] == "found":
        seq = [int(x) for x in res[0].split(":")[1].split()]
        wit.setdefault((n, N), {"n": n, "N": N, "seq": seq, "from": fn})
        found_logs.append({"file": fn, "engine": engine, "n": n, "N": N,
                           "sha256": hashlib.sha256(open(os.path.join(rd, fn), "rb").read()).hexdigest()})
partial = []
for fn in sorted(os.listdir(rd)):
    m = re.fullmatch(r"([A-Z])_(\d+)_(\d+)\.partial\.txt", fn)
    if m: partial.append({"file": fn, "n": int(m.group(2)), "N": int(m.group(3))})
json.dump({"none_logs": none_logs, "found_logs": found_logs, "partial_logs": partial}, open(os.path.join(rd, "manifest.json"), "w"), indent=1)
json.dump(sorted(wit.values(), key=lambda w: (w["n"], w["N"])), open(os.path.join(rd, "witnesses.json"), "w"), indent=1)
print(len(none_logs), "none logs;", len(wit), "witnesses")
