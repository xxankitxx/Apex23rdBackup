from lib import *
T=load()
R={}
for d in B.days():
    r=json.load(open(f'D:/ApexOptions/data/paper/{d}.json'))
    for b,v in r.items():
        if isinstance(v,dict) and isinstance(v.get('trades'),list):
            for t in v['trades']:
                if 't_in' in t:
                    s=t.get('signal') or {}; R[(d,b,round(t['t_in'],1))]=(s.get('trend30'),t.get('delta_in'),t.get('iv_in'),t.get('dir'),t.get('why'),(t.get('pb') or {}).get('origin'),json.dumps(t.get('lv_ahead')),s.get('fut_mid'),t.get('ep_type'))
C=['tr30','delta','iv','dir','why2','origin','lv','fut','ep2']
X=pd.DataFrame([R.get((r.day,r.book,round(r.t_in,1)),(np.nan,)*9) for r in T.itertuples()],columns=C); T=pd.concat([T,X],axis=1)
T.to_pickle('T.pkl'); print(len(T),T.why2.notna().mean(),(T.c-T.c1).describe())
