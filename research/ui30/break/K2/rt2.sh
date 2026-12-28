cd "D:/ApexOptions/research/ui30/break/K2"; export K2STATIC=D:/ApexOptions/research/ui30/break/K2/copy9/static
until grep -q "r finished" logs/queue.out; do sleep 2; done; sleep 3
node real3.mjs rm_build "scenario=held_win&warm=60" jobs/rt/build.json > logs/rm_build.out 2>&1; sleep 2
for n in hide freeze hang cut; do node real.mjs rm_$n "scenario=held_win&warm=60" jobs/rt/$n.json > logs/rm_$n.out 2>&1; sleep 2; done
echo "rm finished" >> logs/queue.out
