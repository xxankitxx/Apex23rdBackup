"""Agent 08: every silence over 5 s in the day's tape, by receive time. Streams: whole feed, 3 indices, VIX, 3 futures, all options together, all option order books together, each weekly option within 150 points of the index, each other option.
'filled' = exchange seconds inside the silence that did reach the tape late (delayed, not lost). 'feed' = the most messages of ANY contract in the silence: 0-few means the feed stopped, many means only this contract was quiet."""
import json,numpy as np
s=lambda h,m,x=0:h*3600+m*60+x
hh=lambda t:'%02d:%02d:%05.2f'%(t//3600,t%3600//60,t%60)
P=[np.load(f'scan_{i}.npz') for i in(1,2)]; ids=sorted(set(P[0]['ids'])|set(P[1]['ids'])); ix={a:i for i,a in enumerate(ids)}
t=np.concatenate([p['t'] for p in P]); k=np.concatenate([np.array([ix[a] for a in p['ids']])[p['k']] for p in P]); x=np.concatenate([p['x'] for p in P]); print('lines',len(t),'out of order',int((np.diff(t)<0).sum()))
reg={}
for i in(1,2):
    for kk,_,d in json.load(open(f'reg_{i}.json')):
        if kk=='reg': reg.update({q['token']:q for q in d})
key=np.array([(reg.get(a) or reg.get('4.1'+a[3:]) or {'key':a})['key'] for a in ids]); dep=np.array([a.startswith('4.2') for a in ids]); isopt=np.array(['OPT' in a for a in key])
def show(name,mask,a,b,lim=40,ret=False):
    q=np.flatnonzero(mask); q=q[(t[q]>=a)&(t[q]<=b)]; tt=np.concatenate([[a],t[q],[b]]); d=np.diff(tt); g=np.flatnonzero(d>5); out=[]
    ex=np.unique(x[q])
    for j in g:
        u,v=tt[j],tt[j+1]; fd=max(0,int(np.searchsorted(t,v-.001)-np.searchsorted(t,u+.001,'right'))); fill=max(0,int(np.searchsorted(ex,v-3)-np.searchsorted(ex,u+1,'right'))); out.append((u,v,v-u,fd,fill))
    if ret: return out
    print(f'\n{name}: {len(q)} messages, {len(out)} silences over 5 s, total {sum(o[2] for o in out):.0f} s')
    for o in sorted(out,key=lambda o:-o[2])[:lim] if len(out)>lim else out: print('  ',hh(o[0]),'->',hh(o[1]),'%.1f s'%o[2],'| other messages meanwhile',o[3],'| filled later',o[4])
O=s(9,15); CI=s(15,30); CF=s(15,40)
show('WHOLE FEED',np.ones(len(t),bool),O,CF)
for n in('NIFTY|SPOT','BANKNIFTY|SPOT','FINNIFTY|SPOT','INDIAVIX|SPOT'): show(n,(key==n)[k],O,CI,15)
for n in('NIFTY|FUT','BANKNIFTY|FUT','FINNIFTY|FUT'):
    show(n+' quotes',((key==n)&~dep)[k],O,CF,12)
show('NIFTY|FUT order book',((key=='NIFTY|FUT')&dep)[k],O,CF)
show('ALL OPTIONS quotes',(isopt&~dep)[k],O,CF); show('ALL OPTIONS order books',(isopt&dep)[k],O,CF)
print('\nweekly options 25200-25500, each contract, silences over 5 s apart from the two known stops')
n2=[]
for n in sorted(set(key[isopt])):
    f=n.split('|'); a=O; m=((key==n)&~dep)[k]; first=t[m].min(); last=t[m].max()
    o=[g for g in show(n,m,max(a,first),min(CF,last),ret=True) if not(g[0]<s(12,33,40)<g[1] or g[0]<s(14,49)<g[1])]
    if f[2]=='2026-12-29' and 25200<=int(f[3])<=25500: print('  ',n,'count',len(o),'longest',['%s %.1fs feed %d'%(hh(g[0]),g[2],g[3]) for g in sorted(o,key=lambda g:-g[2])[:3]])
    n2.append((n,len(o)))
print('all option contracts',len(n2),'with none',sum(c==0 for _,c in n2),'median count',np.median([c for _,c in n2]),'max',max(n2,key=lambda z:z[1]))
# slow seconds of the whole feed: delay = receive minus exchange time of NIFTY spot
m=(key=='NIFTY|SPOT')[k]&(x>0)&(t>O)&(t<CI); d=t[m]-x[m]; tm=t[m]
for h in range(9,16):
    z=(tm//3600)==h
    if z.any(): print('hour',h,'delay of NIFTY spot s: median %.2f 99th %.2f worst %.2f'%(np.median(d[z]),np.percentile(d[z],99),d[z].max()))
a=np.arange(O,CF); have=np.zeros(len(a),bool); sec=t.astype(int); u=sec[(sec>=O)&(sec<CF)]-O; have[u]=True; print('seconds with no message at all',int((~have).sum()),'of',len(a))
sp=set(np.unique(x[(key=='NIFTY|SPOT')[k]]).tolist())
miss=[q for q in range(O,CI) if q not in sp]; r=[]
for q in miss:
    if r and q==r[-1][1]+1: r[-1][1]=q
    else: r.append([q,q])
print('NIFTY spot exchange seconds missing',len(miss),'runs over 5 s:',[(hh(a),hh(b),b-a+1) for a,b in r if b-a+1>5],'| shorter runs',sum(b-a+1<=5 for a,b in r))
