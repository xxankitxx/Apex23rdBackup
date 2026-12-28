cd /d/ApexOptions/research/ui30/rig
s(){ node shot.mjs --url "http://127.0.0.1:8843/?scenario=$1" --size $2 --wait $3 --out ../agents/B3_work/m_$1 --work ../agents/B3_work/chrome --eval "document.querySelectorAll('#fold-trade,#fold-chart').forEach(e=>e.open=true);${5:-1}" --text "$4" 2>&1 | grep -v "Error: S" ; }
s pending 1280x800 16 '#pos,#phase,#liveCard'
s gap20 1366x768 24 '#stale,#pbtag'
s full_orb 1280x800 25 '#pos .pb-rail'
