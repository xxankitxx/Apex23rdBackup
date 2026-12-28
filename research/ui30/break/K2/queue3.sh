cd "D:/ApexOptions/research/ui30/break/K2"
node drive.mjs jobs/v.json --par 3 --sim sim3.mjs --static D:/ApexOptions/research/ui30/break/K2/copy_fix3/static > logs/v.out 2>&1; sleep 2
node drive.mjs jobs/m.json --par 3 --sim sim3.mjs --static D:/ApexOptions/research/ui30/break/K2/copy4/static > logs/m.out 2>&1
echo queue3 finished >> logs/queue.out
