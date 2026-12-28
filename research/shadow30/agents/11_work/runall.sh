export PYTHONIOENCODING=utf-8
for c in wrong right; do nice -n 15 py -3.13 -B spike.py $c > spike_$c.txt 2>&1; done
nice -n 15 py -3.13 -B fs.py > fs.txt 2>&1; nice -n 15 py -3.13 -B fs2.py > fs2.txt 2>&1
nice -n 15 py -3.13 -B turn.py tape > turn_tape.txt 2>&1; nice -n 15 py -3.13 -B turn.py two > turn_two.txt 2>&1
echo done > runall.done
