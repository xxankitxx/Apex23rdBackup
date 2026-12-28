import env,warnings; warnings.filterwarnings('ignore')
import test_c15_council as C
from apex.engine import paper,council
from apex import config
names=[n for n,p in config.VARIANTS.items() if p.get('council')]
def run(name,mode,path):
    council._DAYS.clear(); eng=C._Eng(); eng.fwd=25010.; b=paper.Book(name,config.VARIANTS[name],C.DAY)
    try: a=council.Adapter(config.VARIANTS[name]['council'],C.DAY,C.W0)
    except Exception as e: return 'x '+repr(e)[:40]
    s0=3600; real=a.strat; a.strat=C._Script(s0,10**9)
    for s in range(s0-3,s0+3):
        c=C._ctx(s,ltp=150.,age=.2); eng._fwd_t=c['now_s']; eng._fwd_guess=(mode=='never'); a.step(eng,b,c)
    if not b.pos: return 'no pos'
    a.strat=real
    for k,px in enumerate(path):
        c=C._ctx(s0+3+k,ltp=px,age=.2); eng._fwd_t=c['now_s']
        eng.fwd=25010.+(k%3)*.5; eng._fwd_guess=mode=='never' or (mode=='lost' and k>60)
        try: r=a.step(eng,b,c)
        except Exception as e: return 'ERR '+repr(e)[:60]
        if r and b.trades: return f"{k}s {b.trades[-1]['ret_pct']:+.0f}% {b.trades[-1]['reason'][:22]}"
    return 'STILL HELD'
fall=[150.]*70+[105.]*200
up=[150.+min(k,100)*.9 for k in range(120)]+[153.]*200
for n in names:
    o=[run(n,m,p) for p in(fall,up) for m in('normal','lost','never')]
    if len(set(x.split(' ',1)[-1] for x in o[:3]))>1 or len(set(x.split(' ',1)[-1] for x in o[3:]))>1 or 'STILL' in ' '.join(o) or 'ERR' in ' '.join(o): print(f'{n:14s} FALL',o[:3],'\n               UP  ',o[3:])
print(len(names),'council books tried')
