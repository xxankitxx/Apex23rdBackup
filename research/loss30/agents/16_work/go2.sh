#!/bin/bash
cd /d/ApexOptions/research/loss30; o=agents/16_work/out/$1; shift; mkdir -p agents/16_work/out
for t in 1 2 3 4 5 6 7 8; do py -3.13 -B run.py "$@" > "$o" 2>&1; grep -q "QUEUE: no place" "$o" || break; done
