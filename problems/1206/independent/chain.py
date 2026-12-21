"""Derive the established range from results.json (output of indep_check.py)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))
W = {int(n): r for n, r in R["witness"].items()}
certs = sorted((r["N"], r["T"], r["cond"], name) for name, r in R["cert"].items() if r["ok"])
LB = {}          # established lower bound on tau(N), N up to 460
def lb(n):
    return LB.get(n, 0)
used = []
changed = True
while changed:
    changed = False
    for J, T, cond, name in certs:
        if cond and (J <= 375 or lb(J - 1) < T - 1):
            continue
        for n in range(J, 461):
            if lb(n) < T:
                LB[n] = T; changed = True
        if name not in used:
            used.append(name)
N1 = None
for n in range(375, 461):
    w = W[n]
    ok = w["ok"] and lb(n) == w["H"]
    print(n, "witness tau<=", w.get("H"), "cert tau>=", lb(n), "EXACT a(N)=%d" % w["S"] if ok else "open")
    if ok and (N1 is None or N1 == n - 1) and (n == 375 or N1 is not None):
        N1 = n
    elif N1 is not None and not ok and n == N1 + 1:
        pass
print("usable certificates:", used)
unusable = [c[3] for c in certs if c[3] not in used]
print("valid but not usable (hypothesis not established):", unusable)
# N1 = end of the initial run of exact values starting at 375
N1 = 374
while N1 + 1 <= 460 and W[N1 + 1]["ok"] and lb(N1 + 1) == W[N1 + 1]["H"]:
    N1 += 1
print("N1 =", N1 if N1 >= 375 else None)
