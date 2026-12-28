"""(1) Would an exact-strike forecast exist if the engine also published the near rows it already computes?
(2) premium flags: is the flagged option the contract on the screen? (24 Dec only: 23 Dec's file is overwritten.)"""
import json,collections,bisect
R='D:/ApexOptions/data/'
for day in ('2026-12-23','2026-12-24'):
    led=collections.defaultdict(dict)
    for l in open(R+f'paper/forecasts_{day}.jsonl',encoding='utf8'):
        d=json.loads(l)
        if d.get('role')!='sample': continue
        k,rr=d['instrument'].split('|'); led[int(d['feature_cutoff_t'])][(int(float(k)),rr)]=(d.get('extra') or {}).get('tag') or 'near'
    T=sorted(led); c=collections.defaultdict(collections.Counter); secs=set(); hs=collections.Counter()
    ev=[]
    if day=='2026-12-24':
        ev=json.load(open('D:/ApexOptions/apex/static/live/premium_hold.json',encoding='utf8'))['events']
    m=lambda t:int(t[:2])*60+int(t[3:5])
    pr=collections.defaultdict(collections.Counter)
    import datetime
    for l in open(R+f'evidence/{day}.jsonl',encoding='utf8'):
        d=json.loads(l)
        if d.get('halted') or int(d['at']) in secs: continue
        secs.add(int(d['at'])); h='held' if d.get('trade') else 'flat'; k,rr,_=d['contract']
        i=bisect.bisect_right(T,d['at'])-1
        if i<0 or d['at']-T[i]>35: c[h]['forecaster silent']+=1
        else:
            for side in ((rr,) if h=='held' else ('CE','PE')):
                c[h+' '+side][led[T[i]].get((k,side),'no row for this strike')]+=1
        if ev:
            t=datetime.datetime.fromtimestamp(d['at']); mm=t.hour*60+t.minute
            act=[e for e in ev if m(e['start'])<mm<=m(e['last'])+2]
            for side in ((rr,) if h=='held' else ('CE','PE')):
                own=[e for e in act if e['side']==side]; opp=[e for e in act if e['side']!=side]
                if own and opp: q='both sides (0)'
                elif own: q='own side, SAME strike' if any(e['strike']==k for e in own) else 'own side, OTHER strike'
                elif opp: q='other side only (-50)'
                else: q='nothing'
                pr[h+' '+side][q]+=1
    print(day); [print('  forecast',a,dict(b)) for a,b in c.items()]; [print('  premium',a,dict(b)) for a,b in pr.items()]
