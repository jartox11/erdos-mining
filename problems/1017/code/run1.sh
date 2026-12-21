set -e
mkdir -p /root/1017-nauty && cd /root/1017-nauty
gcc -O2 -o dp_labelled dp_labelled.c && gcc -O2 -o cp_geng cp_geng.c
sha256sum dp_labelled.c cp_geng.c
for n in 5 6 7; do ./dp_labelled $n > dp$n.txt; /root/nauty/geng -q $n | ./cp_geng > geng$n.txt; done
grep -h "F=" dp7.txt | awk '{print $1,$2}' | tr '\n' ' '; echo
cat geng7.txt | cut -c1-200
( time ./dp_labelled 8 > dp8.txt ) 2>&1 | grep real
( time sh -c '/root/nauty/geng -q 8 | ./cp_geng > geng8.txt' ) 2>&1 | grep real
head -1 geng8.txt
