"""Each second: is the newest print stamped ahead of the laptop clock (then trade_age() returns None)?"""
import gzip,re,sys,json
from collections import defaultdict
f=sys.argv[1]; rx=re.compile(rb'"t":(\d+),"d":\["(4\.1![^"]+)".*,(\d{10}),[\d.]+\]')
names={}; last={}; sec=None
b=defaultdict(lambda: defaultdict(int)); lags=defaultdict(list)
def tick(s):
    now=s+.5; ist=(s+19800)%86400
    if not 33300<=ist<55800: return
    k=ist//1800
    for tok,nm in names.items():
        v=last.get(tok)
        if not v: continue
        r,l=v; g=nm if nm in('FUT','SPOT') else nm[:3]
        c=b[k]; c[g+'_n']+=1
        if l>now: c[g+'_ahead']+=1
        elif now-l<=5: c[g+'_ok']+=1
        else: c[g+'_old']+=1
        if nm=='SPOT': lags[k].append(r-l)
with gzip.open(f,'rb') as h:
    try:
        for line in h:
            if line.startswith(b'{"k":"reg"'):
                names={}
                for it in json.loads(line)['d']:
                    key=it['key']
                    if key=='NIFTY|FUT': names[it['token'].encode()]='FUT'
                    elif key=='NIFTY|SPOT': names[it['token'].encode()]='SPOT'
                    elif it['kind'] in('eq','heavy','stock'): names[it['token'].encode()]='EQ_'+key
                    elif it.get('hero'): names[it['token'].encode()]='OPT'+key
                continue
            m=rx.search(line)
            if not m: continue
            t=int(m[1])/1e9; s=int(t)
            if sec is None: sec=s
            while sec<s:
                tick(sec); sec+=1
            last[m[2]]=(t,int(m[3]))
    except EOFError: print('truncated end')
for k in sorted(b):
    c=b[k]; L=sorted(lags[k]); q=lambda p:round(L[int(p*(len(L)-1))],2)
    o=' '.join(f"{g}: ahead {100*c[g+'_ahead']/c[g+'_n']:.0f}% usable {100*c[g+'_ok']/c[g+'_n']:.0f}%" for g in('FUT','EQ_','OPT') if c[g+'_n'])
    print(f"{k//2:02d}:{30*(k%2):02d} index lag min {q(0)} median {q(.5)} max {q(1)} below -1: {100*sum(x<-1 for x in L)/len(L):.0f}% below -5: {sum(x<-5 for x in L)} | {o}")
