cd /d/ApexOptions/research/ui30/rig
s(){ node shot.mjs --url "http://127.0.0.1:8843/?scenario=$1" --size $2 --wait $3 --out ../agents/B3_work/m_$1 --work ../agents/B3_work/chrome --eval "document.querySelectorAll('#fold-trade,#fold-chart').forEach(e=>e.open=true);${5:-1}" --text "$4" 2>&1 | grep -v "Error: S" ; }
s pending 1280x800 9 '#pos,#phase'
s full_loss 1366x768 20 '#pos,#daypnl,#tstats'
s gap20 1366x768 24 '#phase,#feed,#stale,#pos .pb-pnl,#pbtag,#posband .pb-chips'
s stall 1366x768 24 '#phase,#feed,#stale,#pbtag,#peerBooks'
s sale 1920x1080 45 '#tradeflash' "S.events=[{t:S.trades[0].time_out,k:'EXIT',x:'PE 25450 12 lots · 150.55 → 167.60 = +17.05 pts / ₹+13,299 (rule price, before charges) · LOCK · via spot_orb45 · account after charges ₹+13,338.30 estimated (x) · capital ₹1,34,149'}];tapeSound(S);1"
