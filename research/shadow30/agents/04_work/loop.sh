cd /d/ApexOptions/research/shadow30/agents/04_work
for i in $(seq 40); do [ -e STOP ] && break; n=$(wc -l < two.jsonl); [ "$n" -ge 260 ] && break; nice -n 15 py -3.13 -B two.py 105 >> two.log 2>&1; done; tail -2 two.log
