# run.sh STATIC scenario-query out
cd "$(dirname "$0")"
node ../../rig/server.mjs --port 8822 --static "$1" --work rig --warm 12 --minutes 9 > rig/srv.log 2>&1 & P=$!
sleep 2
timeout 420 node ../../rig/shot.mjs --url "http://127.0.0.1:8822/?$2" --size 1366x768 --wait 6 --work rig --out rig/$3 --eval "$(cat ${4:-probe.js})" 2>&1
kill $P; tail -3 rig/srv.log
