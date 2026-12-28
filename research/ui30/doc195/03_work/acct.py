"""Agent 03: the account's own trades, from the day exports trades_<day>.csv, matched to the ledger book by book. No pandas."""
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,csv,os,collections,json,time
t0=time.time(); R='D:/ApexOptions/'; H=R+'research/ui30/doc195/03_work/'
L=[r for r in csv.DictReader(open(H+'ledger_all.csv',encoding='utf-8'))]
print('rows',len(L),'books',len({r['book'] for r in L}),'days',len({r['day'] for r in L}),f'{time.time()-t0:.0f}s',flush=True)
def f(x): return float(x)
def sig(r): return (r['time_in'],r['time_out'],r['rr'],round(f(r['strike'])),int(f(r['qty'])),round(f(r['entry']),2),round(f(r['exit']),2))
by=collections.defaultdict(lambda: collections.defaultdict(set)); n=collections.Counter()
for r in L:
    n[r['day'],r['book']]+=1
    if r['exit'] and r['entry']: by[r['day']][sig(r)].add(r['book'])
tot=0; out={}
for p in sorted(glob.glob(R+'data/paper/trades_20*.csv')):
    d=os.path.basename(p)[7:17]; ex=list(csv.DictReader(open(p,encoding='utf-8-sig'))); tot+=len(ex)
    if not ex: continue
    c=collections.Counter(); hit=0
    for t in ex:
        b=by[d].get(sig(t),()); hit+=bool(b); c.update(b)
    full=[b for b,k in c.items() if k==len(ex)==n[d,b]]
    out[d]=dict(n=len(ex),books=full); print(d,len(ex),'matched',hit,full[:8],flush=True)
print('exported',tot,'days',len(out)); json.dump(out,open(H+'acct_books.json','w'))
print('apex_edge rows',sum(v for (d,b),v in n.items() if b=='apex_edge'),'days',sorted(d for (d,b) in n if b=='apex_edge')[:1],'spot_orb45',sum(v for (d,b),v in n.items() if b=='spot_orb45'),sorted(d for (d,b) in n if b=='spot_orb45')[:1])
