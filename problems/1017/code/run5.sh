cd /root/1017-nauty
( time python3 check_certs.py certs7.txt --exact 7 > py7.txt ) 2>&1 | grep real; tail -1 py7.txt
( time python3 check_certs.py certs8.txt --exact 8 > py8.txt ) 2>&1 | grep real; tail -1 py8.txt; head -1 py8.txt
nohup sh -c 'python3 check_certs.py certs9.txt --exact 8 > py9.txt 2> py9.err' > /dev/null 2>&1 &
ls n10 | grep -c "part.*txt"; date
