"""Focused integration counterexamples for the doc92 review."""
import json
from types import SimpleNamespace as NS
from pathlib import Path
import numpy as np
from apex import config
from apex.engine import paper, rules
from apex.engine.council import Adapter, LiveDay, adv_expand
from apex.engine.trade_conviction import compute_trade_conviction

out={}
D=LiveDay('2026-11-24','2026-12-01'); D.i=100; D.col[(25000,'CE')]=0
key='NIFTY|OPT|2026-12-01|25000|CE'
book=NS(name='audit',p={},ctl={},pos=dict(key=key,t_in=D.t_open+10,entry=100.,rr='CE',strike=25000,qty=650))
seen=[]
class Probe:
    def on_second(self,i,D,pos):
        seen.append(dict(pos))
        pos['earned_floor_val']=108.25
        pos['earned_floor_kind']='STALL_LOCK'
        pos['pb_i']=10
        return None
a=Adapter.__new__(Adapter); a.D=D; a.strat=Probe(); a.last_i=-1; a._rules=lambda *args:{}
ctx={'now_s':D.t_open+100,'by_key':{key:{'ltp':110.,'bid':110.}},'w0':D.expiry}
a.step(NS(),book,ctx)
D.i=101; ctx['now_s']+=1; a.step(NS(),book,ctx)
out['adapter_persistence']={'persistent_book_has_floor':'earned_floor_val' in book.pos,'second_strategy_position_has_floor':'earned_floor_val' in seen[1], 'persistent_state':book.pos.get('st')}

s=adv_expand.Strategy(); s._reset(NS(day='x',dte0=False,T=np.arange(1000),fwd=np.full(1000,25000.),bnf=np.linspace(40000.,40040.,1000)))
s.fage=0; s.fnow=25000.; s.box15=NS(ext=lambda i:(25000.,24980.)); s.box5=NS(ext=lambda i:(25000.,24995.))
s._d_bnf=np.full(1000,40000.); s._d_bnf[900]=40040.
out['signal_without_any_heavyweights']=s._signal(900,NS())

opt={'ltp':100.,'delta':.55,'rr':'CE','strike':25000}
ctx={'spot':25000.,'day_obj':NS(ahead=lambda *a:[(25050.,'R1')]),'pb':{'rng':80},'edge':{'fut_tot_imb':.7},'regime':{'state':'DIRECTIONAL'}}
cv=compute_trade_conviction(ctx,opt,None,'audit')
out['real_context_keys_conviction']=cv
out['actual_book_exit_configs']={n:{k:config.VARIANTS[n].get(k) for k in ['fill_stop','fill_tgt','prem_hard_stop','gt_arm_pct','gt_keep','stall_time_s','runner_keep_pct']} for n in ['t28_fill','t28_fwd']}
out['guard_on_expiry']=rules.check_rule('R-032',{'breadth_dir':.2,'fmv300':-20,'dte':0},{'w0':'2026-11-24'},None)
p=Path('research/audits/doc92_results/integration.json'); p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
