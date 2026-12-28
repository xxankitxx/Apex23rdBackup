import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); sys.path.insert(0,'D:/ApexOptions'); import os; os.environ['APEX_PORT']='9810'
import bench as B, numpy as np, pandas as pd
from apex import config
from collections import deque
V=config.VARIANTS
x=pd.read_pickle('raw.pkl'); x=x[x.t_out.notna()&x.day.isin(B.days())&(x.day>='2026-10-30')]
bk=[b for b in x.book.unique() if b in V and V[b].get('spot_trail') and not V[b].get('council') and not V[b].get('conductor')]
x=x[x.book.isin(bk)]; print(len(bk),'books',len(x),'trades')
out=[]
for day,g in x.groupby('day'):
    D=B.day(day); sp=D.spot
    for r in g.itertuples():
        k=D.ix.get(r.key)
        if k is None: continue
        p=V[r.book]; e=r.entry; i=D.sec(r.t_in); dl=r.exit_fill_delay_s if r.exit_fill_delay_s==r.exit_fill_delay_s else 0; j=D.sec(r.t_out-dl); L=D.ltp[k]; age=D.age[k]; d=r.dir
        dte0=r.expiry==day; fill=bool(r.fill==True); fwd=p.get('spot_src')=='fwd'; pre=bool(p.get('prem_tgt')) and not fill
        lock=(p.get('lock_pct') or 0); arm=p.get('gt_arm_pct') or 0; hs=p.get('prem_hard_stop') or 0
        if r.book.startswith('spot_orb45'): hs=10 if day>='2026-12-01' else 20 if day>='2026-11-27' else 0
        be=p.get('be_arm_pct') or 0; ee=p.get('be_early_arm_pct') or 0; stl=p.get('stall_time_s') or 0
        if day<'2026-11-23': ee=0; stl=0; be=be if r.book.endswith('_be') else 0
        best=e; armed=False; buf=deque(); tot=0; gp=0; gt=0; ef=None; ek=None; bs=r.spot_in; tsb=-1e9; hit=None; ln=None
        pb=r.pb if isinstance(r.pb,dict) else None; orb=r.orb if isinstance(r.orb,dict) else None; lv=r.lv_ahead if isinstance(r.lv_ahead,list) else []
        mh=p.get('max_hold_s') or 0; mh0=p.get('dte0_max_hold_s') or 0
        for s in range(0,j-i+31):
            if i+s>=B.N: break
            v=float(L[i+s]); q=sp[i+s]; ok=v==v and age[i+s]<=5; why=None; m=100*(v/e-1) if v==v else 0
            if q==q and not fill and not fwd and not pre:
                bs=max(bs,q) if d>0 else min(bs,q)
                if orb:
                    if (q-orb['stop'])*d<=0: why='STOP'
                    else:
                        t=next((a for a,b in lv if (a-r.spot_in)*d>=15),None)
                        if t is not None and (q-t)*d>=0: why='BOOK'
                elif pb:
                    tg=pb['ext_px']+d*pb['rng']
                    if (q-pb['origin'])*d<=0: why='STOP'
                    elif (q-tg)*d>=0: why='TARGET'
                elif (bs-q)*d>=p['spot_trail']: why='TRAIL' if (bs-r.spot_in)*d>0 else 'STOP'
                if why is None and p.get('lvl_book'):
                    for a,b in lv:
                        z=(bs-a)*d
                        if -5<=z<=5:
                            if (bs-q)*d>=10: why='BOOK'
                            break
                        if z<-5: break
            if ok and pre: why='TARGET' if m>=p['prem_tgt'] else 'STOP' if m<=-p['prem_stop'] else None
            if ok and fill: why='TARGET' if m>=10 else 'STOP' if m<=-7 else None
            if ok and (hs or arm):
                w=None
                if hs and m<=-hs: w='STOP'
                else:
                    ts=p.get('ts_min_s') or 0
                    if ts:
                        tsb=max(tsb,m)
                        if s>=ts and tsb<p['ts_prog_pct']: w='TIME'
                    if w is None and arm:
                        buf.append((s,v)); tot+=v
                        while buf[0][0]<s-30: tot-=buf.popleft()[1]
                        a=100*(tot/len(buf)/e-1)
                        if a>gp+1e-4: gp=a; gt=s
                        c=None
                        if ee and gp>=ee: c=(.5,'EARLY_CUSHION')
                        if be and gp>=be and (c is None or 2>c[0]): c=(2.,'BREAKEVEN')
                        if stl and gp>=(be or 8) and s-gt>=stl and (c is None or gp*.55>c[0]): c=(gp*.55,'STALL_LOCK')
                        if gp>=arm and (c is None or gp*p['gt_keep']>c[0]): c=(gp*p['gt_keep'],'TRAIL')
                        if c and (ef is None or c[0]>ef): ef,ek=c
                        if ef is not None and a<=ef: w=ek
                if why is None and w: why=w
            if ok and lock:
                best=max(best,v); armed=armed or m>=lock
                if why is None and armed and v<=round(best*.9,2): why='LOCK'
            if why is None and mh0 and dte0 and s>=mh0: why='TIME'
            if why is None and mh and s>=mh: why='TIME'
            if why: hit=(s,why); break
        rk=r.reason.split(' ')[0]; jj=min(j,B.N-1)
        out.append(dict(day=day,time=pd.Timestamp(r.t_in+19800,unit='s').strftime('%H:%M:%S'),book=r.book,key=r.key[-8:],tin=r.t_in,k=r.key,i=i,j=j,entry=e,out=r.exit,reason=rk,full=r.reason,held=j-i,s=hit[0] if hit else None,kind=hit[1] if hit else None,ltp_req=float(L[jj]),trig=r.exit_trigger_px,delay=dl,ret=r.ret_pct,bestrec=r.best_prem,besttape=float(np.nanmax(L[i:jj+1])),typ='fill' if fill else 'orb' if orb else 'pb' if pb else 'retest',exit_bid=r.exit_bid,maxage=float(np.nanmax(age[i:jj+1]))))
o=pd.DataFrame(out); o['late']=o.held-o.s
def cl(r):
    if r.s==r.s and r.late>3: return 'LATE/MISSED'
    if r.s==r.s and r.late>=-3: return 'agree' if r.kind==r.reason else 'time ok, other name'
    return 'time exit' if r.reason=='TIME' else 'sold with no rule on tape'
o['cls']=o.apply(cl,axis=1); o.to_pickle('spot.pkl'); print(o.cls.value_counts().to_string())
print(pd.crosstab(o.book,o.cls).to_string())
