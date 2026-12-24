#!/usr/bin/env python3
"""Plain-text form of the certificate for check2.c and simulate.c.  usage: python json2txt.py cert.json > cert.txt"""
import json, sys
C = json.load(open(sys.argv[1])); print(len(C['edges'])-1, len(C['components']), C['unit']); print(*C['edges'])
for c in C['components']: print(*c['diffuse'], *c['atom'], c['p0'], c['p1'])
