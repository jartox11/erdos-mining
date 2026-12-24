"""Compara, declaración a declaración, la copia de FCDefs/FCAdapter con los archivos oficiales de Formal Conjectures."""
import re, sys, os
A = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(A, "..", "ws", "Erdos593")
lee = lambda p: open(p, encoding="utf8").read().replace("\r\n", "\n")
INI = re.compile(r"^(?:@\[[^\]]*\]\s*)*(?:(?:public|noncomputable|protected|private)\s+)*(?:def|structure|theorem|lemma|abbrev|instance|class|inductive)\s+(\S+)", re.M)
def decl(t):
    t = re.sub(r"/-.*?-/", "", t, flags=re.S); t = re.sub(r"--.*", "", t)
    ms = list(INI.finditer(t)); out = []
    for i, m in enumerate(ms):
        b = t[m.start():ms[i+1].start() if i+1 < len(ms) else len(t)]
        b = re.split(r"\n(?=(?:end|namespace|section|open|variable|universe|omit|@\[expose\])\b)", b)[0]
        b = re.sub(r"@\[(?:category|to_additive)[^\]]*\]", "", b); b = re.sub(r"@\[\s*\]", "", b)
        out.append((m.group(1), re.sub(r"\s+", " ", b).strip()))
    return out
copia = decl(lee(os.path.join(W, "FCDefs.lean"))) + decl(lee(os.path.join(W, "FCAdapter.lean")))
mal = 0
for f in ("Hypergraph-Basic", "Hypergraph-Finite", "Hypergraph-Uniform"):
    for n, b in decl(lee(os.path.join(A, f"fc-{f}.lean"))):
        ig = [c for m, c in copia if m == n]
        est = "igual" if b in ig else "FALTA" if not ig else "DISTINTA"
        print(f"{f:20} {n:45} {est}")
        if est == "DISTINTA": mal += 1; print("  FC:   ", b[:600]); print("  copia:", ig[0][:600])
of = dict(decl(lee(os.path.join(A, "fc-593.lean"))))
for n in ("leviGraph", "erdos_593.answer", "erdos_593"):
    s = lambda b: re.sub(r":= by .*", "", b) if n == "erdos_593" else b
    ig = [s(c) for m, c in copia if m == n]; ok = s(of[n]) in ig; mal += not ok
    print(f"{'593.lean':20} {n:45} {'igual' if ok else 'DISTINTA'}")
    if not ok: print("  FC:   ", s(of[n])[:700]); print("  copia:", ig)
print("DISTINTAS:", mal)
