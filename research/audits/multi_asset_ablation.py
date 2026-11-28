"""Fixed walk-forward feature ablation on the opportunity study's common events.

One deliberately simple Ridge model, no tuning. Prediction targets five-minute
option returns after spread, before extra costs. This is not a promotion test.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/research/multi_asset_opportunities'
OWN = ['f60','f180','f300','future60']
HEAVY = ['hw60','hw180','hw300','br60','br180','br300','bank60','nonbank60','bank180','nonbank180','residual60']
SISTER = ['bn60','fin60','bn180','fin180','bn300','fin300']


def main():
    e = pd.read_csv(OUT/'events.csv')
    t = pd.read_csv(OUT/'outcomes.csv').query('delay == 1 and horizon == 300')
    keys = ['day','family','i','side']
    df = e.merge(t[keys+['ret','i_in','i_out']], on=keys, validate='one_to_one')
    # Common complete feature population so an apparent improvement cannot be a coverage change.
    df = df.dropna(subset=OWN+HEAVY+SISTER).copy()
    sign = np.where(df.side=='CE',1,-1)
    for name in OWN+HEAVY+SISTER:
        df[name] *= sign
    df['clock'] = df.i / 22500
    df['expiry_day'] = (df.day == df.expiry).astype(float)
    dummy = pd.get_dummies(df.family,prefix='family',dtype=float)
    df = pd.concat([df,dummy],axis=1)
    context=['clock','expiry_day']+list(dummy)
    groups={'own':OWN+context,'own_heavy':OWN+HEAVY+context,
            'own_heavy_sisters':OWN+HEAVY+SISTER+context}
    days=sorted(df.day.unique()); predictions=[]; coefs=[]
    for day in days[8:]:
        train=df[df.day<day];test=df[df.day==day]
        # Equal total weight per training day. Multiple event families still overlap.
        weight=1/train.groupby('day').day.transform('size').to_numpy()
        weight *= len(weight)/weight.sum()
        y=train.ret.clip(-30,30)  # fixed training robustness; evaluation returns remain untrimmed
        for name,features in groups.items():
            model=make_pipeline(SimpleImputer(),StandardScaler(),Ridge(alpha=100))
            model.fit(train[features],y,ridge__sample_weight=weight)
            p=model.predict(test[features])
            for row,estimate in zip(test.to_dict('records'),p):
                predictions.append({k:row[k] for k in keys+['ret','i_in','i_out']}|dict(model=name,prediction=float(estimate)))
            coefs.append(dict(day=day,model=name,coefficients=dict(zip(features,model[-1].coef_.tolist()))))
    P=pd.DataFrame(predictions);P.to_csv(OUT/'ablation_predictions.csv',index=False)
    summary=[]
    for name,g in P.groupby('model'):
        selected=g[g.prediction>.5]
        daily=[]
        for day,d in g.groupby('day'):
            daily.append(dict(day=day,n=len(d),mae=float(np.abs(d.ret-d.prediction).mean()),
                correlation=float(d.ret.corr(d.prediction)) if d.prediction.std()>0 else None))
        summary.append(dict(model=name,events=len(g),days=g.day.nunique(),
            mean_actual=float(g.ret.mean()),mae=float(np.abs(g.ret-g.prediction).mean()),
            correlation=float(g.ret.corr(g.prediction)),selected=len(selected),
            selected_mean=float(selected.ret.mean()),selected_win_pct=float(100*(selected.ret>0).mean()),daily=daily))
    (OUT/'ablation.json').write_text(json.dumps(dict(summary=summary,coefficients=coefs,
        specification='Expanding prior-day training after eight sessions; Ridge alpha100; train target clipped +/-30%; equal day weights; common complete events; fixed gate predicted return >0.5%.',
        limitations='Overlapping event labels and reused historical data. Gate summaries omit account sequencing, charges and all-in sizing. This is a feature screen, not a profitable strategy.'),indent=2))
    print(pd.DataFrame([{k:v for k,v in r.items() if k!='daily'} for r in summary]).to_string(index=False))


if __name__=='__main__':main()
