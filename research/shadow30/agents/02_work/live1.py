from lib import *
rng=np.random.default_rng(2); REC=pd.concat([Q.early(),Q.t30()]); REC=REC[REC.book=='spot_orb45']; R={}; ctl={}
con=None
import sqlite3; con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
used={}
for day in Q.DAYS:
    d=Live(day); S=d.S; s=S[:OR]
    if np.isfinite(s).sum()<2000: print(day,'few index prices',np.isfinite(s).sum()); 
    hi,lo=float(np.nanmax(s)),float(np.nanmin(s)); o={}
    try: o=(json.load(open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf-8')).get('spot_orb45') or {}).get('trades',[]); o=o[0].get('orb') or {} if o else {}
    except Exception as e: print(day,e)
    uh,ul=o.get('or_hi') or hi,o.get('or_lo') or lo
    b=con.execute("select max(h),min(l) from bars where kind='spot' and interval='1minute' and ts between ? and ?",(day+' 09:15',day+' 09:59:59')).fetchone()
    R.setdefault('used',[]).extend(day_orb(d,uh,ul)); base=day_orb(d,hi,lo); R.setdefault('right',[]).extend(base)
    for k in(5,10): R.setdefault(f'b{k}',[]).extend(day_orb(d,hi,lo,None,hi+k,lo-k))
    if b[0]: R.setdefault('bar',[]).extend(day_orb(d,b[0],b[1])); R.setdefault('right_to13nov',[]).extend(base)
    print(day,'used %.1f %.1f'%(ul,uh),'right %.1f %.1f'%(lo,hi),'bars',b,'| rebuilt',[(t['sg'],t['t_in'],int(t['K']),round(t['cost'],1),t['why']) for t in base],'| rec',[(r.rr,int(r.t_in-d.D.base-900),int(r.strike),round(r.cost,1)) for r in REC[REC.day==day].itertuples()])
    for ru in RULES:
        t=day_orb(d,hi,lo,ru); R.setdefault(ru,[]).extend(t); ctl.setdefault(ru,[]).extend(control(d,t,hi,lo,rng))
import pickle; pickle.dump((R,ctl),open('live1.pkl','wb'))
