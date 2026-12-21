#!/usr/bin/env python3
"""Brute-force check of explicit sets for Erdos #790.
g(A) = size of the largest subset B of A such that no element of B is a sum of two or more
distinct other elements of B.  Prints g(A) for each example and checks the expected value."""
import itertools, sys

def sum_free(B):
    B = list(B)
    for i, t in enumerate(B):
        others = B[:i] + B[i+1:]
        for r in range(2, len(others) + 1):
            for S in itertools.combinations(others, r):
                if sum(S) == t:
                    return False
    return True

def g(A):
    A = sorted(A)
    assert len(set(A)) == len(A)
    best = 0
    for k in range(1, len(A) + 1):
        if any(sum_free(B) for B in itertools.combinations(A, k)):
            best = k
        else:
            break   # sum-freeness is hereditary, so no larger subset can be sum-free
    return best

EXAMPLES = [
    # (set, expected g)
    ([-4, -3, -1, 1, 2, 3, 4, 5, 6, 7], 4),                                  # n = 10
    (list(range(-5, 6)), 5),                                                   # n = 11
    ([-10, -7, -6, -5, -3, -1, 1, 2, 3, 4, 5, 7, 8, 9, 11], 5),                # n = 15
    ([-11, -10, -8, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 7, 9], 5),          # n = 16
    ([-11, -9, -8, -7, -6, -5, -3, -2, -1, 1, 2, 3, 4, 5, 7, 10], 5),          # n = 16
    ([-11, -10, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 5, 7, 9], 5),         # n = 16
    ([-12, -9, -8, -7, -6, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 11], 5),          # n = 16
]
if __name__ == '__main__':
    ok = True
    for A, e in EXAMPLES:
        v = g(A)
        print(f'n={len(A):2d} g={v} expected={e} {"OK" if v == e else "MISMATCH"}  {A}')
        ok &= (v == e)
    print('ALL OK' if ok else 'FAILED')
    sys.exit(0 if ok else 1)
