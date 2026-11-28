"""Summarize already saved independent replay outputs; no production writes."""
import json
from pathlib import Path
import pandas as pd

OUT=Path('research/audits/doc92_results')
result={}
for name,path in [('saved','research/council/adv_expand_all_trades.csv'),('current',str(OUT/'current_expansion_trades.csv'))]:
    df=pd.read_csv(path); days=[]
    for day,g in df.groupby('day'):
        cap=stress=100000.
        for t in g.sort_values('i_in').itertuples():
            cap+=(t.x-t.e)*int(cap//(t.e*65))*65
            stress+=(t.x-t.e-t.e*.005)*int(stress//(t.e*65))*65
        days.append(dict(day=day,gross=cap-100000,extra_50bp=stress-100000))
    result[name]=dict(days=days,gross=sum(t['gross'] for t in days),extra_50bp=sum(t['extra_50bp'] for t in days),
        green=sum(t['gross']>0 for t in days),worst=min(t['gross'] for t in days),
        without_best=sum(t['gross'] for t in days)-max(t['gross'] for t in days),
        flat_sessions=18-len(days),loss_rate=float((df.x<df.e).mean()))
pred=pd.read_csv('research/council/trade_target_probabilities.csv')
result['probability_metrics']={}
for v in (10,20,30):
    y=(pred.peak_pct>=v).astype(int); p=pred[f'prob_hit_{v}']
    result['probability_metrics'][v]=dict(n=len(y),hits=int(y.sum()),brier=float(((p-y)**2).mean()),
        full_sample_constant_diagnostic=float(y.mean()*(1-y.mean())))
(OUT/'metrics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
