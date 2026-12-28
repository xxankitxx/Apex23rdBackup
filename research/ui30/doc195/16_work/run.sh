#!/bin/bash
# run.sh <spot|fut> <name> [seed]: all days in short pieces, one process at a time
cd /d/ApexOptions/research/ui30/doc195/16_work; S="$(cygpath -w "$A16")"
for a in 0 160 320 480 640 800; do e=$((a+160)); [ $a = 800 ] && e=2000; py -3.13 build.py $1 $a $e "$S\\$2_$a.npz" $3 || exit 1; done
