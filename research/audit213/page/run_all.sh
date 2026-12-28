#!/bin/bash
# auditor "page": the seven scenarios, two sizes each, one page load per scenario
cd /d/ApexOptions/research/audit213/page
P=D:/ApexOptions/research/audit213/page
run(){ echo "=== $1 moments $2 $(date +%H:%M:%S)"; node shot2.mjs --url "http://127.0.0.1:8885/?scenario=$1" --sizes 1366x768,1536x830 --moments "$2" --out "$P/pics/$1" --work "$P/run" 2>&1; }
run held_win 8
run held_lose 8
run flat 8
run sale 8,52
run pending 5,22
run closed 8
run gap20 27,50
echo "=== ALL DONE $(date +%H:%M:%S)"
