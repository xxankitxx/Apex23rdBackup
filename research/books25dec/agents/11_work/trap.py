# engine function called on a made-up position: index not trusted (spot_age 9e9), premium 12 % under entry
import os,sys; os.environ['APEX_PORT']='9810'; sys.path.insert(0,'D:/ApexOptions')
from datetime import datetime
from apex import config; from apex.engine import paper
def run(book,hh,mm,age,px,spot=25300.):
    now=datetime(2026,12,24,hh,mm,0,tzinfo=config.IST); t=now.timestamp()
    b=paper.Book(book,config.VARIANTS[book],'2026-12-24'); k='NIFTY|OPT|2026-12-29|25350|CE'
    b.pos=dict(key=k,id=1,strike=25350.,rr='CE',expiry='2026-12-29',lots=1,qty=65,entry=100.,t_in=t-300,dir=1,fut_in=25350.,best=25350.,trail=False,spot_in=25300.,best_spot=25300.,peak_pts=0.,best_prem=100.,episode=None,lv_ahead=[],pb=dict(d=1,origin=25200.,ext_px=25400.,rng=200.))
    o=dict(key=k,id=1,ltp=px,bid=px-.1,ask=px+.1,age=.2,strike=25350.,rr='CE',expiry='2026-12-29')
    r=None; 
    for n in range(30):
        c=dict(now_s=t+n,now_dt=datetime.fromtimestamp(t+n,config.IST),fut=25200.,fut_mid=25200.,spot=spot if age<100 else None,spot_age=age,fut_age=.3,by_key={k:o},by_id={1:o},options=[o],blackout={},domino={'z':0,'S':0,'r15':0},advisors={},episode=None)
        try: r=paper.check_exit(b,c)
        except Exception as e: r=('ERR',repr(e))
        if r: return n,(r['reason'],r['exit']) if isinstance(r,dict) else r
    return 'STILL HELD after 30 s','pending' if b.pos.get('pending') else 'no exit requested'
for bk in('apex_edge','spot_orb45','spot_ft_prem10','lvl_trail'):
    for hh,mm,a,p in((11,0,.3,88.),(11,0,9e9,88.),(11,0,9e9,99.),(15,41,9e9,88.),(15,41,9e9,99.),(15,41,.3,88.),(11,0,30.,125.)):
        print(bk,f'{hh}:{mm:02d} index age {a:g} premium {p:g} (paid 100) ->',run(bk,hh,mm,a,p))
