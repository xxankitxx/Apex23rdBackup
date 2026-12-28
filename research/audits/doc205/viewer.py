"""Create a portable, self-contained HTML view of reconciled results. No feeds or external scripts."""
import csv,json,sys
from pathlib import Path
from report205 import B,ORDER
interim='--interim'in sys.argv
dest=B/'interim' if interim else B
if interim and len(sys.argv)>2:
    assert sys.argv[2].isalnum()
    dest=B/('interim_'+sys.argv[2])
def readrows(name):
    with open(dest/'tables'/('results_'+name+'.csv'),encoding='utf-8-sig')as f:return list(csv.DictReader(f))
dayrows=readrows('partial_accounts' if interim else 'daily')
if not interim:
    for x in dayrows:x['net']=x['profit'];x['asOf']='Full tape'
days=sorted({x['day']for x in dayrows})
coverage=[] if interim else readrows('coverage')
if coverage:
    assert days==sorted(x['day'] for x in coverage if x['verified']=='True')
settings={'partial':interim,'dates':days,'accounts':ORDER,'rows':dayrows,'coverage':coverage}
ledger=readrows('partial_fills' if interim else 'fills')
settings['fills']=[{k:x[k]for k in ('day','account','start','end','book','key','regime','qty','buy','sell','fees','net','basis','reason')}for x in ledger]
assert len(settings['fills'])==sum(int(x['trades']) for x in dayrows)
assert len(dayrows)==len(ORDER)*len(days)
for x in dayrows:
    fills=[y for y in ledger if y['account']==x['account']and y['day']==x['day']]
    assert abs(sum(float(t['net'])for t in fills)-float(x['net']))<.01
prices=json.dumps(settings,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
out=dest/('Partial-205.html' if interim else 'Daily-205.html')
out.write_text(Path(__file__).with_name('comparison.html').read_text('utf8').replace('/*PAYLOAD*/',prices),'utf8')
print(out,len(days),len(ledger))

