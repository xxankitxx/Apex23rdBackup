# run2.sh LABEL STATIC|- OPEN SECS SCENARIO...   one server on 8845, stopped at the end
cd D:/ApexOptions/research/ui30/rig; O=../build/B5_work; L=$1; S=$2; OP=$3; N=$4; shift 4
A=""; [ "$S" != "-" ] && A="--static $S"
node server.mjs --port 8845 --work $O/run_$L $A --minutes 28 > $O/server_$L.log 2>&1 & SP=$!
sleep 4
for sc in "$@"; do
  node shot.mjs --url "http://127.0.0.1:8845/?scenario=$sc" --size 1366x768 --wait 4 --out $O/p2_${L}_$sc --watch-eval "$(sed "s/SECS/$N/g;s/OPEN/$OP/g" $O/probe2.js)" > $O/p2_${L}_$sc.log 2>&1
done
kill $SP 2>/dev/null; sleep 1; echo done $L
