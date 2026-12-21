#!/bin/bash
# Erdos #563, order 11.  b_G is invariant under complementation and C(11,2) = 55 is odd, so the classes with
# at most 27 edges are exactly half of all classes and suffice (class counts must then be doubled:
# merge.py --double).  Each part is fed to both programs.  qtab_geng2 is code/qtab_geng.c compiled
# under that name.  The seeds given to qfast are values attained by explicit 11-vertex graphs found
# in a first partial run; if one were too high, qfast would report classes=0 and merge.py would fail,
# and the unseeded qtab_geng result would disagree.
cd /root/563-nauty; mkdir -p n11; rm -f n11/*
cat > p11.sh <<'P'
#!/bin/bash
/root/nauty/geng -q 11 0:27 $1/120 | tee >(./qfast 4:1 5:2 6:5 7:8 8:12 9:17 10:22 11:27 > n11/f_$1.txt) | ./qtab_geng2 noaut > n11/g_$1.tmp && mv n11/g_$1.tmp n11/g_$1.txt
P
chmod +x p11.sh; date > n11/start.txt
seq 0 119 | xargs -P 3 -I{} ./p11.sh {}
sleep 3
python3 merge.py --double n11/g_*.txt > g11.txt; python3 merge.py --double n11/f_*.txt > f11.txt; date > n11/done.txt
# (on our run the two merge commands were repeated by hand after checking that every part file was complete)
