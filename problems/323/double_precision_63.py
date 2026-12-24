#!/usr/bin/env python3
"""double_precision_63.py -- why a published value of f_{6,3}(10^16) is off by 1451.

All non-decreasing triples 0 <= a <= b <= c with a^6 + b^6 + c^6 <= 10^16 are generated; the number of distinct
sums is counted twice: with exact 64-bit integers, and with the sums (a^6 + b^6) + c^6 formed in IEEE double
precision (as a JavaScript program using ordinary numbers does).  Above 2^53 distinct integers can round to the
same double.  Runs in a few seconds; needs numpy.
"""
import numpy as np
k, X = 6, 10 ** 16
cmax = 0
while (cmax + 1) ** k <= X: cmax += 1
pw = [i ** k for i in range(cmax + 1)]
pwf = np.array(pw, dtype=np.float64)                    # correctly rounded powers
ints = []; dbls = []
pi = np.empty(0, dtype=np.int64); pf = np.empty(0, dtype=np.float64)
for c in range(cmax + 1):
    a = np.arange(c + 1)
    pi = np.concatenate((pi, np.array(pw[:c + 1], dtype=np.int64) + pw[c]))      # pairs (a, c): exact
    pf = np.concatenate((pf, pwf[:c + 1] + pwf[c]))                              # the same pairs in doubles
    keep = pi <= X - pw[c]
    ints.append(pi[keep] + pw[c]); dbls.append(pf[keep] + pwf[c])
ints = np.concatenate(ints); dbls = np.concatenate(dbls)
T = len(ints)
di = len(np.unique(ints)); dd = len(np.unique(dbls))
print(f'k = 6, X = 10^16: triples (including 0+0+0) = {T}')
print(f'distinct sums, exact integers (including 0): {di}   -> f_(6,3)(10^16) = {di - 1}, coincidences = {T - di}')
print(f'distinct sums, IEEE doubles   (including 0): {dd}   -> {di - dd} further sums merged by rounding')
print(f'triples with sum > 2^53: {int((ints > 2 ** 53).sum())}')
