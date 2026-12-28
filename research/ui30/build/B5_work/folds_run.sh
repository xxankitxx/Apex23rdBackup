# folds_run.sh LABEL STATIC|- SCENARIO...   one server on 8845, one minute watched per scenario at speed 1, then the server is stopped
cd D:/ApexOptions/research/ui30/rig; O=../build/B5_work; L=$1; S=$2; shift 2
A=""; [ "$S" != "-" ] && A="--static $S"
node server.mjs --port 8845 --work $O/run_$L $A --minutes 25 > $O/server_$L.log 2>&1 & SP=$!
sleep 4
for sc in "$@"; do
  node shot.mjs --url "http://127.0.0.1:8845/?scenario=$sc" --size 1366x768 --wait 4 --out $O/folds_${L}_$sc --watch-eval "$(sed "s/SECS/60/g" $O/folds_probe.js)" > $O/folds_${L}_$sc.log 2>&1
done
kill $SP 2>/dev/null; sleep 1; echo done $L
