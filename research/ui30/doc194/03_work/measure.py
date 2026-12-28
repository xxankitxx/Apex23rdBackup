"""How often the flat call would have used another strike's forecast. Reads recorded files only."""
import json,collections,bisect
R='D:/ApexOptions/data/'
for day in ('2026-12-23','2026-12-24'):
    ex=collections.defaultdict(list)   # side -> [(t,strike,x)] from the forecast ledger
    near=collections.defaultdict(set)
    for l in open(R+f'paper/forecasts_{day}.jsonl',encoding='utf8'):
        d=json.loads(l)
        if d.get('role')!='sample': continue
        k,rr=d['instrument'].split('|'); t=round(d['issued_t']); near[t].add((int(float(k)),rr))
        if (d.get('extra') or {}).get('tag')=='exe':
            f=d['forecast']; x=max(-1,min(1,(f['pT']['300']-f['pA']['300'])/.25))
            ex[rr].append((d['issued_t'],int(float(k)),x))
        else: ex['n'+rr].append((d['issued_t'],int(float(k)),(f:=d['forecast'])and max(-1,min(1,(f['pT']['300']-f['pA']['300'])/.25))))
    st=collections.defaultdict(collections.Counter); peers=collections.Counter(); gaps=collections.Counter(); secs=set(); dx=[]; big=collections.Counter()
    T={k:[a[0] for a in v] for k,v in ex.items()}
    pol=collections.Counter()
    for l in open(R+f'evidence/{day}.jsonl',encoding='utf8'):
        d=json.loads(l)
        if d.get('halted'): continue
        s=int(d['at'])
        if s in secs: continue
        secs.add(s)
        held='held' if d.get('trade') else 'flat'
        p=d.get('peers')
        if d.get('trade'): peers[json.dumps([p.get('state'),p.get('src'),[r['book'] for r in p.get('rows') or []]] if p else None)]+=1
        k,rr,_=d['contract']
        i=bisect.bisect_right(T.get(rr,[]),d['at'])-1
        if i<0 or d['at']-T[rr][i]>35: st[held]['no exe row']+=1; continue
        e=ex[rr][i]
        same=e[1]==k; st[held]['same strike' if same else 'OTHER strike']+=1
        if held=='flat' and not same:
            gaps[(rr,e[1]-k)]+=1
            # the true forecast of the shown strike if the ledger has it at the same instant
            j=bisect.bisect_left(T.get('n'+rr,[]),e[0]-1)
            while j<len(T.get('n'+rr,[])) and T['n'+rr][j]<=e[0]+1:
                if ex['n'+rr][j][1]==k:
                    a,b=e[2],ex['n'+rr][j][2]; dx.append(abs(a-b)); big['opposite sign' if a*b<0 else 'same sign']+=1; break
                j+=1
    print(day,{k:dict(v) for k,v in st.items()},'gaps',gaps.most_common(8))
    if dx: dx.sort(); print(' true row available',len(dx),'median abs diff',round(dx[len(dx)//2],2),'max',round(dx[-1],2),dict(big))
    print(' peers held',peers.most_common(8))
