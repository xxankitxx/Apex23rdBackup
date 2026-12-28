"""Agent 25: small checks on the sentences agents 01 and 02 want printed. My own route: event-log rows, my account table, the ledger columns."""
import hdr, json, sys, csv, glob, math, collections, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); W="D:/ApexOptions/research/ui30/doc195/"
E=json.load(open('events_rows.json')); T=json.load(open('acct_trades.json'))
# 1 the two rebuilt day files against the event log
for d in ("2026-11-02","2026-11-09"):
    r=list(csv.DictReader(open(f"{W}01_work/missing_exports/trades_{d}.csv",encoding='utf-8-sig'))); e=[x for x in E if x['d']==d]
    k=[c for c in r[0] if c in('pnl_rs','capital_after','exit','entry','qty','lots')]
    print(d,'rows',len(r),'log',len(e),'| rupees file',round(sum(float(x['pnl_rs']) for x in r),2),'log',round(sum(x['gross'] for x in e),2),'| last capital',r[-1].get('capital_after'),'| prices equal',sum(abs(float(a['entry'])-b['a'])<.006 and abs(float(a['exit'])-b['b'])<.006 for a,b in zip(r,e)))
# 2 the ten near matches on 9 November
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str); N=C[C.session=='2026-11-09']
me=set(zip(N[N.book=='conductor'].key,N[N.book=='conductor'].t_in)); L=[]
for b,x in N.groupby('book'):
    n=len(me&set(zip(x.key,x.t_in)))
    if b!='conductor' and n>=8: L.append((n,len(x),b,round(((x.exit-x.entry)*x.qty).sum(),2)))
print('9 Nov: account purchases',len(me),'| books sharing 8 or more:',sorted(L,reverse=True))
# 3 one lakh carried forward on the document's own basis, and at the recorded quotes
D=collections.OrderedDict(); [D.setdefault(r['d'],[]).append(r['net']) for r in E]; day={d:sum(v) for d,v in D.items()}
def chain(v): return 1e5*np.prod([1+x/1e5 for x in v])
fee=lambda q,v,buy,d: 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
Q=collections.OrderedDict()
for t in T:
    a=float(t["fe"]) if t["fe"] else t["ask"]; b=float(t["fx"]) if t["fx"] else t["bid"]; q=t["q"]; d=t["d"]; Q[d]=Q.get(d,0)+(b-a)*q-fee(q,a*q,1,d)-fee(q,b*q,0,d)
print('carried forward: document basis',round(chain(day.values())),'| recorded ask and bid',round(chain(Q.values())),'| days',len(day),len(Q))
# 4 was the account ever one of the pair's books itself
import re; ch={}
for p in sorted(glob.glob("D:/ApexOptions/data/paper/events_20??-??-??.jsonl")):
    for l in open(p,encoding="utf-8"):
        if '"SYSTEM"' in l or 'champion' in l:
            m=re.search(r'champion (\S+)',l)
            if m: ch.setdefault(p[-16:-6],[]).append(m.group(1).strip('",·'))
print('days whose account was itself apex_edge or spot_orb45:',[d for d,v in ch.items() if set(v)&{'apex_edge','spot_orb45'}])
# 5 the eight purchases booked from the order book, against the offer 1, 2 and 3 seconds on (archive, last value of each second)
z={}; out=[]
for t in T:
    if not t["fe"]: continue
    d=t["d"]
    if d not in z: f=np.load(f"D:/ApexOptions/research/books25dec/px/{d}.npz",allow_pickle=False); K={k:i for i,k in enumerate(map(str,f["keys"]))}; z[d]=(K,f["a"],int(f["base"]))
    K,A,b0=z[d]; i=int(math.floor(t["ti"]-b0)); a=A[K[t["key"]],i-1:i+5,3].astype(float); q=t["q"]; fe=float(t["fe"]); out.append([q*(x-fe) for x in a])
    print(d,t["key"][-8:],'units',q,'paid',round(fe,2),'offer at -1..+4 s',np.round(a,2).tolist())
out=np.array(out); print('rupees too cheap against the offer at -1..+4 s:',np.round(out.sum(0)).tolist(),'| purchases below that offer',(out>0.5).sum(0).tolist(),'of',len(out))
# 6 the document's 282: days ever above zero
S=json.load(open('acct_screen.json')) if True else None
print('screen file',type(S).__name__,(list(S[0].items())[:12] if isinstance(S,list) else list(S)[:6]))
