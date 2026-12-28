cd "D:/ApexOptions/research/ui30/break/K2"
until grep -q "queue finished" logs/queue.out; do sleep 3; done; sleep 2
node drive.mjs jobs/n.json --par 3 --sim sim3.mjs --static D:/ApexOptions/research/ui30/break/K2/copy2/static > logs/n.out 2>&1; sleep 2
node drive.mjs jobs/x.json --par 3 --sim sim3.mjs --static D:/ApexOptions/research/ui30/break/K2/copy_fix/static > logs/x.out 2>&1
echo queue2 finished >> logs/queue.out
