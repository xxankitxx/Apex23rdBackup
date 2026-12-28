"""Agent 17: the pair's own live entry code (apex.engine.paper) asked every second of 24 Dec.
QUESTION FIXED BEFORE THE RUN: (A) with the prices the engine had, which reason blocked each book in 12:16-15:30, and does the
rebuild give the four live entries? (B) with the recovered prices and no blackout, would either book have fired?"""
import os,sys,json,datetime as dt,collections
_s=r'C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/a17'; os.makedirs(_s,exist_ok=True); os.environ['APEX_DATA']=_s; os.environ['APEX_PORT']='9670'; sys.stdout.reconfigure(encoding='utf8')
R=r'D:/ApexOptions'; W=R+'/research/live24dec/agents/17_work/'; sys.path.insert(0,R)
import numpy as np, pandas as pd
from apex import config
from apex.engine import paper
from apex.engine.impulse import ImpulseWindow
from apex.engine.daystate import DayState
T0=1798083900; IST=config.IST; Z=np.load(W+'sec.npz'); raw=Z['NIFTY_SPOT']; END=22500
hms=lambda i: (dt.datetime(2026,12,24,9,15)+dt.timedelta(seconds=int(i))).strftime('%H:%M:%S')
sec=lambda h,m,s=0:(h*3600+m*60+s)-33300
G0,G1=sec(12,33,28),sec(12,50,33); BO=[(G0,sec(12,50,54)),(sec(14,48,9),sec(14,50,52))]
def held(x):                                   # last print, at most 5 s old (SPOT_STALE_S)
    o=np.full(END,np.nan); age=np.full(END,9e9); l=np.nan; t=-9e9
    for i in range(END):
        if x[i]==x[i]: l,t=x[i],i
        if i-t<=5: o[i]=l
        age[i]=i-t
    return o,age
lv=json.load(open(R+'/data/learning/day_levels.json',encoding='utf8')); pd_=[k for k in sorted(lv) if k<'2026-12-24']; prior=dict(lv[pd_[-1]],day=pd_[-1])
def run(x,black,down,tag,edge_exits,orb_exits):
    sp,age=held(x); iw=ImpulseWindow(config.PB_WINDOW_S); ds=DayState('2026-12-24',prior); out=[]; fires=[]
    B={n:paper.Book(n,config.VARIANTS[n],'2026-12-24') for n in config.PAIR_BOOKS}; busy={'apex_edge':-1,'spot_orb45':-1}; ex={'apex_edge':edge_exits,'spot_orb45':orb_exits}
    for i in range(END):
        if any(a<=i<b for a,b in down): continue
        if sp[i]==sp[i]: iw.add(T0+i,sp[i]); ds.add(T0+i,sp[i],555+i//60)
        if i<120: continue
        v=iw.view(T0+i); day=dict(ds.view(),or_done=ds.or_done(T0+i),t0=ds.t0)
        ctx=dict(spot=None if sp[i]!=sp[i] else float(sp[i]),spot_age=float(age[i]),now_s=float(T0+i),now_dt=dt.datetime.fromtimestamp(T0+i,IST),w0='2026-12-29',day=day,pb=v,spot_hi=None,spot_lo=None)
        for n,b in B.items():
            if i<=busy[n]: out.append((i,n,'in position',None)); continue
            if i<sec(9,25): continue
            if any(a<=i<c for a,c in black): out.append((i,n,'blackout',None)); continue
            f,why=paper.evaluate_spot_breakout(b,ctx)
            extra=None
            if n=='apex_edge' and v.get('ok') and v['d']: ext=v['hi'] if v['d']>0 else v['lo']; extra=(v['d'],round(v['rng'],1),round((ext-sp[i])*v['d']/max(v['rng'],1e-9),3),round((ext-v['pbx'])*v['d']/max(v['rng'],1e-9),3),day['range_on'])
            if n=='spot_orb45' and ctx['spot']: extra=(round(day['or_hi']-sp[i],1) if day['or_hi'] else None,)
            if f:
                fires.append((hms(i),n,why)); print(tag,'FIRE',hms(i),n,why)
                e=[z for z in ex[n] if z>i]; busy[n]=e[0] if e else i+1800
            out.append((i,n,why,extra))
    return out,fires,ds
def cat(w):
    for k,c in (('in position','in position'),('blackout','blackout'),('warming','45-min window not full enough'),('range mode','range mode'),('no new entries','after 14:45'),('no impulse:','range under 60'),('spent','impulse spent (>80 %)'),('already traded','impulse already traded'),('still extending','still extending'),('waiting for a pullback','waiting for 50-78 %'),('inside the opening','inside opening range'),('already taken','PE already taken'),('old','stale spot'),('forming','OR forming')):
        if k in w: return c
    return w
if __name__=='__main__':
    ee=[sec(9,45,54),sec(11,10,50),sec(12,15,59)]; oe=[sec(10,26,48)]
    res={}
    A=run(raw,BO,[(G0,G1)],'A as lived',ee,oe)
    y=raw.copy(); r=pd.read_parquet(R+'/data/recovered/2026-12-24/NIFTY_SPOT.parquet')
    for t,c in zip(r.datetime,r.close.astype(float)):
        i=int((pd.Timestamp(t)-pd.Timestamp('2026-12-24 09:15')).total_seconds())
        if G0<=i<G1: y[i]=c
    B=run(y,[],[],'B no outage',ee,oe)
    for tag,(out,f,ds) in (('A',A),('B',B)):
        for n in config.PAIR_BOOKS:
            q=[o for o in out if o[1]==n and o[0]>=sec(12,16)]; prev=None; st=0; seg=[]
            for o in q:
                c=cat(o[2])
                if c!=prev:
                    seg.append([o[0],o[0],c,[],o[2]]); prev=c
                seg[-1][1]=o[0]
                if o[3]: seg[-1][3].append(o[3])
            print('\n==',tag,n); tot=collections.Counter()
            for a,b,c,e,w in seg:
                tot[c]+=b-a+1
                if b-a<20 and len(seg)>40: continue
                x=''
                if e and n=='apex_edge': x=f"rng {min(z[1] for z in e)}-{max(z[1] for z in e)} pullback {100*min(z[2] for z in e):.0f}..{100*max(z[2] for z in e):.0f}% side {set(z[0] for z in e)}"
                if e and n!='apex_edge': x=f"points under the high: min {min(z[0] for z in e)}"
                print(hms(a),hms(b),c,'|',x,'|',w[:110])
            print(dict(tot))
        v=ds.view(); print(tag,{k:v[k] for k in('hi','lo','or_hi','or_lo','range_on')},hms(v['t_hi']-T0),hms(v['t_lo']-T0),'range since',v['range_since'] and hms(v['range_since']-T0))
