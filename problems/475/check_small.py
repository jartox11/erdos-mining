"""Independent cross-check for Erdős #475 on small primes (separate code from search.mjs).

For each prime p and each A ⊆ F_p\\{0} with 1 ∈ A, decide by complete DFS whether some
ordering has pairwise distinct partial sums.  With --forbid-zero the partial sum 0 is also
forbidden (control: any A with sum(A) ≡ 0 must then fail).

Prints, per p, the number of sets checked and the list/count of failing sets.
Usage: python -I check_small.py 5 7 11 13 [--forbid-zero]
"""
import sys
from itertools import combinations


def has_ordering(p, A, forbid_zero):
    A = list(A)
    t = len(A)
    used = [False] * t
    seen = set([0]) if forbid_zero else set()

    def go(depth, s):
        if depth == t:
            return True
        for i in range(t):
            if used[i]:
                continue
            s2 = (s + A[i]) % p
            if s2 in seen:
                continue
            used[i] = True
            seen.add(s2)
            if go(depth + 1, s2):
                return True
            used[i] = False
            seen.discard(s2)
        return False

    return go(0, 0)


def main():
    args = sys.argv[1:]
    forbid = "--forbid-zero" in args
    primes = [int(a) for a in args if a.isdigit()]
    for p in primes:
        others = list(range(2, p))
        checked, fails = 0, []
        for r in range(len(others) + 1):
            for rest in combinations(others, r):
                A = (1,) + rest
                checked += 1
                if not has_ordering(p, A, forbid):
                    fails.append(A)
        zero_sum = sum(1 for r in range(len(others) + 1) for rest in combinations(others, r)
                       if (1 + sum(rest)) % p == 0)
        print(f"p={p} checked={checked} expected={2 ** (p - 2)} failures={len(fails)} "
              f"zero_sum_sets={zero_sum} forbid_zero={forbid}")
        if fails and len(fails) <= 10:
            print("   ", fails)


if __name__ == "__main__":
    main()
