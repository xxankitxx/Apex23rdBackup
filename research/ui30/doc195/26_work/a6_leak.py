"""Is the 30-second reading on the earlier sessions clean? The agent drew a line from the minute's open to its CLOSE. Here: only the open of the
minute that begins 20 to 40 s after the purchase (a price really printed about then), against the same trades with the agent's line."""
from c import *
import csv,json,sqlite3,sys,time; sys.path.insert(0,'D:/ApexOptions')
from apex.engine import summit_odds as SO
t0=time.time(); tbl=SO.load(); own=SO.load_pair(); H='D:/ApexOptions/research/ui30/doc195/'
R=list(csv.DictReader(open(H+'03_work/hist_marks.csv')))
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
raw={}
for l in open('D:/ApexOptions/research/live23dec/M/out2/hist.jsonl',encoding='utf-8'):
    x=json.loads(l)
    if 'skip' in x or x['day']>'2026-10-16': continue
    for b in ('apex_edge','spot_orb45'):
        for t in x[b+':path']: raw[x['day'],b,t['i']+1,t['o']]=(x['exp'],t['K'],t['rr'])
out=[]
for r in R:
    i=int(r['i']); nxt=(i//60+1)*60; gap=nxt-i
    if not 20<=gap<=40 or int(r['o'])-i<max(30,gap): continue
    e,K,rr=raw[r['day'],r['book'],i,int(r['o'])]; m=nxt//60; ts=f"{r['day']} {(555+m)//60:02d}:{(555+m)%60:02d}"
    q=con.execute("select o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(e,K,'call' if rr=='CE' else 'put',ts,ts+':59')).fetchone()
    if q is None or r['v30']=='': continue
    ent=float(r['e']); out.append((r['day'],r['book'],float(r['net'])>0,bool(int(r['zero'])),float(r['v30'])+.30,100*(q[0]/ent-1)-.51+.30,gap))
print(len(out),'trades whose next minute begins 20 to 40 s after the purchase',round(time.time()-t0,1),'s')
def band(b,g,z): return own['bands'][min(4,int(round(100*SO.predict(tbl['weights'],b,60,g,z),1)/20))]['happened']
def show(name,X):          # X: day,book,won,zero,gain
    y=np.array([100.*x[2] for x in X]); p=np.array([band(x[1],x[4],x[3]) for x in X]); f=np.array([100*own['books'][x[1]]['won']/own['books'][x[1]]['n'] for x in X]); c=np.full(len(X),p.mean())
    g=((y-f)**2-(y-p)**2)/100; g2=((y-c)**2-(y-p)**2)/100
    print(f'{name}: n {len(X)} won {y.mean():.0f} | page band avg {p.mean():.1f} flat avg {f.mean():.1f} | error band {((y-p)**2).mean()/100:.2f} flat {((y-f)**2).mean()/100:.2f} gain {g.mean():+.2f}',days([(x[0],v) for x,v in zip(X,g)])[1].round(2),'| gain over one constant equal to its own average',round(g2.mean(),2),days([(x[0],v) for x,v in zip(X,g2)])[1].round(2),'| correlation of gain now with won',round(np.corrcoef([x[4] for x in X],y)[0,1],3))
show('earlier, the agent\'s line, all trades',[(r['day'],r['book'],float(r['net'])>0,bool(int(r['zero'])),float(r['v30'])+.30) for r in R if r['v30']!=''])
show('  same trades as below, the agent\'s line',[(a,b,c_,d,e) for a,b,c_,d,e,_,_ in out])
show('  only the price printed then',[(a,b,c_,d,f) for a,b,c_,d,_,f,_ in out])
# the same comparison on real seconds: my 30 s reading against the line drawn through the real minute
P=[t for t in load() if abs(t.near)<=1 and (t.pair or t.acct) and t.book in('apex_edge','spot_orb45','conductor','RAW','c20_9x','edge_gate_trail')]
A=[];B=[]
for t in P:
    if t.to-t.ti<30: continue
    j=np.flatnonzero(t.mt<=30)
    if not len(j) or t.mt[j[-1]]<27: continue
    true=100*(t.bid[t.k[j[-1]]]/t.paid-1); s=int(t.ti)-t.r['base']+30; m=s//60*60; a=m-t.r['s0']
    if a<0 or a+60>len(t.last): continue
    seg=t.last[a:a+60]; seg=seg[seg>0]
    if len(seg)<50: continue
    line=min(max(seg[0]+(seg[-1]-seg[0])*(s%60)/59,seg.min()),seg.max()); spr=100*(t.ask[t.k[j[-1]]]-t.bid[t.k[j[-1]]])/2/t.paid
    bk=t.book if t.pair else 'apex_edge'; A.append((t.day,bk,t.net>0,t.r['expiry']==t.day,true)); B.append((t.day,bk,t.net>0,t.r['expiry']==t.day,100*(line/t.paid-1)-spr))
show('real seconds, true reading',A); show('real seconds, line through the minute',B)
