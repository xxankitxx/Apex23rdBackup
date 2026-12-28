#!/bin/bash
# runall.sh NAME : every page test of the mirror m_NAME, one at a time; the result lines go to the scratchpad file tests_NAME.txt
SP="C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/ag27"; cd D:/ApexOptions/research/ui30/doc195/27_work; : > "$SP/tests_$1.txt"
for f in "$SP/m_$1/tests/"*.cjs; do t=$(basename "$f" .cjs); [ "$t" = page188_cost ] || [ "$t" = live187_flicker_measure ] || bash mirror.sh run "$1" "$t" 170 >> "$SP/tests_$1.txt" 2>&1; done
for t in live187_flicker_measure page188_cost; do bash mirror.sh run "$1" "$t" 170 >> "$SP/tests_$1.txt" 2>&1; done; echo finished >> "$SP/tests_$1.txt"
