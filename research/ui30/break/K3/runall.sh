#!/bin/bash
# K3: the four tapes one after the other, each with an empty browser memory
cd "D:/ApexOptions/research/ui30/break/K3"
export K3OUT="C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/k3"
clean(){ node ev.mjs "localStorage.clear();sessionStorage.clear();'empty'"; }
clean; node record.mjs loss full_loss 11:06:25 11:12:50 1 205
clean; node record.mjs apex full_apex 09:28:25 09:47:50 1 205
clean; node record.mjs orb full_orb 09:59:40 10:28:50 2 360
clean; node record.mjs ce held_lose 11:54:00 12:17:50 2 120
echo ALL DONE
