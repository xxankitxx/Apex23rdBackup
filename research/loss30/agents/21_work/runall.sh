cd /d/ApexOptions/research/loss30/agents/21_work
for s in "$@"; do for t in 1 2 3 4 5 6; do py -3.13 -B ../../run.py $s > ${s%.py}.txt 2>&1; grep -q "no place" ${s%.py}.txt || break; done; done; echo done
