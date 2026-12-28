cd "D:/ApexOptions/research/ui30/break/K2"
until grep -q "q finished" logs/queue.out; do sleep 3; done; sleep 2
node drive.mjs jobs/r.json --par 3 --sim sim3.mjs --static D:/ApexOptions/research/ui30/break/K2/copy8/static > logs/r.out 2>&1
echo "r finished" >> logs/queue.out
