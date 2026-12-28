# s.sh scenario wait size crop out [text]
cd /d/ApexOptions/research/ui30/rig
node shot.mjs --url "http://127.0.0.1:8843/?scenario=$1" --size $3 --wait $2 --out ../agents/B3_work/$5 --work ../agents/B3_work/chrome $( [ -n "$4" ] && echo --crop "$4") --eval "document.querySelectorAll('#fold-trade,#fold-chart,#fold-ideas,#fold-books,#fold-system').forEach(e=>e.open=true);document.querySelectorAll('${7:-.zz}').forEach(e=>e.open=true);1" --text "${6:-#daypnl}" 2>&1 | grep -v "^eval"
