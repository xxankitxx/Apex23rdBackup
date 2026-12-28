"""Part B and C(1), C(2): 24 Dec only. See PLAN.md."""
import json,re,sys,bisect,collections,pickle
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
R='D:/ApexOptions/';W=R+'research/live24dec/agents/02_work/'
sys.path.insert(0,R)
from apex.engine.agree import is_voice
hhmm=lambda h,m,s=0:1798061400+0+(h*3600+m*60+s)-0
MID=1798083899.99-(9*3600+14*60+59)           # epoch of 00:00 IST, from the first minute line
GAPS=[(MID+12*3600+33*60+28,MID+12*3600+50*60+33),(MID+14*3600+48*60+6,MID+14*3600+50*60+31)]
clean=lambda a,b:all(b<g0 or a>g1 for g0,g1 in GAPS)
ev=[]
for l in open(R+'data/evidence/2026-12-24.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r.get('halted') : continue
    d={r['contract'][1]:tuple(r['reading'][:2])}
    if r.get('other'): d.setdefault(r['other']['contract'][1],tuple(r['other']['reading'][:2]))
    p=(r.get('peers') or {}).get('rows'); bk=None
    if isinstance(p,list):
        f=sum(x.get('state')=='for' for x in p);g=sum(x.get('state')=='against' for x in p)
        if f+g: bk=(f-g)/(f+g)
    h=r.get('heldExit') or {}
    ev.append((r['at'],d,bk,h.get('netRs'),r.get('trade')))
ET=[e[0] for e in ev]
def evid(t,s):
    i=bisect.bisect_right(ET,t)-1
    if i<0 or t-ET[i]>5: return None
    e=ev[i][1].get(s)
    return max(-1,min(1,e[0]/e[1])) if e and e[1] and e[1]>=25 and e[0] is not None else None
M=[json.loads(l) for l in open(R+'data/paper/readings_2026-12-24.jsonl',encoding='utf-8')]
def side(r,s):
    o='PE' if s=='CE' else 'CE';v={}
    x=evid(r['ts'],s)
    if x is not None: v['evidence']=x
    f=(r['forecast'] or {}).get(s)
    if f and f['up'] is not None and f['down'] is not None: v['forecast']=max(-1,min(1,(f['up']-f['down'])/.25))
    w=r['now']
    if w: v['sidenow']=0 if w['side'] not in('CE','PE') else (1 if w['side']==s else -1)*min(4,abs(w['score']))/4
    w=(r['watch'] or {}).get(s)
    if w in('clear','away','unsettled'): v['sidewatch']={'clear':1,'away':-1,'unsettled':0}[w]
    p=r['premium']
    if p and (p[s] or p[o]): v['premium']=0 if p[s] and p[o] else .5 if p[s] else -.5
    m=re.search(r'(no lean|(slight|clear) lean (up|down))',str(r['lab']),re.I)
    if m: v['lab']=0 if not m[2] else (1 if (m[3].lower()=='up')==(s=='CE') else -1)*(1 if m[2].lower()=='clear' else .5)
    h=r['held']
    if h and h['conditions']: v['conditions']=(1 if h['side']==s else -1)*np.mean([(q[1]>0)-(q[1]<0) for q in h['conditions']])
    return v
N=['evidence','forecast','sidenow','sidewatch','premium','lab','conditions','total','count']
def full(v):
    v=dict(v);b=[v[k] for k in N[:6] if k in v]
    if len(b)>=3: v['total']=float(np.mean(b)); c=sum(x>0 for x in b)-sum(x<0 for x in b); v['count']=1 if c>=2 else -1 if c<=-2 else 0
    return v
G={s:np.full((len(M),len(N)),np.nan) for s in('CE','PE')}
for i,r in enumerate(M):
    for s in G:
        for k,x in full(side(r,s)).items(): G[s][i,N.index(k)]=x
MT=np.array([r['ts'] for r in M]);spot=np.array([r['spot'] for r in M],float)
T=[t for t in pickle.load(open(W+'d_2026-12-24.pkl','rb')) if t['t_in'] and t['t_out'] and t['ret_pct'] is not None]
for t in T:
    a,b=t['entry_ask'],t['exit_bid'];t['ret']=(100*(b/a-1) if a and b and abs(a/t['entry']-1)<.05 else t['ret_pct'])-.4
C=collections.Counter()
g=collections.defaultdict(list)
for t in T:
    if not is_voice(t['book']): continue
    C['book trades']+=1
    if not clean(t['t_in'],t['t_out']): C['left out, open in a gap']+=1; continue
    g[(int(t['t_in']//60),t['rr'])].append(t)
rows=[]
for (m,s),v in g.items():
    t0=min(t['t_in'] for t in v);i=int(np.searchsorted(MT,t0,'right'))-1
    if i<0 or t0-MT[i]>95: C['no minute line']+=1; continue
    rows.append((i,s,float(np.mean([t['ret'] for t in v])),t0,float(np.mean([t['t_out'] for t in v])),len(v)))
print(dict(C),'distinct (minute, side):',len(rows),'losers',sum(r[2]<=0 for r in rows),'avg %.2f'%np.mean([r[2] for r in rows]))
ret=np.array([r[2] for r in rows]);ix=np.array([r[0] for r in rows]);sd=np.array([r[1]=='CE' for r in rows])
def table(shift):
    j=(ix+shift)%len(M);X=np.where(sd[:,None],G['CE'][j],G['PE'][j]);o=[]
    for k in range(len(N)):
        a=X[:,k]>0;b=X[:,k]<0
        if N[k]=='total': a=X[:,k]>=.2;b=X[:,k]<=-.2
        if a.sum()<5 or b.sum()<5: o.append((np.nan,np.nan));continue
        o.append(((ret[a]>0).mean()*100-(ret[b]>0).mean()*100,ret[a].mean()-ret[b].mean()))
    return np.array(o),X
base,X=table(0);null=np.array([table(s)[0] for s in range(10,len(M)-10)]);sdv=np.nanstd(null,0)
Z=np.nanmax(np.abs(null/sdv).reshape(len(null),-1),1)
f=lambda m:f'{m.sum():4d} trades {int((ret[m]<=0).sum()):3d} lost {int((ret[m]>0).sum()):3d} won avg {ret[m].mean() if m.any() else 0:+.2f}'
print('B. all books 24 Dec: FOR | AGAINST | SILENT ; p alone, p corrected (win, avg)')
for k,n in enumerate(N):
    a=X[:,k]>0;b=X[:,k]<0
    if n=='total': a=X[:,k]>=.2;b=X[:,k]<=-.2
    p=[(np.abs(null[:,k,q])>=abs(base[k,q])).mean() for q in(0,1)];pc=[(Z>=abs(base[k,q]/sdv[k,q])).mean() if np.isfinite(base[k,q]) else np.nan for q in(0,1)]
    print(f'{n:10s}',f(a),'|',f(b),'|',f(~a&~b),'| diff win %+.0f avg %+.2f p %.2f/%.2f corrected %.2f/%.2f'%(*base[k],*p,*pc))
# calls and puts by day: the side alone
for s in(True,False): print('calls' if s else 'puts',f(sd==s))
# C2 all books: alarms while holding
K=N.index('total')
def alarms(level):
    A=[];B=[]
    for i,s,r,t0,t1,n in rows:
        e=int(np.searchsorted(MT,t0,'right'));z=int(np.searchsorted(MT,t1,'right'))-1;x=G[s][:,K];d=1 if s=='CE' else -1
        done=False
        for j in range(e,z+1):
            if MT[j]>=t1 or np.isnan(x[j]) or np.isnan(x[j-1]): continue
            hit=(x[j]<0<=x[j-1]) if level==0 else (x[j]<=-.2<x[j-1])
            rest=d*(np.interp(t1,MT,spot)-spot[j]);age=(MT[j]-t0)/60
            if hit and not done: A.append((age,rest,r,j)); done=True;break
            B.append((age,rest,r,j))
    return A,B
for lv in(0,-20):
    A,B=alarms(lv);a=np.array([x[:3] for x in A]);b=np.array([x[:3] for x in B]);d=[]
    for q in a:
        m=np.abs(b[:,0]-q[0])<=1.5
        if m.any(): d.append(q[1]-b[m,1].mean())
    d=np.array(d);h=np.array([x[3]//30 for x in A])[:len(d)]
    print(f'C2 alarm {lv}: {len(a)} trades with it, {int((a[:,2]<=0).sum())} lost, avg {a[:,2].mean():+.2f}; index points for the side from alarm to exit {a[:,1].mean():+.1f}, against same-age no-alarm difference {d.mean():+.1f}; worse after in {int((a[:,1]<0).sum())}; distinct half-hours {len(set(h))}')
# C1 main account, minute by minute, call rebuilt from its nine counted readings that were saved
print('C1 main account')
for t in [t for t in T if t['book']=='conductor']:
    print(t['src'],t['rr'],round(t['ret'],1),'net_rs',t['net_rs'])
    for i in np.where((MT>t['t_in'])&(MT<t['t_out']))[0]:
        v=side(M[i],t['rr']);j=bisect.bisect_right(ET,MT[i])-1;bk=ev[j][2] if MT[i]-ET[j]<=5 else None;rs=ev[j][3] if MT[i]-ET[j]<=5 else None
        if bk is not None: v['books']=bk
        tot=100*np.mean(list(v.values()));print('  ',M[i]['t'],'n',len(v),'total %+.0f'%tot,'count %+d'%(sum(x>0 for x in v.values())-sum(x<0 for x in v.values())),'net Rs',None if rs is None else round(rs),{k:round(float(x),2) for k,x in v.items()})
