#!/usr/bin/env python3
"""Independent checker for certificate.json (Erdos #382). Standard library only, no factoring.
For every interval [u,v] with prime p it checks, with exact integer arithmetic:
  * every listed factor is prime: trial division up to its square root for factors < 10^12 (all factors
    of the interval members and p itself); deterministic Miller-Rabin for larger factors of the neighbours;
  * each row's factorisation multiplies back to n, and the rows are exactly u-1, u, ..., v+1;
  * every n in [u,v] has all prime factors <= p, and p^2 is in [u,v]  => the largest prime of the
    product is p and its exponent is >= 2, i.e. [u,v] is bad (LargestPrimeRepeated u v), width v-u;
  * u-1 and v+1 each have a prime factor > p  => the run of p-smooth integers around p^2 stops there.
Usage: python3 check382.py [certificate.json]      (a few seconds; --tamper runs planted-failure controls)"""
import json, sys
from math import isqrt
_cache={}
def _mr(n):  # Miller-Rabin with the first 13 prime bases: deterministic for n < 3.3e24 (Sorenson-Webster 2015)
    d=n-1; s=0
    while d%2==0: d//=2; s+=1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37,41):
        x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
def is_prime(q):
    """Trial division up to sqrt(q) for q < 10^12 (this covers p and every factor of the interval itself);
    only the large prime factors of the two neighbours u-1, v+1 use deterministic Miller-Rabin."""
    if q in _cache: return _cache[q]
    if q<2: ok=False
    elif q<4: ok=True
    elif q%2==0: ok=False
    elif q<10**12: ok=all(q%d for d in range(3,isqrt(q)+1,2))
    else: ok=_mr(q)
    _cache[q]=ok; return ok
def check(iv):
    p,u,v=int(iv["p"]),int(iv["u"]),int(iv["v"])
    assert is_prime(p), "p not prime"
    assert u<=p*p<=v and v-u==iv["width"], "p^2 not inside or width wrong"
    rows=iv["rows"]; assert [int(r["n"]) for r in rows]==list(range(u-1,v+2)), "rows are not u-1..v+1"
    for r in rows:
        n=int(r["n"]); prod=1; big=0
        for q,e in r["factors"]:
            q=int(q); assert e>=1 and is_prime(q), "factor %d of %d is not prime"%(q,n)
            prod*=q**e; big=max(big,q)
        assert prod==n, "factorisation of %d does not multiply back"%n
        if u<=n<=v: assert big<=p, "%d is not p-smooth"%n
        else: assert big>p, "neighbour %d is p-smooth"%n
    return p,u,v
def main():
    args=[a for a in sys.argv[1:] if not a.startswith("--")]
    cert=json.load(open(args[0] if args else "certificate.json"))
    if "--tamper" in sys.argv:
        import copy; caught=0
        base=cert["intervals"][0]
        t1=copy.deepcopy(base); t1["u"]=str(int(t1["u"])-1); t1["width"]+=1                # claim one more on the left
        t2=copy.deepcopy(base); t2["rows"][5]["factors"][0][1]+=1                           # wrong exponent
        t3=copy.deepcopy(base); t3["rows"][3]["factors"][-1][0]=str(int(t3["rows"][3]["factors"][-1][0])+2)  # wrong factor
        for t in (t1,t2,t3):
            try: check(t)
            except AssertionError as e: caught+=1; print("tamper caught:",e)
        print("TAMPER CONTROLS", "PASS" if caught==3 else "FAIL"); sys.exit(0 if caught==3 else 1)
    for iv in cert["intervals"]:
        p,u,v=check(iv); print("OK  width %d  [%d, %d]  p = %d" % (v-u,u,v,p))
    print("ALL CHECKS PASS; maximum width", max(iv["width"] for iv in cert["intervals"]))
if __name__=="__main__": main()
