"""Independent checks of Doc112; no production or source-data writes."""
from pathlib import Path
import sys, json, hashlib, re, ast
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from apex import config, fastlab as FL
from apex.engine import conductor as C
from apex.conductor import account_sim as AS
from apex.engine.trade_conviction import compute_trade_conviction as cv
OUT=ROOT/'research/audits/doc113_results'
OUT.mkdir(exist_ok=True)
doc=(ROOT/'docs/112_CHATGPT_HANDOFF_CODE_AND_REPORTS_VERIFICATION_25NOV.md').read_text(encoding='utf-8')
hashes=[]
for p,h in re.findall(r'\| `([^`]+)` \| `([a-f0-9]{64})`',doc):
    actual=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    hashes.append(dict(file=p,match=h==actual,actual=actual))
c=C.Conductor('2026-11-25',list(config.VARIANTS))
rg=C.AdaptiveConductor('2026-11-25',list(config.VARIANTS),'regime','conductor_rg')
pool=C.load_pool(); guards=C.active_guards(pool,'2026-11-25')
order={n:i for i,n in enumerate(config.VARIANTS)}
rows=[]; coverage=[]; below70=[]
for p in sorted((ROOT/'data/paper').glob('2026-*.json')):
    day=p.stem; books=json.loads(p.read_text(encoding='utf-8'))
    coverage.append(dict(day=day,books={m['book']: dict(present=m['book'] in books,n=len(books.get(m['book'],{}).get('trades',[]))) for m in c.members}))
    if day in ('2026-10-17','2026-10-18'): continue
    for label,g in [('guard',guards),('no_guard',())]:
        r=AS.simulate_day(day,books,c.members,order,guards=g,admit=lambda trig,m,t,taken,bks: C.regime_admit(day,m,t,closed=taken,now_s=trig))
        costs=sum(round(.005*t['qty']*t['entry'],2) for t in r['trades'])
        cap=100000.; changes=0
        for t in r['trades']:
            qty=int(cap//(65*t['entry']))*65
            if qty!=t['qty']: changes+=1
            cap=round(cap+round(qty*(t['exit']-t['entry']),2)-round(.005*qty*t['entry'],2),2)
            if t['src']=='adv_expand':
                ae=re.search(r'AEI (\d+)',t.get('why') or '')
                if ae and int(ae[1])<70: below70.append(dict(label=label,day=day,time=t['time_in'],aei=int(ae[1]),pnl=t['pnl_rs']))
        rows.append(dict(day=day,label=label,n=r['n'],wins=r['wins'],gross=r['pnl_rs'],posthoc_net=round(r['pnl_rs']-costs,2),cost_debited_net=round(cap-100000,2),qty_changes=changes,trades=r['trades']))
totals={}
for label in ('guard','no_guard'):
    rr=[r for r in rows if r['label']==label]
    totals[label]={k:round(sum(r[k] for r in rr),2) for k in ('n','wins','gross','posthoc_net','cost_debited_net','qty_changes')}
    totals[label]['gross_green']=sum(r['gross']>0 for r in rr)
    totals[label]['net_green']=sum(r['posthoc_net']>0 for r in rr)
    totals[label]['net_red']=sum(r['posthoc_net']<0 for r in rr)
# Extract only pure analysis functions; no execution of narrative verdicts.
path=ROOT/'research/audits/doc111_500_agents_verify.py'
tree=ast.parse(path.read_text(encoding='utf-8'))
ns=dict(np=np,FL=FL,_TRADE_SERIES_CACHE={},_TICK_AN_CACHE={})
funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('_get_trade_series','analyze_trade_on_ticks')]
exec(compile(ast.Module(body=funcs,type_ignores=[]),str(path),'exec'),ns)
def synthetic(bids,expiry='2026-11-17'):
    opt=np.zeros((len(bids),1,2,2)); opt[:,0,0,0]=bids
    return dict(t_open=0,K=np.array([25000]),opt=opt,expiry=expiry)
base=dict(strike=25000,rr='CE',entry=100.,exit=90.,t_in=0.,t_out=5.,key='NIFTY|OPT|2026-11-23|25000|CE')
def run_case(bids,t):
    ns['_TRADE_SERIES_CACHE'].clear();ns['_TICK_AN_CACHE'].clear()
    ns['get_fl']=lambda day:synthetic(bids)
    return ns['analyze_trade_on_ticks']('2026-11-17',t,stall_s=99999)
fallback=run_case([100,105,100,np.nan,np.nan,np.nan,np.nan],base)
frac=run_case([100,105,100,99,98,97,96],dict(base,t_in=.6,t_out=5.6))
none=run_case([np.nan]*7,base)
# Verify source data contracts against actual NPZ metadata.
expiry_bad=[];fractional=0;valid_trades=0;cache_keys=[]
for p in sorted((ROOT/'data/paper').glob('2026-*.json')):
    cache=Path(FL.CACHE)/(p.stem+'.npz')
    if not cache.exists(): continue
    with np.load(cache,allow_pickle=False) as z:
        exp=str(z['expiry']); cache_keys=z.files
    books=json.loads(p.read_text(encoding='utf-8'))
    for bn in ('c20_9y','adv_expand','t28_fill','t28_fwd'):
        for t in books.get(bn,{}).get('trades',[]):
            valid_trades+=1
            if float(t['t_in'])!=round(float(t['t_in'])):fractional+=1
            te=C._expiry_of(t)
            if te!=exp:expiry_bad.append(dict(day=p.stem,book=bn,key=t.get('key'),cache_expiry=exp))
ctx=dict(spot=25000,spot_hi=25050,spot_lo=24950,pb={'rng':25})
opt=dict(ltp=100,delta=.5,rr='PE',strike=25000)
flow={field:{str(v):cv(dict(ctx,edge={field:v}),opt,'adv_expand','probe')['score'] for v in (-.8,.8)} for field in ('fut_ofi60','fut_tot_imb')}
gate={str(v):C.regime_admit('2026-11-23',{'book':'adv_expand'},dict(key='NIFTY|OPT|2026-11-23|25000|CE',weather_trig={'er60':v})) for v in (None,0,.001,.08)}
res=dict(hashes=hashes,live_members=c.members,rg_members=rg.members,guards=guards,totals=totals,rows=rows,coverage=coverage,below70=below70,synthetic=dict(stale_fallback=fallback,fractional=frac,all_missing=none),expiry_mismatches=expiry_bad,source_trade_count=valid_trades,fractional_entries=fractional,cache_keys=cache_keys,flow=flow,gate=gate)
(OUT/'independent.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps({k:res[k] for k in ('totals','below70','flow','gate','source_trade_count','fractional_entries')},indent=2))
print('Hash matches',sum(x['match'] for x in hashes),'/',len(hashes),'expiry mismatches',len(expiry_bad))
print('Synthetic stale fallback:',fallback['c1_px'],fallback['c1_k'],'all missing ok:',none['ok'],'fractional baseline:',frac['i_in'],frac['c1_t_out'])
