# 20 random rows of 194A against the daily export csv; and every cited file:line exists
import re,csv,random,glob,collections
R='D:/ApexOptions/'
A=open(R+'docs/194A_ACCOUNT_TRADE_BY_TRADE_25DEC.md',encoding='utf8').read().split('\n')
day=None;rows=[]
for l in A:
    m=re.match(r'## (2026-\d\d-\d\d)(.*)',l)
    if m: day=m[1];rest=m[2]
    m=re.match(r'\| (\d+) · (\d\d:\d\d:\d\d)–(\d\d:\d\d:\d\d) \| ([\d,]+) (CE|PE) × ([\d,]+) .*?\| ([\d.,]+) → ([\d.,]+) · \*\*([-\d.,]+)',l)
    if m: rows.append((day,int(m[1]),m[2],m[3],int(m[4].replace(',','')),m[5],int(m[6].replace(',','')),*[float(m[i].replace(',','')) for i in(7,8,9)]))
print('rows parsed',len(rows),collections.Counter(r[0] for r in rows).most_common(3))
random.seed(194);ok=0;bad=[];chk=0
for r in random.sample(rows,20):
    try: T=list(csv.DictReader(open(R+f'data/paper/trades_{r[0]}.csv',encoding='utf-8-sig')))
    except FileNotFoundError: print('candidate day',r);continue
    t=T[r[1]-1];chk+=1
    p=float(t.get('fill_entry') or 0) or float(t['entry']);s=float(t.get('fill_exit') or 0) or float(t['exit'])
    res=float(t.get('net_rs') or t['pnl_rs']) if t.get('fill_entry') else float(t['pnl_rs'])
    good=t['time_in']==r[2] and t['time_out']==r[3] and float(t['strike'])==r[4] and t['rr']==r[5] and int(float(t['qty']))==r[6] and abs(p-r[7])<.006 and abs(s-r[8])<.006 and abs(res-r[9])<.02
    ok+=good
    if not good: bad.append((r,p,s,res,t['time_in'],t['qty']))
print('194A random rows ok',ok,'of',chk,bad)
D=open(R+'docs/194_LIVE_UI_SCORES_AND_TRADE_FORENSICS_25DEC.md',encoding='utf8').read()
files={}
for p in glob.glob(R+'apex/**/*.*',recursive=True):
    files.setdefault(p.replace('\\','/').split('/')[-1],[]).append(p)
n=0
for f,rng in re.findall(r'`(?:apex/(?:static/|engine/)?)?([\w-]+\.(?:js|cjs|py|css|html)):([\d–,]+)`',D):
    n+=1
    hi=max(int(x) for x in re.split('[–,]',rng) if x)
    P=files.get(f) or []
    if not P or hi>max(len(open(p,encoding='utf8').readlines()) for p in P): print('BAD CITE',f,rng)
print('citations',n)
