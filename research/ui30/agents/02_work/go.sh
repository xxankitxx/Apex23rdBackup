cd /d/ApexOptions
py -3.13 -c "from apex.preview_server import run_preview; run_preview(8802)" > research/ui30/agents/02_work/prev.log 2>&1 &
P=$!
for i in $(seq 40); do curl -s -m 2 -o /dev/null http://127.0.0.1:8802/ && break; sleep 1; done
timeout 100 node research/ui30/agents/02_work/shot.mjs http://127.0.0.1:8802/ prev > research/ui30/agents/02_work/shot.txt 2>&1
kill $P
