"""Recorded days, second by second, real bid and ask, today's exits."""
import sys; sys.path[:0]=['D:/ApexOptions/research/books25dec','D:/ApexOptions/research/books25dec/agents/02_work']
import bench as B, json, numpy as np, rules as Q
lv=json.load(open('D:/ApexOptions/data/learning/day_levels.json',encoding='utf-8')); out=[]
END=21600 # 15:00
def levels(day,D,j,H,Lw,x,d):
    pr=[k for k in sorted(lv) if k<day]; p=lv[pr[-1]] if pr else {}
    sp=D.spot[900:j+1]; c=round(x/100)*100; z=[p.get('hi'),p.get('lo'),p.get('close'),np.nanmax(sp),np.nanmin(sp),H,Lw]+[c+100*n for n in(-2,-1,0,1,2)]
    z=sorted([float(q) for q in z if q and (q-x)*d>=15],key=lambda q:(q-x)*d); return z[0] if z else None
def leave(D,k,j,e,d,stop,tgt):
    L,b,sp=D.ltp[k],D.bid[k],D.spot; a=j+1; seg=L[a:END+1]; ss=sp[a:END+1]; run=np.fmax.accumulate(np.r_[e,seg])[1:]
    c=[(ss-stop)*d<=0,((ss-tgt)*d>=0) if tgt is not None else np.zeros(len(ss),bool),seg<=e*.9,(run>=e*1.18)&(seg<=run*.9)]
    ev=[(a+int(np.argmax(x)),n) for x,n in zip(c,('RANGE','BOOK','STOP','LOCK')) if x.any()]; t,w=min(ev) if ev else (END,'TIME')
    pk=np.nanmax(b[a:t+1])
    return [round(float((b[t+1]/e-1)*100-B.FEES),2),int(t),w,round(float(e),2),int(j),round(float((pk/e-1)*100),2)]
for day in B.days():
    D=B.day(day); j=json.load(open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf-8')); sp=D.spot
    for t in (j.get('spot_orb45') or {}).get('trades',[]):
        s=t['dir']; H,Lw=t['orb']['or_hi'],t['orb']['or_lo']; edge,stop=(H,Lw) if s>0 else (Lw,H); f=int(t['t_in']-D.base); tr=int(t['trigger_t']-D.base)
        tgt=next((q for q,_ in (t.get('lv_ahead') or []) if (q-t['spot_in'])*s>=15),None); key=t['key'].split('|')
        def rules(k,tr,f):
            P,A=D.ltp[k],D.ask[k]; o={}; o['base']=leave(D,k,f+1,A[f+1],s,stop,tgt)
            for x in(0,1,2,4):
                L=A[tr]*(1-x/100); n=Q.limit(A,sp,tr,L,1,s,stop,tgt,END); o[f'R1_{x}']=leave(D,k,n,min(L,A[n]),s,stop,tgt) if n else None
            for x in(5,10,15):
                n=Q.retest(sp,tr,edge,x,s,stop,tgt,END); o[f'R2_{x}']=leave(D,k,n+1,A[n+1],s,stop,tgt) if n else None
            for x in(5,7.5,10):
                n=Q.cool(P,tr,x,END); o[f'R3_{x}']=o['base'] if n is None else leave(D,k,n+1,A[n+1],s,stop,tgt)
            for nm,off in(('itm',-50*s),('otm',50*s)):
                q='|'.join(key[:3]+[str(int(key[3])+off),key[4]]); k2=D.ix.get(q); o['R4_'+nm]=leave(D,k2,f+1,D.ask[k2][f+1],s,stop,tgt) if k2 is not None and D.ask[k2][f+1]>0 else 'nostrike'
            return o
        out.append(dict(day=day,tm=t['time_in'],kind='book',d=s,exp=t['dte_in']==0,rec=t['ret_pct'],why=t['reason'][:30],o=rules(D.ix[t['key']],tr,f),K=int(t['strike']),rr=t['rr']))
        if t is j['spot_orb45']['trades'][0]:
            exp=t['expiry']; dte=t['dte_in']
            for g in(3,5,10,0):
                i=int(3600+0)+1; done=set(); T=[]
                while i<20700 and len(done)<2:
                    x=sp[i:20700]; c=np.zeros(len(x),bool); ED={1:H,-1:Lw}
                    for d in(1,-1):
                        if d not in done: c|=((x-ED[d])*d>(-g if g else 0))
                    if not c.any(): break
                    i+=int(np.argmax(c)); d=next(q for q in(1,-1) if q not in done and (sp[i]-ED[q])*q>(-g if g else 0)); done.add(d); rr='CE' if d>0 else 'PE'
                    # strike: the book's own offset that day (points in the money at its first entry), nearest strike held in the data
                    off=(t['spot_in']-t['strike'])*t['dir']; K=round((sp[i]-d*off)/50)*50; k=None
                    for K2 in(K,K-50*d,K+50*d):
                        k=D.ix.get(f'NIFTY|OPT|{exp}|{K2}|{rr}')
                        if k is not None and D.ask[k][i+2]>0: break
                        k=None
                    if k is None: T.append(['nostrike',i,d]); i+=1; continue
                    v=leave(D,k,i+2,D.ask[k][i+2],d,ED[-d],levels(day,D,i,H,Lw,float(sp[i]),d)); b=np.flatnonzero((sp[i:]-ED[d])*d>0); T.append(v+[d,bool(len(b) and i+b[0]<=v[1])]); i=v[1]+1
                out.append(dict(day=day,kind=f'R5_{g}',tr=T))
json.dump(out,open('live.json','w'),default=float); 
b=[r for r in out if r['kind']=='book']
print('recorded',np.mean([r['rec'] for r in b]),'mine',np.mean([r['o']['base'][0] for r in b]),'after 2 Dec: rec',np.mean([r['rec'] for r in b if r['day']>='2026-12-02']),np.mean([r['o']['base'][0] for r in b if r['day']>='2026-12-02']))
for r in b: print(r['day'],r['tm'],r['rr'],r['K'],r['rec'],r['why'],'|',r['o']['base'],'|',' '.join(f"{k}:{(v[0] if isinstance(v,list) else '-')}" for k,v in r['o'].items() if k!='base'))
