"""Agent 08: the 4 trades open across the drop against the recovered prices; and any conductor account holding then; index path in the lost seconds."""
import json,glob,os,pandas as pd
R='D:/ApexOptions/'; d=json.load(open(R+'data/paper/2026-12-24.json')); X=pd.read_parquet(R+'data/recovered/2026-12-24/gap2_1448/ALL_gap_144806_145031.parquet')
for c in('open','high','low','close'): X[c]=pd.to_numeric(X[c])
X['tm']=X.datetime.str[11:19]
for b,v in d.items():
    if not isinstance(v,dict): continue
    for t in v.get('trades') or []:
        if t['time_in']<='14:48:06' and t['time_out']>='14:48:06':
            q=X[X.key==t['key']]; print(b,{k:t.get(k) for k in('key','time_in','time_out','entry','exit','exit_bid','exit_ask','exit_trigger_px','exit_quote_age','exit_fill_delay_s','reason','pnl_rs','ret_pct','stop_fut','fut_out')})
            z=q[q.tm>=t['time_out']].head(2); print('   lost seconds: low %.2f at %s, high %.2f at %s; first %.2f last %.2f; at exit time:'%(q.low.min(),q.loc[q.low.idxmin(),'tm'],q.high.max(),q.loc[q.high.idxmax(),'tm'],q.open.iloc[0],q.close.iloc[-1]),z[['tm','low','high']].values.tolist())
    p=v.get('pos')
    if p: print('still open in file',b)
for n in('NIFTY|SPOT','NIFTY|FUT','BANKNIFTY|SPOT','INDIAVIX|SPOT'):
    q=X[X.key==n]; print(n,'open',q.open.iloc[0],'high',q.high.max(),q.loc[q.high.idxmax(),'tm'],'low',q.low.min(),q.loc[q.low.idxmin(),'tm'],'close',q.close.iloc[-1],'bars',len(q),q.tm.iloc[0],q.tm.iloc[-1])
for f in glob.glob(R+'data/paper/conductor*_2026-12-24.jsonl')+glob.glob(R+'data/paper/trial*_2026-12-24.jsonl'):
    for l in open(f,encoding='utf-8'):
        try: j=json.loads(l)
        except Exception: continue
        a,z=str(j.get('time_in') or ''),str(j.get('time_out') or '')
        if a and z and a<='14:48:06'<=z: print(os.path.basename(f),a,z,j.get('book') or j.get('name'),j.get('key'))
l=open(R+'data/paper/conductor_2026-12-24.jsonl',encoding='utf-8').readlines(); print(len(l),l[-1][:500])
print(sum(1 for l in open(R+'data/paper/events_2026-12-24.jsonl',encoding='utf-8') if '"14:49:' in l),'event lines stamped 14:49')
