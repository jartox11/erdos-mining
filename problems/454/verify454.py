# Erdos #454: quick check of the five largest records found (standard library only, a few seconds).
# For each row: p is prime; the W primes on each side of p are found by testing every integer with
# deterministic Miller-Rabin (valid below 3.3e24); S(i) = p_{n+i} + p_{n-i} - 2 p_n has minimum M over
# 1 <= i <= W, attained first at i. NOT checked here: the index n, the range i > W, and that no other record exists.
import sys
B = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
def is_prime(m):
    if m < 2: return False
    for q in B:
        if m % q == 0: return m == q
    d, s = m - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in B:
        x = pow(a, d, m)
        if x in (1, m - 1): continue
        for _ in range(s - 1):
            x = x * x % m
            if x == m - 1: break
        else: return False
    return True
def walk(p, step, w):
    out = []; p += step
    while len(out) < w:
        if is_prime(p): out.append(p)
        p += 2 if step > 0 else -2
    return out
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
for n, p, M, a in ((14839749733, 380215809577, 388, 2),
                   (71286106007, 1942933413221, 394, 3),
                   (118829630210, 3301864561819, 442, 4),
                   (537339645102, 15772292794637, 460, 1),
                   (572057021546, 16828465527443, 484, 2)):
    if not is_prime(p): sys.exit("not prime")
    up, dn = walk(p, 2, W), walk(p, -2, W)
    S = [u + d - 2 * p for u, d in zip(up, dn)]
    if min(S) != M or S.index(M) + 1 != a: sys.exit("MISMATCH at n=%d" % n)
    print("n=%d p=%d: S(1..6)=%s, min over i<=%d is %d at i=%d" % (n, p, S[:6], W, M, a))
print("OK")
