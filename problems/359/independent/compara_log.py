import re, subprocess, sys
log, bitmap, K, script = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
END = 2**K + 1
rows = []
for line in open(log):
    m = re.match(r"stage \[(\d+), (\d+)\): P=(\d+) .*terms_below=(\d+)", line)
    if m: rows.append(tuple(int(x) for x in m.groups()))
q = set()
for T, R, P, c in rows:
    for b in (T, R, P, P + 1):
        if b <= END: q.add(b)
out = subprocess.run(["node", script, bitmap, str(K)] + [str(b) for b in sorted(q)], capture_output=True, text=True)
if out.returncode: print(out.stderr); sys.exit(1)
res = {}
for l in out.stdout.split("\n"):
    m = re.match(r"(\d+) terms_below=(\d+) is_term=(\w+)", l)
    if m: res[int(m.group(1))] = (int(m.group(2)), m.group(3))
ok = bad = 0
for T, R, P, c in rows:
    if R > END: print(f"stage [{T},{R}) fuera de mi rango"); continue
    mine = res[R][0]
    # P debe ser término y el mayor por debajo de T; R - T <= P
    pchk = res[P][1] == "true" and res[P + 1][0] == res[T][0] and R - T <= P and P < T
    status = "OK" if (mine == c and pchk) else "DISCREPANCIA"
    if status == "OK": ok += 1
    else: bad += 1
    print(f"stage [{T},{R}) P={P} log={c} mio={mine} P_ok={pchk} R-T-P={R-T-P} {status}")
print("coinciden", ok, "discrepan", bad)
