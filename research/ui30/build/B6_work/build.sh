cd /d/ApexOptions/research/ui30/build/B6_work; mkdir -p static; cp -r /d/ApexOptions/apex/static/. static/ 
py -3.13 -B mk.py static/index.html 2>/dev/null; py -3.13 -B css.py static/style.css 2>/dev/null
