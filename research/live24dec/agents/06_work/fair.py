"""What each trade held through the outage got, against what its own written rule would have got on the recovered prices (first price
in the second AFTER the level was crossed). Rule levels fixed from config before looking. 4 council books are not computable here."""
import json,pandas as pd,pickle,datetime as dt
d=pd.read_parquet('D:/ApexOptions/data/recovered/2026-12-24/ALL_gap_123328_125033.parquet',columns=['key','close','datetime','volume']); d['p']=d.close.astype(float); d['t']=d.datetime.str[11:]; d['v']=d.volume.astype(float)
O='NIFTY|OPT|2026-12-29|'; S={k:x.sort_values('t') for k,x in d.groupby('key')}
def aft(k,t): x=S[k][S[k].t>t]; return x.p.iloc[0],x.t.iloc[0]
def cr(k,lv,up): x=S[k]; x=x[x.p>=lv] if up else x[x.p<=lv]; return None if x.empty else x.t.iloc[0]
B=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json')); act=wh=0;n=0;ch=0
sm=S[O+'25400|PE'].copy(); sm.index=pd.to_datetime(sm.datetime); a=sm.p.rolling('30s').mean(); a=a[a.index>='2026-12-24 12:33:58']
f=a[a<=139.10*1.005]; ft=str(f.index[0])[11:] if len(f) else None; print('t28_fill cushion floor +0.5 % on 30-s average first at',ft)
for k,b in B.items():
  for t in b['trades']:
    if not(t['t_in']<=1798095813 and t['t_out']>=1798095808): continue
    key=t['key']; e=t['entry']; r=None
    if k in('sq_expand','ch_break','adv_expand','summit_turn'): c=None; r='council, not computable'
    elif k.startswith('n01'): c=cr('NIFTY|FUT',t['fut_in']+10,True); r='future 10 points against'
    elif k=='p05_adaptive': c=cr(key,e*.95,False); r='-5 %'
    elif k=='t28_fill': c=ft; r='cushion floor'
    elif k in('spot_pb45','spot_dual','spot_dual_rg','spot_dual_lvl','edge_gate_only'): c=cr('NIFTY|SPOT',25296.0,False); r='index at impulse origin'
    else: c=cr(key,e*.9,False); r='-10 %'
    n+=1; act+=t['pnl_rs']
    if c: 
        p,tt=aft(key,c); x=(p-e)*t['qty']; wh+=x; ch+=1
        print(f"{k:20s} {key[-8:]} in {e:.2f} got {t['exit']:.2f} at {t['time_out']} ({t['pnl_rs']:+.0f}) | rule {r} at {c} -> {p:.2f} ({x:+.0f}) diff {t['pnl_rs']-x:+.0f}")
    else: print(k,r,t['pnl_rs']); wh+=t['pnl_rs']
print(n,'trades',ch,'computable; got',round(act),'rule',round(wh))
# fills against the recorded prints after the restart
_,_,pr=pickle.load(open('D:/ApexOptions/research/live24dec/agents/06_work/spot.pkl','rb'))
bad=0;m=0
for k,b in B.items():
  for t in b['trades']:
    if t['t_in']<=1798095813 and t['t_out']>=1798095808:
      q=[(x,p) for x,kk,p in pr if kk==t['key'] and t['t_out']-3<=x<=t['t_out']]
      if q: m+=1; bad+= t['exit'] not in [p for _,p in q]
print('exit price present on the tape in the 3 s before the fill:',m-bad,'of',m)
# AVWAP: the outage's volume was put into minute 215 at 12:50's price
x=S['NIFTY|FUT']; vw=(x.p*x.v).sum()/x.v.sum(); print('future: recovered volume',x.v.sum(),'average price',round(vw,2),'booked at 25360 with volume 144040; day volume then 1742455; VWAP error',round((25360-vw)*144040/1742455,3))
