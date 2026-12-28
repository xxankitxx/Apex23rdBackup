bash run2.sh final - 1 60 held_win held_lose gap3
# does the probe see a fold that is switched off for three seconds? and one picture of the open folds
cd D:/ApexOptions/research/ui30/rig; O=../build/B5_work
node server.mjs --port 8845 --work $O/run_final $A --minutes 10 > $O/server_final2.log 2>&1 & SP=$!
sleep 4
P="$(sed "s/SECS/14/g;s/OPEN/1/g" $O/probe2.js)"
node shot.mjs --url "http://127.0.0.1:8845/?scenario=held_win" --size 1366x768 --wait 4 --out $O/p2_check --watch-eval "(setTimeout(()=>{const e=document.getElementById('sessionZones'),h=setInterval(()=>{e.hidden=true;},20);setTimeout(()=>{clearInterval(h);e.hidden=false;},3000);},9000),$P)" > $O/p2_check.log 2>&1
node shot.mjs --url "http://127.0.0.1:8845/?scenario=held_win" --size 1366x900 --wait 12 --eval "$(cat $O/open_session.js)" --out $O/session_open --crop "#sessionEvidence" > $O/session_open.log 2>&1
kill $SP 2>/dev/null; sleep 1; echo done run3
