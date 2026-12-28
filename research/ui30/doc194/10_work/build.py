"""Rebuild the counted readings once a second while held, both days, with the engine's own functions on the recorded session.
Six rows: exact as recorded. Side now, conditions: engine functions on data/research/fastlab. Books: apex/engine/agree on the day's trades.
Forecast: 15 s ledger, exact contract. Side watch, premium, lab: minute lines (24 Dec); 23 Dec side watch rebuilt, premium+lab unknown."""
import json,sys,bisect,re
import numpy as np
R='D:/ApexOptions/'; sys.path.insert(0,R); sys.dont_write_bytecode=True
from apex.engine import sidenow,conditions,agree,sidewatch
from apex.engine.council import noise_brk
W=R+'research/ui30/doc194/10_work/'
def ff(a):
    a=np.array(a,float)
    for i in range(1,len(a)):
        m=~np.isfinite(a[i]); 
        if a.ndim==1: a[i]=a[i-1] if m else a[i]
        else: a[i][m]=a[i-1][m]
    return a
class L: pass
def day(d,out,chk):
    z=np.load(R+f'data/research/fastlab/{d}.npz'); t0=int(z['t_open']); fwd=ff(z['fwd']); lv=L(); lv.fwd=fwd; lv.bnf=ff(z['sis'][:,0])
    with np.errstate(all='ignore'): lv.hwl=np.log(ff(z['hw']))
    lv.hww=z['w'].astype(float); band=noise_brk.band_for(d)[0]; memo={};cm={}
    try: M=[json.loads(l) for l in open(R+f'data/paper/readings_{d}.jsonl')]
    except OSError: M=[]
    MT=[m['ts'] for m in M]
    fc={}
    for l in open(R+f'data/paper/forecasts_{d}.jsonl'):
        r=json.loads(l)
        if (r.get('extra') or {}).get('tag') in('held','exe'):
            fc.setdefault(r['instrument'],[]).append((r['feature_cutoff_t'],r['forecast']['pT']['300']-r['forecast']['pA']['300']))
    J=json.load(open(R+f'data/paper/{d}.json',encoding='utf8'))
    books={k:(v.get('trades') or []) for k,v in J.items() if isinstance(v,dict) and agree.is_voice(k)}
    a=b=n=m2=0; bad={}
    for m in M:
        i=int(m['ts']-t0)
        if not 60<i<22500: continue
        s=sidenow.read(i,fwd,band,memo); n+=1
        a+=[x['dir'] for x in s['readings']]==[x[1] for x in m['now']['readings']]
        h=m['held']
        if h and h['conditions']:
            c=conditions.read(i,lv,h['side'],cm); m2+=1; 
            b+=abs(sum(x['dir'] for x in c['readings'])-sum(x[1] for x in h['conditions']))<=1
    if M: chk.append(f'{d}: side now four parts identical {a} of {n}; conditions within one step of five {b} of {m2}')
    # side watch, 23 Dec
    sw={}
    if not M:
        prev,asof,why=sidewatch.load_prev(d,str(z['expiry'])); K=list(z['K']); mid=np.nanmean(z['opt'].astype(float),axis=3)
        chk.append(f'{d} side watch: lines from {asof} {why}')
        for mode in('prevline','blend'):
            st={k:v[2] for k,v in prev.items()}; ser=[]
            for c in range(25):
                e=c*900+899
                F=fwd[min(e,22500)]; 
                for key,(pa,pq,_) in prev.items():
                    if key[0] not in K: continue
                    x=mid[:,K.index(key[0]),0 if key[1]=='CE' else 1]; seg=x[c*900:e+1]
                    if not np.isfinite(seg).any(): continue
                    ln=pa if mode=='prevline' else (pa+np.nanmean(x[:e+1])*min(1.5,(e/22500)*1.5))/(1+min(1.5,(e/22500)*1.5))
                    if np.nanmin(seg)>ln: st[key]=1
                    elif np.nanmax(seg)<ln: st[key]=0
                ser.append(dict(st))
            sw[mode]=(ser,{k:v[2] for k,v in prev.items()})
    def sidew(i,side):
        o=[]
        for mode,(ser,first) in sw.items():
            c=(i+1)//900-1; st=ser[c] if c>=0 else first; F=fwd[i]
            kc=int(np.floor(F/50)*50-100); kp=int(np.ceil(F/50)*50+100)
            near=lambda k,rr:(k,rr) if (k,rr) in st else min([q for q in st if q[1]==rr],key=lambda q:abs(q[0]-k))
            cs,ps=st[near(kc,'CE')],st[near(kp,'PE')]
            o.append({'clear':1,'away':-1,'unsettled':0}[sidewatch.verdict(ps,cs) if side=='CE' else sidewatch.verdict(cs,ps)])
        return o
    T={}
    for l in open(R+f'data/evidence/{d}.jsonl',encoding='utf8'):
        if '"trade":null' in l[:1500]: continue
        r=json.loads(l)
        if r.get('trade'): T.setdefault((r['trade'][0],r['trade'][1],r['trade'][3]),[]).append(r)
    for (key,tin,src),rs in T.items():
        side=key[-2:]; k=key.split('|')[3]; f=fc.get(f'{k}|{side}',[]); ft=[q[0] for q in f]; rows=[]; amb=0
        for r in rs:
            at=r['at']; i=int(at-t0); x={}
            nn,c=r['reading'][:2]; x['evidence']=float(np.clip(nn/c,-1,1)) if c>=25 else None
            s=sidenow.read(i,fwd,band,memo); x['sidenow']=0 if not s['side'] else (1 if s['side']==side else -1)*min(4,abs(s['score']))/4
            x['conditions']=conditions.read(i,lv,side,cm)['score']/5
            j=bisect.bisect_right(ft,at)-1; x['forecast']=float(np.clip(f[j][1]/.25,-1,1)) if j>=0 and at-ft[j]<=20 else None
            ag=di=0
            if at-tin>10:
                for bk,tr in books.items():
                    if bk==src: continue
                    v=agree._view_hist(tr,at)
                    if v==side: ag+=1
                    elif v: di+=1
            x['books']=(ag-di)/(ag+di) if ag+di else None
            x['desks']=0 if at-tin>10 else None
            q=bisect.bisect_right(MT,at)-1; m=M[q] if q>=0 and at-MT[q]<90 else None
            x['premium']=x['lab']=x['sidewatch']=None
            if m:
                x['sidewatch']={'clear':1,'away':-1,'unsettled':0}.get((m['watch'] or {}).get(side))
                p=m['premium']; own,opp=(p[side]>0,p['PE' if side=='CE' else 'CE']>0) if p else (0,0)
                x['premium']=None if not own and not opp else 0 if own==opp else .5 if own else -.5
                w=re.search(r'(no lean|(slight|clear) lean (up|down))',m['lab'] or '',re.I)
                if w: x['lab']=0 if not w[2] else (1 if (w[3].lower()=='up')==(side=='CE') else -1)*(1 if w[2].lower()=='clear' else .5)
            elif sw:
                o=sidew(i,side); x['sidewatch']=o[0]; amb+=o[0]!=o[1]
            rows.append([round(at-tin,2),at,x])
        chk.append(f'{d} {k} {side} {src}: {len(rows)} seconds, side-watch ambiguous {amb}')
        out[f'{d} {k}{side} {src}']=rows
if __name__=='__main__':
    out,chk={},[]
    for d in('2026-12-23','2026-12-24'): day(d,out,chk)
    json.dump(out,open(W+'x.json','w'),separators=(',',':')); open(W+'build.txt','w').write('\n'.join(chk)); print('\n'.join(chk))
