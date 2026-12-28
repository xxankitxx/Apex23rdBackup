from core import *; import bench as B; DAYS=B.days()
sys.path.insert(0,R+'loss30/agents/01_work'); from feat import feat
LV=json.load(open('D:/ApexOptions/data/learning/day_levels.json',encoding='utf-8')); J=pd.read_csv(R+'books25dec/agents/01_work/journal.csv'); J=J[(J.book=='apex_edge')&(J.ep=='SPOT-PULLBACK')]
O=pickle.load(open(R+'loss30/orb_right.pkl','rb')); out=[]; F={'exp':None}
def tgt(S,prior,b,d,hi,lo):
    sp=S[b]; c=round(sp/100)*100.; v=[prior.get(k) for k in('hi','lo','close')]+[float(np.nanmax(S[:b])),float(np.nanmin(S[:b])),hi,lo]+[c+k*100 for k in(-2,-1,0,1,2)]; v=[x for x in v if x and (x-sp)*d>=15]; return min(v,key=lambda x:(x-sp)*d) if v else None
a_,b_=map(int,sys.argv[1:3])
for day in DAYS[a_:b_]:
    D=B.day(day); S=ff(D.spot)[900:]; c={}; rng=np.random.default_rng(zlib.crc32(day.encode())); pr=[k for k in sorted(LV) if k<day]; prior=LV[pr[-1]] if pr else {}
    def px(key):
        if key not in c: k=D.ix[key]; c[key]=tuple(ff(a[k])[900:] for a in(D.ltp,D.ask,D.bid))
        return c[key]
    keys=[(k,k.split('|')) for k in D.ix if '|OPT|' in k]; W=min(p[2] for _,p in keys if p[2]>=day)
    def near(rr,K,exp,i,tol=60):
        z=[(abs(float(p[3])-K),k) for k,p in keys if p[4]==rr and p[2]==exp and D.ask[D.ix[k],i+900]>0]; return min(z)[1] if z and min(z)[0]<=tol else None
    def pull(i,d,key,exp,K,org,kind,no):
        q=px(key); op=near('PE' if d>0 else 'CE',K,exp,i,160); o=play(q,S,i,d,'pb',{},.30)
        if o is None: return
        r=dict(book='pb',kind=kind,day=day,n=no,i=i,d=d,opp=op is not None,**o)
        for P in(3,5,8):
            t=None if op is None else sign_a(q,px(op),S,i,d,P,org); z=play(q,S,t+1,d,'pb',{},.30,False) if t else None
            r[f'A{P}']=z['base'] if z else np.nan; r[f'dp{P}']=(q[1][t+1]/q[1][i]-1)*100 if z else np.nan; r[f'w{P}']=t-i if z else np.nan
        if op and i>300: s=S[i-300:i+1]*d; r['turned']=float(s[-1]-s.min())
        out.append(r)
    for n,r in enumerate(J[J.day==day].itertuples()):
        i=D.sec(r.t_in)-900; d=1 if r.rr=='CE' else -1; k=near(r.rr,r.strike,W,i,1); 
        if k is None: print('no price',day,r.strike,r.rr); continue
        f=feat(S,i); org=float(S[f['org']]) if f['d']==d else None; pull(i,d,k,W,r.strike,org,'real',n); off=r.strike-S[i]; g=0
        for j in rng.integers(900,LAST,60):
            j=int(j); kk=near(r.rr,S[j]+off,W,j,30)
            if kk and g<5 and np.isfinite(px(kk)[1][j]): pull(j,d,kk,W,float(kk.split('|')[3]),None,'rand',n); g+=1
    hi,lo=np.nanmax(S[:2701]),np.nanmin(S[:2701])
    def orb(i,d,key,line,kind,no):
        q=px(key); far=lo if d>0 else hi
        if abs(S[i]-far)<=20: return
        X=lambda b:dict(far=far,line=line,tgt=tgt(S,prior,b,d,hi,lo)); o=play(q,S,i+1,d,'orb',X(i+1),.30)
        if o is None: return
        r=dict(book='orb',kind=kind,day=day,n=no,i=i,d=d,**o)
        for T in(30,60,120,'N','60b'):
            t=sign_b(q,S,i,d,line,T); z=play(q,S,t+1,d,'orb',X(t+1),.30,False) if t else None; r[f'B{T}']=z['base'] if z else np.nan; r[f'dp{T}']=(q[1][t+1]/q[1][i+1]-1)*100 if z else np.nan
        out.append(r)
    for n,r in enumerate(x for x in O if x['day']==day):
        d=r['dir']; line=hi if d>0 else lo
        cand=[x for x in(r['a']-901,) if 2700<=x<LAST and (S[x]-line)*d>-6 and (S[x]-line)*d<12]
        if not cand: print('no break',day,r['a'],line,S[r['a']-901]); continue
        k=near(r['rr'],r['strike'],W,cand[0],1)
        if k is None: print('no price',day,r['strike']); continue
        i=cand[0]; orb(i,d,k,line,'real',n); off=r['strike']-S[i]; g=0
        for j in rng.integers(2760,LAST,80):
            j=int(j)
            if (S[j]-line)*d>0 and g<5:
                kk=near(r['rr'],S[j]+off,W,j,30)
                if kk and np.isfinite(px(kk)[1][j]): orb(j,d,kk,S[j]-.05*d,'rand',n); g+=1
x=pd.DataFrame(out); x.to_pickle(R+f'ui30/doc194/13_work/live_{a_:02d}.pkl'); print(x.groupby(['book','kind']).base.agg(['size','mean',lambda v:(v<=0).sum()]))
