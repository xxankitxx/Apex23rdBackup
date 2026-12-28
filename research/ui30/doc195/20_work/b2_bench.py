"""The same questions on 471 earlier sessions (14 Nov 2024 to 16 Oct 2026), the pair's own rules, each book alone. As PLAN.txt."""
from core import W,breaks
import os,math,gzip,pickle,glob,json,sys,numpy as np
from m1_main import between,boot,rng_
from scipy.stats import spearmanr
X=[]
for p in sorted(glob.glob(W+'bench_???.pkl.gz')): X+=pickle.load(gzip.open(p,'rb'))
def fee(q,v,buy): return 1.18*(20*math.ceil(q/1755)+.0003563*v)+v*(.00003 if buy else .0015)
def net(t):
    a,b=t['e']*1.0007,t['x']*.9985; lots=max(1,int(1e5//(a*65)))
    while lots>1 and lots*65*a+fee(lots*65,lots*65*a,True)>1e5: lots-=1
    q=lots*65; return 100*((b-a)*q-fee(q,a*q,True)-fee(q,b*q,False))/(a*q)
Z=2.5
def lv(t): a=dict(t['ahead']); a.pop('day extreme') if t['book']=='spot_orb45' else None; return [v for v in a.values() if v>0]
def f1(t): return None if not t['opt'] else bool(t['opt']['res']) and t['opt']['room_up_pct']<2.5
def f2(t): L=[v for v in lv(t) if v>Z]; return bool(L) and min(L)<.1*t['e']/abs(t['delta'])
def f3n(t): return any(v<=Z for v in lv(t))
def f3o(t): return None if not t['opt'] else bool(t['opt']['res']) and t['opt']['res'][0][0]-t['e']<=min(max(.004*t['e'],.15),3)
def f3(t): o=f3o(t); return True if f3n(t) else o
def moments(t):
    p=t['path'][1:-1].astype(float); sec=np.arange(1,len(p)+1).astype(float); b,a=p*.9985,p*1.0007; o={4:None,5:None,6:None}; s=t['opt']
    if not s or not len(p): return o
    if s['sup']:
        S=s['sup'][0][0]; und=np.flatnonzero(a<S-1e-6)
        if len(und):
            for st,bk,end in breaks(sec,b,a,S):
                if o[4] is None and (bk or end)-st>=60: o[4]=st+60
                if o[5] is None and bk is not None and bk-st<60: o[5]=bk
    if s['res']:
        h=np.flatnonzero(b>s['res'][0][0]+1e-6)
        if len(h): o[6]=float(sec[h[0]])
    return o
def main():
    res=[net(t) for t in X]; O={}
    print(len(X),'trades',len({t['day'] for t in X}),'days, average',round(float(np.mean(res)),2),'won',sum(v>0 for v in res),'lost',sum(v<=0 for v in res),'| option levels from the day before known',sum(t['prior'] for t in X))
    for nm,B in (('Both',('apex_edge','spot_orb45')),('Pullback',('apex_edge',)),('Opening range',('spot_orb45',))):
        I=[i for i,t in enumerate(X) if t['book'] in B]; Y=[X[i] for i in I]; V=[res[i] for i in I]; O[nm]=dict(trades=len(Y),avg=round(float(np.mean(V)),2),won=int(sum(v>0 for v in V)),lost=int(sum(v<=0 for v in V)))
        for q,f in ((1,f1),(2,f2),(3,f3),('3 Nifty only',f3n),('3 option only',f3o)): O[nm][q]=between(Y,V,[f(t) for t in Y],lambda t:t['book'])
        a=[((t['opt']['room_up_pct'] if t['opt']['res'] else 99),v) for t,v in zip(Y,V) if t['opt']]; O[nm]['rank1']=[round(float(x),3) for x in spearmanr(*zip(*a))]
        a=[(min([v for v in lv(t) if v>Z] or [9999])/(.1*t['e']/abs(t['delta'])),v) for t,v in zip(Y,V)]; O[nm]['rank2']=[round(float(x),3) for x in spearmanr(*zip(*a))]
        print('=====',nm,{k:O[nm][k] for k in ('trades','avg','won','lost','rank1','rank2')})
        for q in (1,2,3,'3 Nifty only','3 option only'):
            x=O[nm][q]; print(q,'YES',x['yes'],'NO',x['no'],'\n    yes minus no',x['diff'],'95 %',x['r95'],'for six',x['r6'],'halves',x['halves'],'per book',x['per_book'],'could see',x['could_see'])
    json.dump(O,open(W+'bench_a.json','w'),indent=1,default=str)
if __name__=='__main__': main()
