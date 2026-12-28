#!/bin/bash
# K3: the present page (snap2): the 23 made-up trades alone, then the losing trade and the real data pause at true speed
cd "D:/ApexOptions/research/ui30/break/K3"
export K3OUT="C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/k3"
STATIC="D:/ApexOptions/research/ui30/break/K3/snap2/static" timeout 400 node edge2.mjs > run/s3_edge2.log 2>&1
clean(){ node ev.mjs "localStorage.clear();sessionStorage.clear();'empty'"; }
node ev.mjs go http://127.0.0.1:8863/rig >/dev/null 2>&1
clean; node record.mjs now_loss full_loss 11:06:25 11:11:40 1 205 > run/now_loss.log 2>&1
clean; node record.mjs now_apex full_apex 09:43:30 09:47:10 1 205 > run/now_apex.log 2>&1
echo ALL DONE
