#!/usr/bin/env python3
"""Erdos #1017 -- negative controls for check_certs.py.
Takes a valid certificate file (7 vertices), makes corrupted copies and confirms that
check_certs.py rejects every one of them (and accepts the original), in both modes
(--exact 7: every graph re-solved; --exact 6: only extremal graphs re-solved, as for n = 9).
Also feeds check_noniso.py a relabelled isomorphic copy, which it must reject.
Usage: negative_controls.py certs7.txt
"""
import sys, os, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
def run(lines, limit='7', prog='check_certs.py'):
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
        f.write(''.join(lines)); name = f.name
    cmd = [sys.executable, os.path.join(HERE, prog), name] + (['--exact', limit] if prog == 'check_certs.py' else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    os.unlink(name)
    return r.returncode == 0 and r.stdout.strip().endswith('PASS')

src = open(sys.argv[1]).readlines()
assert run(src), "original must pass"
i = next(k for k, l in enumerate(src) if l.startswith('F]~~w '))      # K7 minus 2 disjoint edges, cp 8
g6, c, part = src[i].split(); blocks = part.split('|')
tests = {}
t = list(src); del t[i]; tests['one graph removed (labelled count)'] = t
t = list(src); t.append(src[i]); tests['duplicate graph'] = t
t = list(src); t[i] = f"{g6} {int(c) - 1} {'|'.join(blocks[:-1])}\n"; tests['one block dropped (edge uncovered)'] = t
t = list(src); t[i] = f"{g6} {int(c) + 1} {part}|{blocks[0][:2]}\n"; tests['edge covered twice'] = t
t = list(src); t[i] = f"{g6} {int(c) - 1} {part}\n"; tests['stated cp differs from block count'] = t
j = next(k for k, l in enumerate(src) if l.startswith('F^~~w '))      # K7 minus an edge: replace by a false K7 block
t = list(src); t[j] = "F^~~w 1 0123456\n"; tests['block that is not a clique'] = t
# a correct but non-optimal partition of an extremal graph must be caught by the exact re-solve
k = next(k for k, l in enumerate(src) if l.startswith('F~~~w '))
t = list(src); t[k] = "F~~~w 21 " + '|'.join(f"{a}{b}" for a in range(7) for b in range(a + 1, 7)) + "\n"
tests['valid but non-optimal partition of K7 (exact re-solve)'] = t
t = [l for l in src if sum(bin(ord(ch) - 63).count('1') for ch in l.split()[0][1:]) != 10]
tests['all graphs with 10 edges removed'] = t
t = list(src); t.append(f"{g6}? {c} {part}\n"); tests['same graph again with padded graph6'] = t
ok = True
assert run(src, '6'), "original must pass in extremal-only mode"
for name, lines in tests.items():
    rejected = not run(lines); ok &= rejected
    print(f"{'rejected' if rejected else 'ACCEPTED (BAD)'}: {name}")
name = 'valid but non-optimal partition of K7 (exact re-solve)'
rejected = not run(tests[name], '6'); ok &= rejected
print(f"{'rejected' if rejected else 'ACCEPTED (BAD)'}: {name} [extremal-only mode, --exact 6]")
# check_noniso.py: accepts the original, rejects a relabelled copy of the path-like graph F??Fo
assert run(src, prog='check_noniso.py'), "check_noniso must accept the original"
def enc(n, edges):
    bits = [1 if (i, j) in edges else 0 for j in range(1, n) for i in range(j)]
    bits += [0] * (-len(bits) % 6)
    return chr(63 + n) + ''.join(chr(63 + int(''.join(map(str, bits[k:k + 6])), 2)) for k in range(0, len(bits), 6))
copy = enc(7, {(0, 1), (0, 2), (0, 3), (0, 4), (0, 5)})        # a star K_{1,5} + isolated vertex, relabelled
assert copy not in {l.split()[0] for l in src}
rejected = not run(src + [copy + " 5 01|02|03|04|05\n"], prog='check_noniso.py'); ok &= rejected
print(f"{'rejected' if rejected else 'ACCEPTED (BAD)'}: relabelled isomorphic copy (check_noniso.py)")
print("NEGATIVE CONTROLS PASS" if ok else "NEGATIVE CONTROLS FAIL")
