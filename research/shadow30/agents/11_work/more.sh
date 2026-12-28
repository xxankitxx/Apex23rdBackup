export PYTHONIOENCODING=utf-8
while [ ! -f runall.done ]; do sleep 3; done
nice -n 15 py -3.13 -B last1.py > last1.txt 2>&1; echo done > more.done
