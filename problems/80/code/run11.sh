#!/bin/bash
# Erdos #80, order 11: all 1,018,997,864 graphs from geng, in 120 parts, each fed to both programs.
# Paths are those of our machine (/root/80-nauty, /root/nauty/geng).
cd /root/80-nauty; mkdir -p n11; rm -f n11/*
cat > p11.sh <<'P'
#!/bin/bash
/root/nauty/geng -q 11 $1/120 | tee >(./mk_check > n11/c_$1.tmp; mv n11/c_$1.tmp n11/c_$1.txt) | ./mk_geng noaut > n11/g_$1.tmp && mv n11/g_$1.tmp n11/g_$1.txt
P
chmod +x p11.sh; date > n11/start.txt
seq 0 119 | nice -n 10 xargs -P 3 -I{} ./p11.sh {}
sleep 20; date > n11/done.txt
