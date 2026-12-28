"""How often the Trigger's old 12-minute-break rule would light gold while the account held nothing (24 Dec), same maths as app.js spotCorners + engine _spot_range."""
import json,sys,os,bisect
from datetime import datetime,timezone,timedelta
D=sys.argv[1]; IST=timezone(timedelta(hours=5.5 and 5,minutes=30)); H=os.path.dirname(os.path.abspath(__file__))
hm=lambda t:datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
P=json.load(open(f"{H}/../../../../data/paper/{D}.json",encoding='utf-8'))['conductor']
tr=[(t['t_in'],t['t_out'],t['src'],t['dir'],t.get('best_spot')) for t in P['trades']]
print({k:v for k,v in P.items() if k not in('trades','p')}.__repr__()[:500]); print([(hm(a),hm(b),c,d,e) for a,b,c,d,e in tr])
S=[x for x in json.load(open(f"{H}/spot_{D}.json")) if x[1]>0 and '09:15:00'<=hm(x[0])<='15:30:00']
T=[x[0] for x in S]; gold=near=flat=warm=0; ev=[]; last=-999; ent={}
for i,(t,sp,age) in enumerate(S):
    j=bisect.bisect_left(T,t-720); w=[x[1] for x in S[j:i]]
    held=any(a<=t<b for a,b,*_ in tr)
    if held: continue
    flat+=1
    if len(w)<576 or t-S[0][0]<715: warm+=1; continue
    hi,lo=max(w),min(w); W=max(hi-lo,1e-6); d=1 if sp>=(hi+lo)/2 else -1
    push=(sp-lo)/W if d>0 else (hi-sp)/W
    done=[x for x in tr if x[1]<=t]; sl=done[-1] if done else None
    free=not(sl and sl[4] is not None and sl[3]==d and (sp-sl[4])*d<=0)
    if push>=1 and free and age<=5:
        gold+=1
        if t-last>60: ev.append((hm(t),d))
        last=t
    elif push>=.8 and free: near+=1
print(D,'seconds flat',flat,'warming',warm,'gold',gold,'separate gold spells (60 s apart)',len(ev),'near',near); print(ev)
for a,*_ in tr:
    i=bisect.bisect_left(T,a)-1; print('entry',hm(a),'gold within 15 s before:',any(abs(T[i]-datetime.strptime(f"{D} {e[0]}","%Y-%m-%d %H:%M:%S").replace(tzinfo=IST).timestamp())<=15 for e in ev))
