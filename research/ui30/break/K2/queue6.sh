cd "D:/ApexOptions/research/ui30/break/K2"; K="D:/ApexOptions/research/ui30/break/K2"
until grep -q "rm finished" logs/queue.out; do sleep 2; done; sleep 2
node drive.mjs jobs/s1.json --par 2 --sim sim5.mjs --static $K/copy9/static > logs/s1.out 2>&1
node drive.mjs jobs/s2.json --par 1 --sim sim5.mjs --static $K/copy9fix/static > logs/s2.out 2>&1
echo "s finished" >> logs/queue.out
