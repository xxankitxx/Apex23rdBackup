#!/bin/bash
# K3: my repairs on the present page: silences, reopened page, eight sales, results of zero, the pause, the passed target
cd "D:/ApexOptions/research/ui30/break/K3"
export STATIC="D:/ApexOptions/research/ui30/break/K3/fix2/static"
timeout 200 node silence.mjs fix2 > run/f2_silence.log 2>&1
timeout 150 node reopen.mjs > run/f2_reopen.log 2>&1
timeout 250 node edge3.mjs B > run/f2_eight.log 2>&1
timeout 150 node edge3.mjs C > run/f2_zero.log 2>&1
FRESH=1 timeout 100 node edge4.mjs FG > run/f2_pause.log 2>&1
STATIC="D:/ApexOptions/research/ui30/break/K3/snap2/static" FRESH=1 timeout 100 node edge4.mjs F > run/s2_pause.log 2>&1
echo ALL
