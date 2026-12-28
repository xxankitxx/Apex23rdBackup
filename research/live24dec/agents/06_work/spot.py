"""Stream today's two tapes once: 1-Hz Nifty spot all day, and the prints of the held options from 12:50:33 to 13:30. Read-only."""
import gzip,json,pickle,os
H=os.path.dirname(os.path.abspath(__file__)); T='D:/ApexOptions/data/ticks/2026-12-24'
want={'NIFTY|OPT|2026-12-29|25350|CE','NIFTY|OPT|2026-12-29|25400|CE','NIFTY|OPT|2026-12-29|25400|PE'}
def rd(f):
    try:
        yield from f
    except EOFError: print('tape has no proper end (power cut)')
spot={};first={};pr=[];tok={};reg={}
for part in('.jsonl.gz','.p2.jsonl.gz'):
    with gzip.open(T+part,'rt') as f:
        for l in rd(f):
            if l.startswith('{"k":"reg"'):
                for r in json.loads(l)['d']: tok[r['token']]=r['key']; reg[r['key']]=r
                continue
            if not l.startswith('{"k":"p"'): continue
            i=l.find('"d":["')+6; tk=l[i:l.find('"',i)]
            if tk=='4.1!NIFTY 50':
                d=json.loads(l); spot[int(d['t']/1e9)]=(d['d'][2],d['d'][3],d['d'][4])
            elif part[1]=='p':
                k=tok.get(tk)
                if k and k not in first: first[k]=json.loads(l)['t']/1e9
                if k in want:
                    d=json.loads(l); t=d['t']/1e9
                    if t<1798099260: pr.append((t,k,d['d'][2]))
                elif not want and 0: pass
pickle.dump((spot,first,pr),open(H+'/spot.pkl','wb')); print(len(spot),len(first),len(pr))
