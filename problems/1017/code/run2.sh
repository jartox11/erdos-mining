cd /root/1017-nauty
python3 - <<'PY'
import re
def parse(f):
    d={}
    for l in open(f):
        m=re.match(r'e=(\d+)',l)
        if not m: continue
        h=re.search(r'hist:((?: \d+:\d+)+)',l)
        d[int(m.group(1))]=h.group(1).strip()
    return d
for n in (5,6,7,8):
    a,b=parse(f'dp{n}.txt'),parse(f'geng{n}.txt'); print(n,'histograms identical:',a==b,len(a))
PY
grep -o "e=[0-9]* F=[0-9]*" dp8.txt | tr '\n' ' '; echo
( time sh -c '/root/nauty/geng -q 9 | ./cp_geng > geng9.txt' ) 2>&1 | grep real
head -1 geng9.txt; grep -o "^e=[0-9]* classes=[0-9]* labelled=[0-9]* F=[0-9]* extremal_classes=[0-9]*" geng9.txt
