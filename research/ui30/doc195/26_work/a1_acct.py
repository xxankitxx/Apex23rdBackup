"""Agent 26: which book the account copied each day, matched from the day exports to my own ledger."""
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,csv,os,collections,json,time,pickle,gzip
t0=time.time()
L=[]
for f in sorted(glob.glob('led_*.pkl.gz')): L+=pickle.load(gzip.open(f))
print(len(L),'rows',len({r['book'] for r in L}),'books',len({r['day'] for r in L}),'days',round(time.time()-t0,1))
by=collections.defaultdict(lambda:collections.defaultdict(list))
for r in L: by[r['day']][r['book']].append(r)
tot=0; acct={}
hdr=None
for p in sorted(glob.glob('D:/ApexOptions/data/paper/trades_20*.csv')):
    d=os.path.basename(p)[7:17]; ex=list(csv.DictReader(open(p,encoding='utf-8-sig')))
    if hdr is None and ex: hdr=list(ex[0]); print(hdr)
    tot+=len(ex)
    if not ex: continue
    want=[(x['time_in'],x['time_out'],x['rr'],float(x['strike']),int(float(x['qty'])),round(float(x['entry']),2),round(float(x['exit']),2)) for x in ex]
    ok=[]
    for b,rows in by[d].items():
        have=[(r['time_in'],r.get('time_out'),r['rr'],float(r['strike']),int(r['qty']),round(r['entry'],2),round(r['exit'],2)) for r in rows if r.get('exit') is not None]
        if have==want: ok.append(b)
    acct[d]=ok
print('exported',tot,'days',len(acct)); 
for d,b in acct.items(): print(d,len(b),b[:9])
json.dump(acct,open('acct_match.json','w'))
