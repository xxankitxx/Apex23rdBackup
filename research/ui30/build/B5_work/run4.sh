# positive control: a style rule hides two folds for three seconds; the probe must report it
cd D:/ApexOptions/research/ui30/rig; O=../build/B5_work
node server.mjs --port 8845 --work $O/run_final --minutes 10 > $O/server_ctl.log 2>&1 & SP=$!
sleep 4
P="$(sed "s/SECS/14/g;s/OPEN/1/g" $O/probe2.js)"
node shot.mjs --url "http://127.0.0.1:8845/?scenario=held_win" --size 1366x768 --wait 4 --out $O/p2_check --watch-eval "((()=>{const w=setInterval(()=>{if(!window.__probeOn)return;clearInterval(w);setTimeout(()=>{const y=document.createElement('style');y.textContent='#sessionZones,#sessionQueue{display:none!important}';document.head.append(y);setTimeout(()=>y.remove(),3000);},4000);},100);})(),$P)" > $O/p2_check.log 2>&1
node shot.mjs --url "http://127.0.0.1:8845/?scenario=held_win" --size 1366x900 --wait 14 --eval "$(cat $O/open_session.js)" --out $O/session_open --crop "#sessionEvidence" --full > $O/session_open.log 2>&1
kill $SP 2>/dev/null; sleep 1; echo done run4
