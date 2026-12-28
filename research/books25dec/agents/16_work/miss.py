"""Expected pullback signals from the rebuild against what each book did. Tolerance +-20 s; 2 % of depth."""
import pickle,sys,numpy as np,pandas as pd,os
T=pd.DataFrame([{k:t[k] for k in('day','book','rr','strike','expiry','t_in','t_out','trigger_t','ep_type','ret_pct','reason')} for t in pickle.load(open('tr.pkl','rb'))])
T['trig']=T.trigger_t.fillna(T.t_in)
first={}
for b,g in T.groupby('book'): first[b]=g.day.min()
BK=sys.argv[1:] or ['spot_pb45','spot_dual','spot_dual_rg','spot_dual_lvl','lvl_trail','edge_bracket_only']
exp=T.groupby('day').expiry.min()
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
rows=[]
for day in sorted(f[:10] for f in os.listdir('c')):
    z=np.load(f'c/{day}.npz'); base=int(z['base']); d,rng,sp,ext,org,et,pbx,ro,age=(z[k] for k in('d','rng','sp','ext','org','et','pbx','ro','age')); n=len(sp)
    with np.errstate(all='ignore'):
        f=(ext-sp)*d/rng; fm=(ext-pbx)*d/rng; I=np.arange(n)
        ok=(d!=0)&(rng>=60)&(I-et>=30)&(fm<=.80)&(f>=.5)&(f<=.78)&(age<=5)
    ok[:1500]=False; ok[20700:]=False
    for b in BK:
        if day<first[b] or b not in first: continue
        g=T[(T.day==day)&(T.book==b)]
        x=exp[day]==day
        if x and b!='spot_pb45': continue
        gate=ok&~ro if b not in('spot_pb45','spot_pb45_r002','spot_dual') else ok
        tr=[(r.trig-base,r.t_in-base,(r.t_out if r.t_out==r.t_out else 1e18)-base,r.rr,r.ret_pct,r.ep_type) for r in g.itertuples()]
        busy=np.zeros(n,bool)
        for t in tr: busy[max(0,int(t[0])):int(min(n,t[2]+1))]=True
        used=set(); done=None; i=1500
        # expected
        while i<20700:
            if gate[i] and not busy[i]:
                key=(d[i],et[i])
                if key!=done:
                    done=key
                    m=[t for t in tr if abs(t[0]-i)<=20 and (t[3]=='CE')==(d[i]>0)]
                    if m: used.add(m[0][0])
                    else:
                        # already traded this impulse earlier (engine extreme time differs a second)?
                        pr=[t for t in tr if t[0]<i and t[0]>et[i]+25 and (t[3]=='CE')==(d[i]>0)]
                        rows.append((day,b,hm(i),'CE' if d[i]>0 else 'PE','MISSED' if not pr else 'same impulse, traded',round(rng[i],1),round(f[i],3),int(gate[i:i+600].sum()),i))
            elif gate[i] and busy[i]:
                t=[t for t in tr if t[0]-20<=i<=t[0]+20]
                if t: done=(d[i],et[i]); used.add(t[0][0])
            i+=1
        for t in tr:
            if t[0] not in used and t[5]=='SPOT-PULLBACK': 
                i=int(t[0]); rows.append((day,b,hm(i),t[3],'EXTRA range_on=%d'%ro[i],round(rng[i],1),round(f[i],3),0,i))
o=pd.DataFrame(rows,columns='day book time rr what rng f secs i'.split()); o.to_pickle('miss.pkl')
print(o.groupby(['book','what']).size().unstack(fill_value=0)); pd.set_option('display.width',220)
print(o[o.what!='same impulse, traded'].groupby(['day','time','rr','what']).agg(rng=('rng','first'),f=('f','first'),secs=('secs','first'),books=('book',lambda s:','.join(s))).to_string())
