"""Exact test of the clock: the last packet received before each purchase instant (raw tape, one day, from the open up to a time cap)
against what the engine wrote down. args: day [part] [cap seconds]. Read only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,re,sys,time,bisect,numpy as np,pandas as pd
W='research/ui30/doc195/02_work/'; day=sys.argv[1]; part=sys.argv[2] if len(sys.argv)>2 else ''; cap=float(sys.argv[3]) if len(sys.argv)>3 else 50
t0=time.time()
L=pd.read_pickle(W+'all.pkl.gz'); L=L[L.day==day]; P=L.drop_duplicates(['key','t_in'])[['key','t_in','entry','entry_bid','entry_ask','book','trigger_t']].sort_values('t_in')
want=set(P.key); tok={}; rx=None; rec={k:([],[]) for k in want}; n=0; t=0; rt=re.compile(rb'"t":(\d+)')
def f(x):
    try: return float(x)
    except Exception: return float('nan')
with gzip.open(f'data/ticks/{day}{part}.jsonl.gz','rb') as fh:
    for line in fh:
        n+=1
        if n%20000==0 and time.time()-t0>cap: break
        if line.startswith(b'{"k":"reg"'):
            tok={it['token']:it['key'] for it in json.loads(line)['d'] if it.get('key') in want and it.get('token')}
            rx=re.compile(b'"d":\\["(?:'+b'|'.join(re.escape(x.encode()) for x in tok)+b')"') if tok else None; continue
        if rx is None or not rx.search(line): continue
        r=json.loads(line); v=r['d']
        if r.get('k')!='p' or len(v)!=23: continue
        t=r['t']/1e9; a,b=rec[tok[v[0]]]; a.append(t); b.append((f(v[2]),f(v[6]),f(v[8]),f(v[14]),f(v[7]),f(v[9]),f(v[21])))
print(day,'read to',time.strftime('%H:%M:%S',time.gmtime(t+19800)),'in',round(time.time()-t0,1),'s, lines',n)
R={k:(np.array(a),np.array(b)) for k,(a,b) in rec.items() if a}
P=P[P.t_in<t-5]; print('distinct purchases in that stretch',len(P))
D=(-3,-2,-1,-.5,-.2,-.1,-.05,0,.05,.1,.2,.5,1,2,3); same={d:[0,0,0,0] for d in D}; rows=[]
for p in P.itertuples():
    if p.key not in R: continue
    a,b=R[p.key]
    for d in D:
        i=bisect.bisect_right(a,p.t_in+d)-1
        if i<0: continue
        s=same[d]; s[3]+=1; s[0]+=abs(b[i,0]-p.entry)<.005; s[1]+=abs(b[i,1]-p.entry_bid)<.005; s[2]+=abs(b[i,2]-p.entry_ask)<.005
    i=bisect.bisect_right(a,p.t_in)-1
    if i<1: continue
    q=b[:,3]; j=i
    while j>0 and q[j]==q[j-1] and b[j,1]==b[j-1,1] and b[j,2]==b[j-1,2]: j-=1        # when this bid / ask first arrived
    m=i+1
    while m<len(a) and q[m]==q[i] and b[m,1]==b[i,1] and b[m,2]==b[i,2]: m+=1         # the next real quote
    rows.append((p.book,p.key,p.t_in,p.entry,p.entry_bid,p.entry_ask,p.t_in-a[i],p.t_in-a[j],(a[m]-p.t_in) if m<len(a) else np.nan,b[m,2] if m<len(a) else np.nan,b[m,1] if m<len(a) else np.nan,b[i,0]))
print('shift s   same last  same bid  same ask   n'); 
for d in D: s=same[d]; print(f'{d:+6.2f}   {100*s[0]/max(1,s[3]):6.1f} %  {100*s[1]/max(1,s[3]):6.1f} %  {100*s[2]/max(1,s[3]):6.1f} %   {s[3]}')
X=pd.DataFrame(rows,columns='book key t_in entry bid ask age_packet age_quote next_quote_s next_ask next_bid last_exact'.split()); X['day']=day
print('age of the packet at the purchase, median',round(X.age_packet.median(),2),'s; age of its bid/ask, median',round(X.age_quote.median(),2),'90th',round(X.age_quote.quantile(.9),2),'s; next real quote after',round(X.next_quote_s.median(),2),'s')
X['ask_move']=100*(X.next_ask/X.ask-1); print('next ask against the written ask: mean',round(X.ask_move.mean(),3),'% median',round(X.ask_move.median(),3),'% share higher',round(100*(X.ask_move>0).mean(),1),'%')
# all packets: what share only repeats the old bid / ask?
rep=tot=0
for a,b in R.values():
    d=np.diff(b[:,1:4],axis=0); s=np.diff(b[:,4:6],axis=0); same_=(d==0).all(1)&(s==0).all(1); rep+=same_.sum(); tot+=len(same_)
print('packets of these contracts',tot,'that repeat bid, ask, both sizes and day quantity:',round(100*rep/tot,1),'%')
X.to_csv(W+f'exact_{day}.csv',index=False)
