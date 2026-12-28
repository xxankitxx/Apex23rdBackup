cd "D:/ApexOptions/research/ui30/break/K2"; export K2STATIC=D:/ApexOptions/research/ui30/break/K2/copy3/static
for n in hide tabs down cut freeze hang; do node real.mjs rt_$n "scenario=held_win&warm=60" jobs/rt/$n.json > logs/rt_$n.out 2>&1; sleep 2; done
echo rt finished >> logs/queue.out
