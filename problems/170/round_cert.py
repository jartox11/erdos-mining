#!/usr/bin/env python3
"""Turns the floating-point output of frac.c into an integer certificate (standard library only).
usage: python round_cert.py raw.txt cert.json"""
import json, math, sys
L = open(sys.argv[1]).read().split('\n')
V = int(L[0]); E = list(map(int, L[1].split()))
Q = 10**9
comps = []
for line in L[2:]:
    if not line.strip(): continue
    z = list(map(float, line.split())); s = math.sqrt(z[0]); x = [round(Q*s*t) for t in z[1:]]
    if sum(x): comps.append({'diffuse': x[:V], 'atom': x[V:2*V], 'p0': x[2*V], 'p1': x[2*V+1]})
json.dump({'unit': Q, 'edges': E, 'components': comps}, open(sys.argv[2], 'w'), separators=(',', ':'))
print(len(comps), 'components')
