# Q1: rebuild every premium line of the council books from tape bids; compare with the record
import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np, pandas as pd
x=pd.read_pickle('raw.pkl') if 0 else pd.read_pickle(B.H+'agents/11_work/raw.pkl')
x=x[x.peak_bid.notna()&x.t_out.notna()&x.day.isin(B.days())&~x.book.str.startswith(('conductor','trial_'))].copy()
C20=[b for b in x.book.unique() if b.startswith(('c20_','ch_break','fade20','fade3x','fade60','fr_','fx_','lw_','noise','ec_','orbfade','pgb','pm_','rx_','st15','thr_','tp_','ts_','itm_vw'))]
def lines(book,dte0,e,b,t0,day):
    """first (second, kind, line) a premium rule fires; b = bids from the fill second"""
    pk=max(b[0],0) if b[0]>0 else e; pi=0; ef=-1e9; ek=None; sb=spk=None
    gsb=gspk=None; new=day>='2026-11-23'
    for s in range(len(b)):
        v=b[s]
        if v!=v: continue
        if v>pk: pk=v; pi=s
        g=pk/e-1
        if v<=e*.85: return s,'SL',e*.85
        if book in('tp_c20_9y','ts_c20_9y') and dte0 and v>=1.6*e: return s,'TP',1.6*e
        fl=None
        if not dte0:
            if g>=(.08 if new else .15):
                if new and s-pi>=120: fl,k=e*(1+max(.02,.55*g)),'STALL_LOCK'
                elif g<.25: fl,k=e*(1+(.02 if new else 0)),'BE_LOCK'
                elif g<.5: fl,k=e*(1+g*(.45+.25*(g-.25)/.25)),'RAMP_LOCK'
                else: fl,k=e*(1+.7*g),'GIVEBACK'
        else:
            if g>=.6: fl,k=e*(1+.7*g),'GIVEBACK'
            elif g>=.15: fl,k=e*(1+(max(.02,.2*g) if new else 0)),'BE_LOCK'
            if book=='c20_9e' and pk-e>=5 and (fl is None or pk-6>fl): fl,k=pk-6,'EXP_TRAIL'
            if book=='c20_9h' and g>=.15 and (fl is None or e*(1+.5*g)>fl): fl,k=e*(1+.5*g),'HALF_LOCK'
        if fl is not None and fl>ef: ef,ek=fl,k
        if ef>0 and v<=ef: return s,ek,ef
        if dte0:
            sb=v; spk=v if spk is None else max(spk,v)
            if spk>=1.7*e and sb<=spk*.92: return s,'PREM_TRAIL',spk*.92
        if book in('pgb_c20_9y','c20_9v') and not dte0:
            gsb=v if gsb is None else gsb+(v-gsb)/20; gspk=gsb if gspk is None else max(gspk,gsb)
            if gspk/e-1>=.15 and gsb<=e*(1+.6*(gspk/e-1)): return s,'PGB',e*(1+.6*(gspk/e-1))
        if book in('st15_c20_9y','ts_c20_9y') and not dte0 and s>=900 and g<.08 and abs(v/e-1)<.04: return s,'STALL',0
        if book=='ec_noise_brk' and s<=180 and v/e-1<=-.07: return s,'EARLY_CUT',.93*e
    return None,None,None
out=[]
for day,g in x[x.book.isin(C20)].groupby('day'):
    D=B.day(day)
    for r in g.itertuples():
        k=D.ix.get(r.key)
        if k is None: continue
        i=D.sec(r.t_in); req=r.t_out-(r.exit_fill_delay_s or 0) if r.exit_fill_delay_s==r.exit_fill_delay_s else r.t_out
        j=D.sec(req); bid=D.bid[k,i:j+31]; age=D.age[k]
        s,kind,ln=lines(r.book,r.expiry==day,r.entry,bid,i,day)
        rk=r.reason.replace('COUNCIL ','').split(' ')[0]
        jo=D.sec(r.t_out)
        out.append(dict(day=day,book=r.book,key=r.key[-8:],expiry=r.expiry==day,tin=r.t_in,time=pd.Timestamp(r.t_in+19800,unit='s').strftime('%H:%M:%S'),entry=r.entry,out=r.exit,reason=rk,held=j-i,peak_rec=r.peak_bid,peak_tape=np.nanmax(D.bid[k,i:j+1]),
          s=s,kind=kind,line=ln,bid_req=D.bid[k,min(j,B.N-1)],bid_at_s=(bid[s] if s is not None else np.nan),bid_out=r.exit_bid,ltp_req=D.ltp[k,j],trig=r.exit_trigger_px,delay=r.exit_fill_delay_s,ret=r.ret_pct,age=age[j],maxage=np.nanmax(age[i:j+1]),i=i,j=j))
o=pd.DataFrame(out); o.to_pickle(B.H+'agents/11_work/council.pkl')
FL={'SL','TP','STALL_LOCK','BE_LOCK','RAMP_LOCK','GIVEBACK','EXP_TRAIL','HALF_LOCK','PREM_TRAIL','PGB','STALL','EARLY_CUT'}
o['pk_diff']=(o.peak_rec/o.peak_tape-1)*100
print(len(o),'trades',o.drop_duplicates(['day','key','tin']).shape[0],'distinct; peak diff',o.pk_diff.describe(percentiles=[.01,.05,.5,.95,.99]).round(2).to_dict())
n=o[o.s.notna()]; o['late']=o.held-o.s
def cl(r):
    a=r.reason in FL
    if r.s!=r.s or r.s>r.held+3: return 'recorded line not touched on tape' if a else 'agree: other exit'
    if a and r.late<=3: return 'agree: line exit on time' if r.kind==r.reason else 'on time, other name'
    return 'LATE line' if a else ('line same time as other exit' if r.late<=3 else 'MISSED line, other exit')
o['cls']=o.apply(cl,axis=1); o.to_pickle(B.H+'agents/11_work/council.pkl')
new=o[o.day>='2026-11-23']; print('ALL\n',o.cls.value_counts().to_string()); print('from 23 Nov\n',new.cls.value_counts().to_string())
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200)
c='day time book key entry out reason held s kind line bid_at_s bid_req peak_rec peak_tape maxage late ret'.split()
for z in('MISSED line, other exit','LATE line','recorded line not touched on tape'):
    q=new[new.cls==z].drop_duplicates(['day','key','tin','reason']); print('\n',z,len(q)); print(q[c].round(2).head(60).to_string())
