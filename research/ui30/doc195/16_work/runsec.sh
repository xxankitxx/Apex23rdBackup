#!/bin/bash
# runsec.sh <name> [seed]: the 46 recorded days in short pieces, one process at a time
cd /d/ApexOptions/research/ui30/doc195/16_work; S="$(cygpath -w "$A16")"
for a in 0 9 18 27 36; do e=$((a+9)); [ $a = 36 ] && e=99; py -3.13 sec.py "$S" $a $e "$S\\$1_$a.npz" $2 || exit 1; done
