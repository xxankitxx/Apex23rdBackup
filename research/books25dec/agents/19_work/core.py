import sys,json,pickle,glob,collections,numpy as np; sys.path.insert(0,'D:/ApexOptions/research/books25dec')
H='D:/ApexOptions/research/books25dec/agents/19_work/'; LOT=65; FREEZE=(1800//65)*65; PB,PS=.0007,.0015
RULES={'today':(None,None,0),**{f'{a}/{f}':(a,f,0) for a in(8,10,12) for f in(1,3,5)},'late':(None,None,1),'10/3+late':(10,3,1)}
fees=lambda q,v,buy:1.18*(20*-(-q//FREEZE)+v*.0003563)+v*(.00003 if buy else .0015)
def first(c): return int(np.argmax(c)) if c.any() else None
def ladder(r,arm,fl,mode,bid=None):
    """mode: line (stop, lock, floor filled at the worse of line and next second), next, harsh, live (bid given: floor read on the bid, sold at the bid a second later).
    returns seconds after the fill, price, reason"""
    P=np.asarray(r['P'],float); S=r['S']; e=r['e']; d=r['d']; n=min(len(P),len(S))-1; P=P[:n+1];S=S[:n+1]; s0=S[0]; far=r['L'] if d>0 else r['H']; run=np.fmax.accumulate(np.r_[e,P[1:]]); ev=[]
    nx=lambda t:float((P if bid is None else bid)[min(t+1,n)])
    def add(c,w,line,k):
        c=c.copy(); c[0]=False; t=first(c)
        if t is None: return
        p=nx(t)
        if mode in('line','harsh') and line is not None: p=min(p,line(t))
        ev.append((t,k,p,w))
    add((S-far)*d<=0,'RANGE',None,0); g=(S-s0)*d; tg=next(((v-s0)*d for v in r['lv'] if (v-s0)*d>=15),None)
    if tg is not None: add(g>=tg,'BOOK',None,0)
    add(P<=e*.9,'STOP',lambda t:e*.9,2); add((run>=e*1.18)&(P<=run*.9),'LOCK',lambda t:run[t]*.9,3)
    if arm:
        ln=e*(1+fl/100); add((run>=e*(1+arm/100))&((P if bid is None else bid)<=ln),'FLOOR',lambda t:ln,4)
        if mode=='harsh':
            m0=r['i']//60; armed=False
            for m in range(m0+1,(r['i']+n)//60):
                armed=armed or r['hi'][m]>=e*(1+arm/100) or run[min(n,m*60-r['i'])]>=e*(1+arm/100)
                if armed and r['lo'][m]<=ln: ev.append((m*60+59-r['i'],4,ln,'FLOOR')); break
    if not ev: return n,float((P if bid is None else bid)[n]),'TIME'
    t,_,p,w=min(ev); return t,p,w
def acct(trs,slip=True):
    """trs: signals of one day in order; each dict trig,out,buy,sell. returns day rupees and the trades taken"""
    cap=1e5; free=-1; T=[]
    for t in sorted(trs,key=lambda t:(t['trig'],t['book']!='P')):
        if t['trig']<free: continue
        b,s=(t['buy']*(1+PB),t['sell']*(1-PS)) if slip else (t['buy'],t['sell']); lots=int(cap//(b*LOT))
        while lots and lots*LOT*b+fees(lots*LOT,lots*LOT*b,True)>cap: lots-=1
        free=t['out']
        if not lots: continue
        q=lots*LOT; pnl=q*(s-b)-fees(q,q*b,True)-fees(q,q*s,False); cap+=pnl; T.append(dict(t,net=100*pnl/(q*b),rs=pnl))
    return cap-1e5,T
def two(src='hist',mode='line',cost=True):
    """{rule: {day: (rupees, trades)}}"""
    M='D:/ApexOptions/research/live23dec/M/'; f={'hist':M+'out2/hist.jsonl','deg':M+'out2/deg.jsonl','rec':M+'out/rec.jsonl'}[src]
    O=collections.defaultdict(list)
    for p in sorted(glob.glob(H+f'o_{src}*.pkl')):
        for r in pickle.load(open(p,'rb')): O[r['day']].append(r)
    R=[json.loads(l) for l in open(f)]; R=sorted([r for r in R if 'skip' not in r and not(src=='hist' and r['day']>'2026-10-18')],key=lambda r:r['day']); out={k:{} for k in RULES}
    for r in R:
        day=r['day']; pb=[dict(book='P',trig=x['i'],out=x['o'],buy=x['e'],sell=x['x'],id=('P',x['i']),why=x['why']) for x in r['apex_edge:path']]
        assert len(O[day])==len(r['spot_orb45:path']),day
        memo={}
        for k,(a,fl,late) in RULES.items():
            ob=[]
            for o in O[day]:
                if late and round(o['g'],3)>=.5: continue
                q=(o['i'],a,fl)
                if q not in memo: memo[q]=ladder(o,a,fl,mode)
                t,p,w=memo[q]; ob.append(dict(book='O',trig=o['i']-1,out=o['i']+t,buy=o['e'],sell=p,id=('O',o['i']-1),why=w,g=o['g'],day=day))
            out[k][day]=acct(pb+ob)
    return out
def live(lag=1,frm='2026-10-28'):
    import bench as B
    L=collections.defaultdict(list); same=pickle.load(open(H+'o_same.pkl','rb'))
    for r,s in zip(pickle.load(open(H+'../09_work/live.pkl','rb')),same): L[r['day']].append((r,s[0]['g'] if s[0] else None))
    out={k:{} for k in RULES}
    for day in B.days():
        if day<frm: continue
        J=json.load(open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf-8')); D=B.day(day); pb=[]
        for t in J['apex_edge']['trades']:
            k=D.ix[t['key']]; i,j=D.sec(t['t_in']),D.sec(t['t_out']); pb.append(dict(book='P',trig=t['trigger_t']-D.base,out=t['t_out']-D.base,buy=float(D.ask[k,i+lag]),sell=float(D.bid[k,j]),id=('P',t['time_in']),why=t['reason'][:5],c=f"{int(t['strike'])} {t['rr']}",rec=t['ret_pct']))
        Jo={t['time_in']:t for t in J['spot_orb45']['trades']}
        for k,(a,fl,late) in RULES.items():
            ob=[]
            for r,g in L[day]:
                if late and g is not None and round(g,3)>=.5: continue
                t0=Jo[r['tm']]; q=dict(P=np.where(r['ltp']>0,r['ltp'],np.nan),S=r['sp'],e=r['e'],d=r['d'],H=r['H'],L=r['L'],lv=r['lv'],i=r['i'])
                t,p,w=ladder(q,a,fl,'live',bid=np.asarray(r['bid'],float)); ob.append(dict(book='O',trig=t0['trigger_t']-D.base,out=t0['t_in']-D.base+t+1,buy=float(r['askp'][lag]),sell=p,id=('O',r['tm']),why=w,g=g,day=day,c=f"{int(r['K'])} {r['rr']}",rec=r['ret']))
            out[k][day]=acct(pb+ob,slip=False)
    return out
