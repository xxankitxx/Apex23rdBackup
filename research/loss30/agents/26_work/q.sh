# retry when the queue is full
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do o=$(py -3.13 -B ../../run.py "$@" 2>&1); case "$o" in *"no place in"*) ;; *) echo "$o"; exit;; esac; done; echo gave up
