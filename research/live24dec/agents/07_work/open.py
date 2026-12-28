import json,glob,collections,datetime as D
a,b=1798103886.0,1798104031.7
d=json.load(open('data/paper/2026-12-24.json',encoding='utf8'))
op=[];ex=0;st=collections.Counter()
for n,v in d.items():
    tr=(v.get('trades') or v.get('closed') or []) if isinstance(v,dict) else []
    for t in tr:
        ti,to=t.get('t_in'),t.get('t_out')
        if ti and to and ti<b and to>a: op.append((n,t.get('key'),round(t['entry'],2),round(t.get('exit') or 0,2),D.datetime.fromtimestamp(ti).strftime('%H:%M:%S'),D.datetime.fromtimestamp(to).strftime('%H:%M:%S'),t.get('ret_pct'),t.get('stale_exit'),str(t.get('reason'))[:50]))
print(len(d),'books; trades open in the drop',len(op),'in',len({x[0] for x in op}),'books')
for x in sorted(op,key=lambda x:x[5])[:45]: print(x)
if not op: print({k:str(v)[:300] for k,v in list(d['apex_edge'].items())[:12]})
try:
    import pandas as pd
    for f in ('NIFTY_SPOT',):
        p=pd.read_parquet(f'data/recovered/2026-12-24/{f}.parquet');print(p.columns.tolist(),len(p));print(p.head(2));print(p.tail(2))
except Exception as e: print(e)
