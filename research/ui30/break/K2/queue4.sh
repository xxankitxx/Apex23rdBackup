cd "D:/ApexOptions/research/ui30/break/K2"
until grep -q "queue3 finished" logs/queue.out; do sleep 3; done; sleep 2
node drive.mjs jobs/w.json --par 3 --sim sim3.mjs --static D:/ApexOptions/research/ui30/break/K2/copy_fix4/static > logs/w.out 2>&1
echo queue4 finished >> logs/queue.out
