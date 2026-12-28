# repeat a job script through the queue until it says ALLDONE
for i in $(seq 40); do bash q.sh "$@" >> loop_$1.log 2>&1; tail -4 loop_$1.log | grep -q "ALLDONE\|Error" && break; done
