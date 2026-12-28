cd "D:/ApexOptions/research/ui30/break/K2"
until grep -q "all jobs done" logs/c.out; do sleep 3; done; sleep 2
node drive.mjs jobs/f.json --par 3 > logs/f.out 2>&1; sleep 2
node drive.mjs jobs/g.json --par 3 --sim sim2.mjs > logs/g.out 2>&1; sleep 2
node drive.mjs jobs/o.json --par 3 > logs/o.out 2>&1; sleep 2
node drive.mjs jobs/e.json --par 3 --static D:/ApexOptions/research/ui30/break/K2/copy_live/static > logs/e.out 2>&1; sleep 2
node drive.mjs jobs/d.json --par 3 > logs/d.out 2>&1
echo queue finished >> logs/queue.out
