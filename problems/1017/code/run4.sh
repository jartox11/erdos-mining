cd /root/1017-nauty
gcc -O2 -o cp_geng_c cp_geng.c
for n in 7 8 9; do /root/nauty/geng -q $n | ./cp_geng_c 0 certs$n.txt > gengc$n.txt; cmp gengc$n.txt geng$n.txt && echo same$n; done
wc -l certs7.txt certs8.txt certs9.txt
( time python3 check_certs.py certs7.txt --exact 7 > py7.txt ) 2>&1 | grep real; tail -1 py7.txt
( time python3 check_certs.py certs8.txt --exact 8 > py8.txt ) 2>&1 | grep real; tail -1 py8.txt
ls n10 | grep -c "part.*txt"; cat n10/start.txt; date
