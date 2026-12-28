cd D:/ApexOptions; B="py -3.13 -u -B research/ui30/rig/build_tape.py"; W=research/ui30/agents/01_work
( $B loss 2026-12-24 11:03 11:13 > $W/loss.txt 2>&1; $B ce 2026-12-24 11:52 12:18 > $W/ce.txt 2>&1 ) &
( $B apex 2026-12-24 09:25 09:48 > $W/apex.txt 2>&1 ) &
$B orb 2026-12-24 09:47 10:29 > $W/orb.txt 2>&1
wait
