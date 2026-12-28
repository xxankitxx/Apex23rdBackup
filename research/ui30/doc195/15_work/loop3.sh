#!/bin/bash
# one process at a time: set 1 (8 days each), then the whole-day set (3 days each); every process well under a minute
cd /d/ApexOptions/research/ui30/doc195/15_work
for i in 6 14 22 30 38; do n=$(printf "%02d" $i); [ -f out/v1_$n.done ] && continue; py -3.13 visits3.py 1 $i $((i+8)) out >> loop3.log 2>&1 && touch out/v1_$n.done; done
for i in $(seq 0 3 45); do n=$(printf "%02d" $i); [ -f out/v2_$n.done ] && continue; py -3.13 visits3.py 2 $i $((i+3)) out >> loop3.log 2>&1 && touch out/v2_$n.done; done
echo finished >> loop3.log
