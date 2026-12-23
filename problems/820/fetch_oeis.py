#!/usr/bin/env python3
"""Erdos #820 -- downloads the two OEIS b-files used as external controls by check820.py (they are not
redistributed here) and verifies their SHA-256.

usage:  python fetch_oeis.py [DIR]        (default DIR: oeis_download)
        python check820.py results/H820.txt --oeis DIR

b263647.txt : A263647, numbers n with gcd(2^n - 1, 3^n - 1) = 1         (R. Israel)
b260119.txt : A260119, least k with gcd(2^n - 1, k^n - 1) = 1, n <= 10^4 (R. Israel; D. A. Corneth)
"""
import sys, os, hashlib, urllib.request

FILES = {
    'b263647.txt': ('https://oeis.org/A263647/b263647.txt', 'f43d8a7b3c037bb096f11c25ccc4b7995e2c16065ec068cee4e3e16f6e2eb1bf'),
    'b260119.txt': ('https://oeis.org/A260119/b260119.txt', '56fb9e493b7c91b7875509a541d404620913338a5fb39656bf108f3f57c2ac1b'),
}
d = sys.argv[1] if len(sys.argv) > 1 else 'oeis_download'
os.makedirs(d, exist_ok=True)
ok = True
for name, (url, sha) in FILES.items():
    req = urllib.request.Request(url, headers={'User-Agent': 'python-urllib (b-file fetch)'})
    data = urllib.request.urlopen(req, timeout=60).read()
    got = hashlib.sha256(data).hexdigest()
    open(os.path.join(d, name), 'wb').write(data)
    print(name, len(data), 'bytes', 'sha256', got, 'OK' if got == sha else 'DIFFERENT FROM THE RECORDED HASH ' + sha)
    ok &= got == sha
sys.exit(0 if ok else 1)
