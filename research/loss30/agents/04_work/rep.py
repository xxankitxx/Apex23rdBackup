import json,pickle,sys,os; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd
W='D:/ApexOptions/research/loss30/agents/04_work/'; tp=pickle.load(open(W+'tape.pkl','rb')); fam=[o for o in tp if o['kind']=='fam']; rnd=[o for o in tp if o['kind']=='rand']
T2=[]; 
if os.path.exists(W+'two.jsonl'):
    for l in open(W+'two.jsonl'):
        j=json.loads(l); T2+=[dict(t,day=j['day']) for t in j['tr']] if not j.get('skip') else []
RULE={2:('str',(15,20,30),'z'),4:('strad',(2,4,6),'a'),5:('fromext',(2,10,25),'p'),8:('fair',(1,2,3),'a')}
SET=[(1,x) for x in(2,4,6)]+[(2,x) for x in(15,20,30)]+[(3,x) for x in(10,20,30)]+[(4,x) for x in(2,4,6)]+[(5,x) for x in(2,10,25)]+[(6,x) for x in(5,10,20)]+[(7,x) for x in(1.5,2,2.5)]+[(8,x) for x in(1,2,3)]
def seq(tr,b,idea=None,x=None,drop=None):
    """trades of one series, busy until sold. list of (day,n,net,changed)"""
    out={}; hit=[]
    byday={}
    for n,t in enumerate(tr): byday.setdefault(t['day'],[]).append((n,t))
    for day,g in byday.items():
        free=-1; used=[]; o=[]
        for n,t in sorted(g,key=lambda a:a[1]['i']):
            base=t['v'][b+':base']; r=base; ch=0; z=t['zero']
            if idea in(1,3,7):
                k=f'{b}:{idea}/{x}'
                if k in t['v']: r=t['v'][k]; ch=int(r is None or r[0]!=base[0])
            elif idea in RULE:
                f,_,w=RULE[idea]; v=t['f'][f]
                if v is not None and v==v and not(w=='z' and not z) and not(w=='p' and z) and v>=x: r=None; ch=1
            elif idea==6 and z and t['L0'] is not None:
                if any(d==t['d'] and abs(a-t['L0'])<=x for a,d in used): r=None; ch=1
            elif idea=='drop' and n in drop: r=None; ch=1
            if ch: hit.append((n,t,base[0],None if r is None else r[0]))
            if r is None: continue
            if r[1]<free: continue
            o.append((n,r[0])); free=r[2]
            if t['L0'] is not None: used.append((t['L0'],t['d']))
        out[day]=o
    return out,hit
def dayp(o):
    r={}
    for d,v in o.items():
        m=1.
        for _,c in v: m*=1+c/100
        r[d]=(m-1)*100
    return pd.Series(r)
BB=(sys.argv[1],); rows=[]; tab=[]; rng=np.random.default_rng(4)
P={'last30':[o for o in fam if o['day'] in set(L.L30)],'early16':[o for o in fam if o['day'] in set(L.E16)],'two':T2}
print({k:(len(v),len({t['day'] for t in v})) for k,v in P.items()})
for b in BB:
  for idea,x in SET:
    if b=='RG' and idea in(3,7): continue
    line=dict(base=b,idea=idea,x=x)
    for p,tr in P.items():
        if not tr: continue
        o0,_=seq(tr,b); o1,h=seq(tr,b,idea,x); a,c=dayp(o0),dayp(o1); g=(c-a).values
        for d in a.index: rows.append((f'{idea}',x,('lvl_trail' if b=='LT' else 'spot_dual_rg')+('_2yr' if p=='two' else ''),d,round(a[d],2),round(c[d],2),sum(1 for q in h if q[1]['day']==d)))
        s='30' if p=='last30' else '16' if p=='early16' else '2y'
        line[s+'chg']=len(h); line[s+'days']=len({q[1]['day'] for q in h}); line[s+'day+']=round(g.mean(),2)
        line[s+'sav']=sum(q[2]<=0 and (q[3] is None or q[3]>0) for q in h); line[s+'lostw']=sum(q[2]>0 and (q[3] is None or q[3]<=0) for q in h)
        line[s+'hitavg']=round(np.mean([q[2] for q in h]),2) if h else None
        if any(q[3] is not None for q in h): line[s+'newavg']=round(np.mean([q[3] for q in h if q[3] is not None]),2)
        r=np.random.default_rng(1); m=[g[r.integers(0,len(g),len(g))].mean() for _ in range(1500)]; line[s+'rng']=f'{np.percentile(m,5):.1f}/{np.percentile(m,95):.1f}'
        if p=='last30': ii=[L.ALL.index(d) for d in a.index]; line['odd']=round(g[[k%2==1 for k in ii]].mean(),2); line['even']=round(g[[k%2==0 for k in ii]].mean(),2); line['xbest']=round((g.sum()-g.max())/(len(g)-1),2)
        if idea in(2,4,5,6,8) and h: # drop as many of the same kind at random
            pool=[n for n,t in enumerate(tr) if (t['zero'] if idea in(2,6) else (not t['zero'] if idea==5 else True))]; nz=sum(q[1]['zero'] for q in h)
            zi=[n for n in pool if tr[n]['zero']]; ni=[n for n in pool if not tr[n]['zero']]; K=300 if p!='two' else 50; D=[]
            for _ in range(K):
                dr=set(rng.choice(zi,min(nz,len(zi)),False)) if nz else set(); 
                if len(h)-nz: dr|=set(rng.choice(ni,len(h)-nz,False))
                D.append((dayp(seq(tr,b,'drop',0,dr)[0])-a).mean())
            line[s+'rnd']=round(np.mean(D),2); line[s+'luck%']=round(100*np.mean(np.array(D)>=g.mean()))
    if idea in(1,3,7):
        q=[(t['v'][f'{b}:base'],t['v'].get(f'{b}:{idea}/{x}',0)) for t in rnd]; q=[(u,v) for u,v in q if v!=0]; e=[v[0]-u[0] for u,v in q if v is not None]; line['randbuys']=f'{np.mean(e):+.2f} of {len(q)}, refused {sum(v is None for u,v in q)} avg {np.mean([u[0] for u,v in q if v is None] or [0]):.2f}'
    tab.append(line)
pd.set_option('display.width',330); pd.set_option('display.max_columns',60); X=pd.DataFrame(tab)
for s in('30','16','2y'):
    c=['base','idea','x']+(['odd','even','xbest','randbuys'] if s=='30' else [])+[k for k in X.columns if k[:2]==s]; print('\n',s); print(X[c].to_string())
R=pd.DataFrame(rows,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')); R.to_csv(W+f'rules_{BB[0]}.csv',index=False)
for b in BB:
    for p,tr in P.items():
        if tr: o,_=seq(tr,b); a=dayp(o); c=[v for z in o.values() for _,v in z]; print(b,p,'trades',len(c),'lost',sum(v<=0 for v in c),'avg',round(np.mean(c),2),'day',round(a.mean(),2),'losing days',int((a<=0).sum()),'of',len(a))
