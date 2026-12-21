cd /root/1017-nauty
gcc -O2 -o cp_geng cp_geng.c && gcc -O2 -DHB=26 -o cp_geng26 cp_geng.c
/root/nauty/geng -q 8 | ./cp_geng | cmp - geng8.txt && echo same8
( time sh -c '/root/nauty/geng -q 10 0/2000 | ./cp_geng26 26 > t10.txt' ) 2>&1 | grep real
head -1 t10.txt; uptime
