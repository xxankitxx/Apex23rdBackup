# real money: the pair and the hindsight four, whole lots, code charges, five visible levels
import sys,pickle,numpy as np,pandas as pd
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
W='D:/ApexOptions/research/loss30/agents/30_work/'; LOT=65; FZ=1755
def fees(q,v,buy): s=20*int(np.ceil(q/FZ))+v*.0003563; return 1.18*s+v*(.00003 if buy else .0015)
BK={}
def book(d,key,w,side):
    """last depth packet at or before the end of second w: [(price,qty)x5] for side a(sk)/b(id)"""
    if d not in BK: BK[d]=pickle.load(open(W+f'dep/{d}.pkl','rb'))['out']
    r=[x for x in BK[d].get((key,w),[]) if x[0]<1.0]
    if not r: return None,None
    s,x=max(r,key=lambda z:z[0]); c=(4,5) if side=='a' else (0,1)
    return [(float(l[c[0]]),float(l[c[1]])) for l in x[2][:5] if len(l)>=8 and l[c[0]] and float(l[c[0]])>0 and float(l[c[1]])>0],-s
def px(lv,q,touch,buy):
    """average price for q units: walk the five levels; beyond them the price goes on worsening at the slope seen on screen (my assumption). returns price, share filled beyond screen"""
    if not lv: return touch,0.
    c=np.cumsum([n for _,n in lv]); p=np.array([x for x,_ in lv]); left=q; tot=0
    for x,n in lv:
        t=min(left,n); tot+=t*x; left-=t
        if left<=0: return tot/q,0.
    sl=abs(p[-1]-p[0])/max(c[-1]-lv[-1][1],1) if len(lv)>1 else 0; e=p[-1]+(1 if buy else -1)*sl*left/2; e=max(e,.05); return (tot+left*e)/q,left/q
def trades(P,days):
    R=L.acct(P,days); O=[]; ex={}
    for t in R['trades']:
        d=t['day']; D=L.B.day(d); e=t.get('expiry')
        if not e:
            if d not in ex: ex[d]={(r.rr,r.strike):r.expiry for r in L.facts()[L.facts().day==d][['rr','strike','expiry']].drop_duplicates().itertuples()}
            e=ex[d].get((t['rr'],t['strike']))
        k=f"NIFTY|OPT|{e}|{int(t['strike'])}|{t['rr']}"; i=D.ix[k]; a,z=int(t['a']),int(t['z']); A,ga=book(d,k,a,'a'); B,gb=book(d,k,z,'b')
        ask=float(D.ask[i,a]); O.append(dict(d=d,book=t['book'],a=a,ask=ask,bid=ask*(1+(t['cost']+.3)/100),cost=t['cost'],askq=float(D.askq[i,a]),bidq=float(D.bidq[i,z]),A=A,B=B,ga=ga,gb=gb))
    return pd.DataFrame(O)
def run(T,cap,mode,fresh=True,limit=None):
    """mode touch / depth ; fresh = same money each morning"""
    m=cap; day={}; n=dict(best=0,five=0,sbest=0,sfive=0,n=0,idle=0,lots=[],lost=0)
    for d,g in T.groupby('d',sort=True):
        if fresh: m=cap
        s=m
        for t in g.itertuples():
            q=int(m/(t.ask*LOT))*LOT
            if limit=='screen' and t.A: q=min(q,int(sum(x[1] for x in t.A)//LOT*LOT))
            def cst(q):
                p,b=(t.ask,0) if mode=='touch' else px([(x+t.ask-t.A[0][0],n) for x,n in t.A] if t.A else None,q,t.ask,True); return p,b,q*p+fees(q,q*p,True)
            while q>0 and cst(q)[2]>m: q-=LOT*max(1,int((cst(q)[2]-m)/(t.ask*LOT)))
            if q<=0: n['idle']+=1; continue
            p,b,c=cst(q); s_,sb=(t.bid,0) if mode=='touch' else px([(max(x+t.bid-t.B[0][0],.05),k) for x,k in t.B] if t.B else None,q,t.bid,False)
            v=q*s_; r=v-fees(q,v,False)-c; m+=r; n['n']+=1; n['lost']+=r<=0; n['best']+=q>t.askq; n['sbest']+=q>t.bidq; n['five']+=bool(t.A) and q>sum(x[1] for x in t.A); n['sfive']+=bool(t.B) and q>sum(x[1] for x in t.B); n['lots'].append(q//LOT)
        day[d]=(m/s-1)*100
    return pd.Series(day),m,n
if __name__=='__main__':
    for P in (['apex_edge','orb_right'],['apex_edge','orb_right','sq_expand','rev_fbreak']):
        T=trades(P,L.L30); print('\n#####','>'.join(P),len(T),'book on file buy',T.A.notna().sum(),'sale',T.B.notna().sum(),'age',T.ga.median(),T.gb.median(),'top ask in book = tape ask',np.mean([bool(a) and abs(a[0][0]-k)<.011 for a,k in zip(T.A,T.ask)]).round(2),'tape bid implied',np.mean([bool(a) and abs(a[0][0]-k)<.011 for a,k in zip(T.B,T.bid)]).round(2))
        A5=np.array([sum(p*q for p,q in a) if a else np.nan for a in T.A]); print('Rs lakh shown: best ask',np.nanpercentile(T.ask*T.askq/1e5,[10,25,50,75,90]).round(2),'five asks',np.nanpercentile(A5/1e5,[10,25,50,75,90]).round(2),'units at best',T.askq.median(),T.bidq.median(),'whole lots?',(T.askq%65==0).mean().round(2))
        B5=np.array([sum(q for p,q in a)*k if a else np.nan for a,k in zip(T.B,T.ask)]); print('  five bids, valued at buy price',np.nanpercentile(B5/1e5,[10,25,50,75,90]).round(2))
        for c in (1,2,5,10,20,30,50,100):
            s0,_,_=run(T,c*1e5,'touch'); s,m,n=run(T,c*1e5,'depth'); k=n['n']; al=s.reindex(L.L30).fillna(0)
            print(f"{c:4d} lakh fresh each day: at best price {s0.sum()/30:+.2f} % a day, real depth {s.sum()/30:+.2f} | Rs {s.sum()*c*1000:,.0f} | losing days {(s<=0).sum()} lost {n['lost']}/{k} | lots med {np.median(n['lots']):.0f} | order > best ask {100*n['best']/k:.0f} %, > five asks {100*n['five']/k:.0f} %, sale > best bid {100*n['sbest']/k:.0f} %, > five bids {100*n['sfive']/k:.0f} % | idle {n['idle']}")
        for mode,lim in (('touch',None),('depth',None),('depth','screen')):
            s,m,n=run(T,1e5,mode,False,lim); g=(1+s/100).cumprod(); print('growing 1 lakh',mode,lim,'ends',round(m/1e5,2),'lakh; lost',n['lost'],'of',n['n'],'biggest lots',max(n['lots']),'five asks passed',n['five'],'five bids',n['sfive'],'first day over 3,5,10,20,30 lakh',[g.index[g>x][0][5:] if (g>x).any() else '-' for x in (3,5,10,20,30)])
        g=T.groupby('book').cost.agg(['size','mean']); print(g.round(2).to_string())
        s,m,n=run(T,1e5,'depth'); print('fresh lakh by day',s.round(1).to_dict(),'without best 3',round(np.sort(s.reindex(L.L30).fillna(0))[:-3].sum()*1000))
