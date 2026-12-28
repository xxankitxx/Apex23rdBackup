"""A SECOND set of 40 random rows (seed 2512, fixed before looking) against the ledger file itself, the day's own export file and my own reading of the quotes."""
import hdr, json, csv, random, re, math, numpy as np
R=json.load(open('page_rows.json',encoding='utf-8')); G=list(csv.DictReader(open('D:/ApexOptions/docs/195G_ACCOUNT_FILLS_25DEC.csv',encoding='utf-8-sig')))
num=lambda s:float(s.replace('−','-').replace('+','').replace(',','').replace('%','').replace('₹','')) if s not in('—','',None) else None
random.seed(2512); S=sorted(random.sample(range(len(R)),40)); dec=json.JSONDecoder(); cache={}; bad=[]; n=0; books={}
def rec(day,t_in,book):
    if cache.get('day')!=day: cache.update(day=day,raw=open(f'D:/ApexOptions/data/paper/{day}.json','rb').read())
    raw=cache['raw']; a0=raw.find(b'"'+book.encode()+b'": {"name": "'+book.encode()+b'"'); assert a0>=0,(day,book); a1=raw.find(b'": {"name": "',a0+len(book)+20); a1=len(raw) if a1<0 else a1
    pat=b'"t_in": '+t_in.encode(); out=[]; p=raw.find(pat,a0,a1)
    while p>=0:
        a=raw.rfind(b'{"key": "NIFTY|',0,p); t,_=dec.raw_decode(raw[a:a+400000].decode('utf-8','replace'))
        if repr(t.get('t_in'))==t_in: out.append(t)
        p=raw.find(pat,p+10,a1)
    return out
def fee(v,q,d,buy): return 1.18*(20*-(-q//(3510 if d<'2026-11-02' else 1755))+.0003563*v)+v*(.00003 if buy else .0015)
def same(what,a,b,tol=.0051):
    global n; n+=1
    ok=(a is None and b is None) or (a is not None and b is not None and (abs(a-b)<=tol if isinstance(a,(int,float)) and isinstance(b,(int,float)) else a==b))
    if not ok: bad.append((r['day'],r['time'],what,a,b))
z=None
for i in S:
    r=R[i]; g=next(x for x in G if x['session']==r['day'] and x['time_in']==r['time'] and x['key']==r['key'] and abs(float(x['paid_per_unit'])-num(r['ps'].split('→')[0]))<.006)
    c=rec(r['day'],g['t_in'],g['book']); assert c,(r['day'],r['time'],'not in the ledger')
    books.setdefault(r['book'],0); books[r['book']]+=1
    paid,sold=[num(x.strip()) for x in r['ps'].split('→')]; paper=r['basis']=='paper net'
    t=next((x for x in c if int(x['qty'])==r['qty'] and (not paper or x.get('true_fill')) ),c[0])
    p=t.get('fill_entry') if paper else t['entry']; s=t.get('fill_exit') if paper else t['exit']; q=int(t['qty'])
    same('option',r['opt'],f"{int(t['strike'])} {t['rr']}"); same('units',r['qty'],q); same('time in',r['time'],t['time_in']); same('time out',r['tout'],t['time_out']); same('reason',r['reason'],t['reason'])
    same('paid',paid,round(p,2)); same('sold',sold,round(s,2)); out=t['net_rs'] if paper else (s-p)*q-fee(p*q,q,r['day'],True)-fee(s*q,q,r['day'],False); same('outcome',num(r['out']),round(out,2),.011)
    same('book',r['book'],t.get('src') or g['book']); sr=t.get('sr_in') or {}
    for nm,k in(('sup','sup'),('res','res')):
        v=(sr.get(k) or [[None,None]])[0]; same('level '+nm,num(r[nm]),None if v[0] is None else round(float(v[0]),2)); same('level name '+nm,(r[nm+'n'] or '').replace('—','').lower(),(str(v[1]) if v[1] else '').lower())
    e=[x for x in csv.DictReader(open(f"D:/ApexOptions/data/paper/trades_{r['day']}.csv",encoding='utf-8-sig')) if x['time_in']==r['time']] if r['source']=='Export' else None
    if e is not None: same('in the day\'s own export file',True,any(float(x['strike'])==t['strike'] and x['rr']==t['rr'] and abs(float(x['entry'])-t['entry'])<.006 and abs(float(x['exit'])-t['exit'])<.006 for x in e))
    # quotes: my own reading
    if z is None or z[0]!=r['day']:
        f=np.load(f"D:/ApexOptions/research/books25dec/px/{r['day']}.npz",allow_pickle=False); z=(r['day'],[str(k) for k in f['keys']],f['a'],f['age'],int(f['base']))
    k=z[1].index(r['key']); m=np.round(z[2][k].astype(float),2); ti=t['t_in']; to=t.get('t_out') or ti+t['hold_s']; a,b=int(ti)-z[4],int(to)-z[4]; x=np.arange(a+1,b); m=m[a+1:b]; ag=z[3][k][a+1:b]
    with np.errstate(invalid='ignore'): e1=(ag==0)&(m[:,1]>0)&(m[:,3]>=m[:,1])&(m[:,2]>0)&(m[:,4]>0)&(m[:,3]<=1.05*m[:,1])
    x,m=x[e1],m[e1]; w=x+z[4]+1-ti
    if len(x):
        net=(m[:,1]-p)*q-fee(p*q,q,r['day'],True)-np.array([fee(v*q,q,r['day'],False) for v in m[:,1]]); same('first mark',num(r['first']),round(net[0],2),.011); same('best bid move',num(r['best']),round((m[:,1].max()/p-1)*100,2),.011); fu=m[:,2]>=q
        for h in(15,30,60,120,300):
            y=[v for v,u,ok in zip(net,w,fu) if ok and h-3<=u<=h] if to-ti>=h else []; same(f'sale at {h} s',num(r['steps'][str(h)]),round(y[-1],2) if y else None,.011)
        cnt=re.search(r'Counts (\d+) of (\d+) qualified',r['fulltxt']); same('full-size seconds',(int(cnt.group(1)),int(cnt.group(2))),(int(fu.sum()),len(x)))
        lo=re.search(r'Size-matched low (\S+) · high (\S+?)\. Counts',r['fulltxt']); same('full-size low',num(lo.group(1)),round(net[fu].min(),2) if fu.any() else None,.011); same('full-size high',num(lo.group(2)),round(net[fu].max(),2) if fu.any() else None,.011)
        ak=re.search(r'Lowest size-matched ask ₹([\d.,]+)\.',r['fulltxt']); sz=(w<=60)&(m[:,4]>=q); same('lowest ask in 60 s',num(ak.group(1)) if ak else None,round(m[sz,3].min(),2) if sz.any() else None)
        cr=re.search(r'ask below support at (\S+) · bid above resistance at (\S+?)\. Elapsed',r['fulltxt'])
        def el(v): return None if v is None or not len(v) else f'{int(v[0]//60)}:{int(v[0]%60):02d}'
        same('ask below support',None if cr.group(1)=='—' else cr.group(1),el(w[m[:,3]<num(r['sup'])]) if num(r['sup']) else None); same('bid above resistance',None if cr.group(2)=='—' else cr.group(2),el(w[m[:,1]>num(r['res'])]) if num(r['res']) else None)
print('rows checked',len(S),'on',len({R[i]['day'] for i in S}),'days; values compared',n,'; differences',len(bad))
for b in bad: print('  ',b)
print('books in the sample',books); print('sample',[(R[i]['day'][5:],R[i]['time']) for i in S])
