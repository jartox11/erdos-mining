cd /root/1017-nauty
mkdir -p n10 && cd n10
cat > part.sh <<'P'
#!/bin/bash
r=$1
/root/nauty/geng -q 10 26:45 $r/120 | ../cp_geng26 26 > part$r.tmp && mv part$r.tmp part$r.txt
P
chmod +x part.sh
date > start.txt
nohup sh -c 'seq 0 119 | xargs -P 6 -I{} ./part.sh {}; date > done.txt' > log.txt 2>&1 &
sleep 45; ls | grep -c "part.*txt"; uptime
