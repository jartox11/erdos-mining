"""Checks the proof criterion of WRITEUP.md from the rad3 outputs.

usage: python collect850.py OUT_DIR ENUM_LOG Y K W
OUT_DIR contains part_<id>.txt (stdout of `rad3 Y K W id`); ENUM_LOG is the output of `check850.py enum Y K`.
"""
import re, sys, os
out_dir, enum_log, Y, K, W = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
ok, tested, chk, B = True, 0, 0, None
for i in range(W):
    path = os.path.join(out_dir, "part_%d.txt" % i)
    if not os.path.exists(path):
        print("missing", path); ok = False; continue
    lines = open(path).read().split("\n")
    lines = [l for l in lines if l.strip()]
    done = [l for l in lines if l.startswith("DONE")]
    other = [l for l in lines if not l.startswith("DONE")]
    if other:
        print("unit %d printed %d candidate lines, e.g. %s" % (i, len(other), other[0])); ok = False
    if len(done) != 1:
        print("unit %d: %d DONE lines" % (i, len(done))); ok = False; continue
    m = re.fullmatch(r"DONE Y=(\d+) K=(\d+) B=(\d+) W=(\d+) id=(\d+) tested=(\d+) triples=(\d+) hits=(\d+) unresolved=(\d+) chk=(\d+)", done[0])
    if not m:
        print("unit %d: bad DONE line" % i); ok = False; continue
    y, k, b, w, wid, t, tr, h, u, c = map(int, m.groups())
    if (y, k, w, wid) != (Y, K, W, i) or h or u or (B is not None and b != B):
        print("unit %d: inconsistent DONE line: %s" % (i, done[0])); ok = False
    B = b
    tested += t; chk = (chk + c) % 2 ** 64
m = re.search(r"ENUM Y=(\d+) K=(\d+) B=(\d+) tested=(\d+) chk=(\d+)", open(enum_log).read())
if not m:
    print("no ENUM line"); ok = False
else:
    y, k, b, t, c = map(int, m.groups())
    print("rad3 units : B=%s tested=%d chk=%d" % (B, tested, chk))
    print("independent: B=%d tested=%d chk=%d" % (b, t, c))
    if (y, k, b, t, c) != (Y, K, B, tested, chk):
        print("enumeration mismatch"); ok = False
print("RESULT:", "PROOF CRITERION MET for Y=%d K=%d" % (Y, K) if ok else "NOT MET")
sys.exit(0 if ok else 1)
