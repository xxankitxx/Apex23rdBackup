"""Part 1. The counts of section 6.3, from the raw break log and the one-second archive.
own  = my reading of the text: forming range (OR names before 09:30) out, contracts without prices out, same contract at most once per 180 s
       (the text only says 'closely repeated'; 180 s is the spacing its section 6.1 names), quote at most 3 s old at the event and at 60 s / 180 s.
code = its extract in 195N, line for line in effect."""
from hdr import *
import csv
def run(quote_age=3,win=180,mode='code'):
    c=collections.Counter(); rows=[]
    for d in strike_days():
        D=Day(d); ok=(D.age==0)&(D.bid>0)&(D.ask>=D.bid)&(D.bidq>0)&(D.askq>0)&(D.ask<=D.bid*1.05); last={}
        T={k:np.flatnonzero(ok[i]) for k,i in D.ix.items() if '|OPT|' in k}; seen=set()
        for e in breaks(d):
            c['all']+=1; t,k=e['t'],e['key']; i=int(t)-D.base; OR=e['label'].startswith('OR')
            c['OR']+=OR; c['OR early']+=OR and i<1800; s=(t,k,e['level'],e['dir']); c['same']+=s in seen; seen.add(s)
            if OR and i<1800: c['x forming']+=1; continue
            if k not in D.ix: c['x no prices']+=1; continue
            if t-last.get(k,0)<win: c['x close']+=1; continue
            last[k]=t; q=D.ix[k]; TT=T[k]; sg=1 if e['dir']=='UP' else -1; r=[]
            for h in (0,30,60,180):
                j=np.searchsorted(TT,i+h,side='right')-1
                if j<0 or TT[j]<i+h-quote_age: r.append(None); continue
                m=(D.bid[q,TT[j]]+D.ask[q,TT[j]])/2; r.append((sg*100*(m/e['level']-1),sg*100*(m/e['px']-1),int(TT[j]-i)))
            rows.append((d,k,round(t,3),e['label'],e['level'],e['dir'],e['px'],r))
    return c,rows
c,rows=run()
print(dict(c)); print('kept',len(rows))
for need0 in (0,1):
    for h,n in ((2,60),(3,180)):
        x=[r[7] for r in rows if r[7][h] is not None and (r[7][0] is not None or not need0)]
        b=sum(v[h][0]>0 for v in x); f=sum(v[h][1]>0 for v in x)
        print('need event quote' if need0 else 'end quote only',n,'s: n',len(x),'beyond line',b,round(100*b/len(x),1),'further than print',f,round(100*f/len(x),1),'median from print',round(float(np.median([v[h][1] for v in x])),3),'mean',round(float(np.mean([v[h][1] for v in x])),3))
# against its own table 195F
own=[(r[0],r[1],r[4],r[5],r[6]) for r in rows]
with open(R+'docs/195F_RECORDED_BREAKS_25DEC.csv',encoding='utf-8-sig') as f: F=list(csv.DictReader(f))
his=[(r['session'],r['key'],float(r['level']),r['direction'],float(r['event_print'])) for r in F]
print('195F rows',len(F),'same rows in the same order',own==his)
dif=0
for a,b in zip(rows,F):
    for h,n in ((0,0),(1,30),(2,60),(3,180)):
        for g,w in ((0,'signed_level'),(1,'signed_print')):
            v=b[w+str(n)]; u=a[7][h]
            if (u is None)!=(v==''): dif+=1
            elif u is not None and abs(u[g]-float(v))>2e-5: dif+=1
print('cells that differ',dif)
import pickle; pickle.dump(rows,open(W+'b1_rows.pkl','wb'))
