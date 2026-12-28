from sim import *
import json,glob,time
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
rows=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-1[12]-??.json')):
    j=json.load(open(p,encoding='utf-8')); d=p[-15:-5]
    for bk in FAM:
        for t in (j.get(bk) or {}).get('trades') or []:
            if bk=='c20_9y' and d=='2026-12-15' and not rows: print({k:v for k,v in t.items() if not isinstance(v,(dict,list))})
            if t.get('earned_floor_val') or 'LOCK' in t.get('reason','') or 'GIVE' in t.get('reason','') or 'EXP_TR' in t.get('reason',''): rows.append((d,bk,t.get('rr'),t.get('strike'),t['t_in'],t['t_out'],t['entry'],t['exit'],t.get('exit_bid'),t.get('peak_bid'),t.get('earned_floor_val'),t.get('earned_floor_kind'),t['reason'],t.get('exit_delay_s') or t.get('exit_fill_delay_s'),t.get('exit_trigger_ltp') or t.get('trigger_exit_ltp'),t.get('t_exit_req') or t.get('exit_trigger_t')))
x=pd.DataFrame(rows,columns='day book rr k t_in t_out entry exit xbid peak floor kind why delay trg treq'.split()); x.to_pickle('floors.pkl')
print(x.notna().sum()); x=x[x.why.str.contains('LOCK|GIVE|EXP_TR|RENT')]
u=x.drop_duplicates(['day','rr','k','t_out','why'])
u=u.assign(slip=(u.exit/u.floor-1)*100,slipb=(u.xbid/u.floor-1)*100)
print(u.groupby('why')[['slip','slipb','delay']].describe(percentiles=[.1,.5]).T.round(2).to_string()); print(u.sort_values('slip').head(15).to_string())
D=B.day('2026-12-15'); k=[a for a in D.keys if '|26000|PE' in a and '2026-12-15' in a][0]; k=D.ix[k]
s=D.sec(u.iloc[0].t_in); 
import calendar
b0=int(calendar.timegm((2026,12,15,13,48,48))-19800)-D.base
for i in range(b0,b0+20): print(hm(D.base+i),D.ltp[k,i],D.bid[k,i],D.ask[k,i],D.age[k,i])
