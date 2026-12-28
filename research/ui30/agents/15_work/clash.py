import csv,collections as C
R=list(csv.DictReader(open('research/ui30/agents/15_work/moments.csv',encoding='utf-8')))
print(len(R))
def sgn(r):
    s={}
    s['conditions']={'FAVOUR':1,'AGAINST':-1}.get(r['cond'],0)
    p=float(r['win_p']); s['win chance']=1 if p>=60 else -1 if p<=40 else 0
    s['side now']={'same':1,'other':-1}.get(r['side_now'],0)
    s['side watch']={'clear':1,'away':-1}.get(r['watch'],0)
    s['commentary verdict']={'HOLD':1,'EXIT-SOON':-1}.get(r['verdict'],0)
    s['last remark']={'confidence':1,'praise':1,'warning':-1}.get(r['tone'],0)
    s['agree']=1 if float(r['ag_p'] or 50)>=55 else -1 if float(r['ag_p'] or 50)<=45 else 0
    s['six-row']=0 if r['six']=='' else 1 if int(r['six'])>=20 else -1 if int(r['six'])<=-20 else 0
    return s
tot=C.Counter();pair=C.Counter();cnt=C.Counter()
bt=C.defaultdict(list)
for r in R:
    s=sgn(r);pos=[k for k in s if s[k]>0];neg=[k for k in s if s[k]<0]
    c=bool(pos and neg);tot['clash']+=c;tot['2v2']+=len(pos)>=2 and len(neg)>=2
    for a in pos:
        for b in neg: pair[a+' FOR / '+b+' AGAINST']+=1
    for k in s: cnt[k,s[k]]+=1
    bt[r['trade']].append((r['t'],r['acct_pct'],len(pos),len(neg),pos,neg))
print(tot);[print(v,k) for k,v in pair.most_common(18)]
for k in ['conditions','win chance','side now','side watch','commentary verdict','last remark','agree','six-row']: print(k,'for',cnt[k,1],'neutral',cnt[k,0],'against',cnt[k,-1])
for t,x in bt.items():
    print(t,len(x),'min; clash',sum(1 for y in x if y[2] and y[3])); w=max(x,key=lambda y:min(y[2],y[3])*10+y[2]+y[3]); print('  worst',w)
print(C.Counter(r['prem_own'] for r in R))
print('changes per trade-minute of verdict/cond/win:',sum(1 for a,b in zip(R,R[1:]) if a['trade']==b['trade'] and a['cond']!=b['cond']))
