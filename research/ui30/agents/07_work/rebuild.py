# Rebuild the call total (version 3 rules) second by second in held trades. Six rows: exact, as recorded. Which side now and three of
# the five conditions: rebuilt from the futures tape with the engine's own functions. The other two conditions, side watch, premium,
# Lab: the minute lines (24 Dec only). Forecast: the 15-second ledger. Books and desks: from the stage marks. Read only.
import json,sys,bisect
import numpy as np
sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
from apex.engine import sidenow, conditions
from apex.engine.council import noise_brk
MINUTE='minute' in sys.argv
W='D:/ApexOptions/research/ui30/agents/07_work/'
def load(day):
    tp=json.load(open(W+f'tape_{day}.json')); import datetime as dt
    t0=int(dt.datetime.fromisoformat(day+'T09:15:00').timestamp())
    def ser(k):
        a=np.full(22500,np.nan); last=np.nan; m={int(x):v[0] for x,v in tp[k].items()}
        for i in range(22500): last=m.get(t0+i,last); a[i]=last
        return a
    fut,bnf,spot=ser('NIFTY|FUT'),ser('BANKNIFTY|FUT'),ser('NIFTY|SPOT')
    try: mins=[json.loads(l) for l in open(f'D:/ApexOptions/data/paper/readings_{day}.jsonl')]
    except OSError: mins=[]
    # the engine's forward is parity-made; the future less its premium that day stands in for it
    prem=np.nanmedian([r['fut']-r['spot'] for r in mins]) if mins else np.nanmedian(fut-spot)
    fc={}
    for l in open(f'D:/ApexOptions/data/paper/forecasts_{day}.jsonl'):
        r=json.loads(l)
        if (r.get('extra') or {}).get('tag') in('held','exe'): fc.setdefault(r['instrument'],[]).append((r['feature_cutoff_t'],r['forecast']['pT']['300']-r['forecast']['pA']['300']))
    return t0,fut,bnf,spot,mins,fc
class L: pass
def run(day):
    t0,fut,bnf,spot,mins,fc=load(day); band=noise_brk.band_for(day)[0]
    mt=[r['ts'] for r in mins]; memo={}; cm={}
    if mins:
        for name,f in(('fut',fut),('spot',spot)):
            mm={}; ok=0;n=0
            for r in mins:
                i=int(r['ts']-t0)
                if 1300<i<11700:
                    s=sidenow.read(i,f,band,mm); n+=1; ok+=s['score']==r['now']['score']
            print(day,'side-now score matches the minute lines using',name,ok,'of',n)
    trades={}
    for l in open(f'D:/ApexOptions/data/evidence/{day}.jsonl'):
        r=json.loads(l)
        if r.get('trade'): trades.setdefault((r['trade'][0],r['trade'][1]),[]).append(r)
    lv=L(); fwd=.3*spot+.7*fut; lv.fwd=fwd; lv.bnf=bnf  # this blend fits the minute lines best (sn.py)
    out={}
    for (key,tin),recs in trades.items():
        side=key[-2:]; strike=key.split('|')[-2]; inst=f'{strike}|{side}'; marks={}
        rows=[]; lab_books=[];desks=[]
        for r in recs:
            for _,st in r.get('stages') or []:
                for x in st.values():
                    if isinstance(x,dict) and x.get('call') and x['at']>=tin: marks[x['at']]=x['call']
        ma=sorted(marks)
        for r in recs:
            at=r['at']; i=int(at-t0); x={}
            n,c=r['reading'][:2]; x['evidence']=max(-1,min(1,n/c)) if c>=25 else None
            sn=sidenow.read(i,fwd,band,memo)
            x['sidenow']=0 if not sn['side'] else (1 if sn['side']==side else -1)*min(4,abs(sn['score']))/4
            k=bisect.bisect_right(mt,at)-1; m=mins[k] if k>=0 and mins and at-mt[k]<90 else None
            cr=conditions.read(i,lv,side,cm); d={q['key']:q['dir'] for q in cr['readings']}
            if m and m.get('held') and m['held'].get('conditions'):
                for kk,v in m['held']['conditions']:
                    if kk in('hw','breadth'): d[kk]=v
            x['conditions']=sum(d.values())/5
            if MINUTE and m:                       # nothing rebuilt: the last minute line stands
                x['sidenow']=(1 if m['now']['side']==side else -1)*min(4,abs(m['now']['score']))/4 if m['now']['side'] else 0
                if m.get('held') and m['held'].get('conditions'): x['conditions']=sum(q[1] for q in m['held']['conditions'])/5
            f=fc.get(inst,[]); j=bisect.bisect_right([q[0] for q in f],at)-1
            x['forecast']=max(-1,min(1,f[j][1]/.25)) if j>=0 and at-f[j][0]<=20 else None
            x['sidewatch']={'clear':1,'away':-1,'unsettled':0}.get((m or {}).get('watch',{}) and m['watch'].get(side)) if m else None
            p=(m or {}).get('premium'); own,opp=(p[side]>0,p['PE' if side=='CE' else 'CE']>0) if p else (0,0)
            x['premium']=None if own==opp and not own else 0 if own==opp else .5 if own else -.5
            # nearest recorded mark
            near=min(ma,key=lambda q:abs(q-at)) if ma else None
            x['books']=marks[near]['x']['books'] if near and at-tin>20 else None
            x['desks']=0 if ma else None
            x['lab']=0 if (m or {}).get('lab') and 'no lean' in m['lab'] else None
            if m and m.get('lab') and 'no lean' not in m['lab']:
                w=m['lab'].lower(); x['lab']=(1 if ('up' in w.split('lean')[1][:8])==(side=='CE') else -1)*(1 if 'clear' in w else .5)
            v=[q for q in x.values() if q is not None]
            rows.append((at-tin,100*sum(v)/len(v) if len(v)>=3 else None,len(v),x))
        out[f'{day} {inst} {recs[0]["trade"][3]}']=rows
        for q in ma:
            b=min(rows,key=lambda z:abs(z[0]+tin-q)); print('  mark',inst,marks[q]['total'],marks[q]['n'],'rebuilt %.1f of %d'%(b[1],b[2]),{k:(marks[q]['x'][k],None if v is None else round(v,2)) for k,v in b[3].items() if marks[q]['x'][k]!=v and (v is None or marks[q]['x'][k] is None or abs(marks[q]['x'][k]-v)>.02)})
    return out
if __name__=='__main__':
    o={}
    for d in('2026-12-24',): o.update(run(d))
    json.dump(o,open(W+('totals_minute.json' if MINUTE else 'totals.json'),'w'))
