import json, collections, re, sys
R=json.load(open('page_rows.json',encoding='utf-8'))
N={'apex_edge':'Pullback','spot_orb45':'Opening range','ts_c20_9y':'Leader','noise_brk':'Breakout'}
for w in ('pullback','breakout','pe','ce','win','lost','time','stop'):
    h=[r for r in R if w in r['fulltxt'].lower()]; c=collections.Counter(r['book'] for r in h); 
    ctx=collections.Counter(re.search(r'\S{0,18} ?\S{0,14}'+w+r'\S{0,14}',r['fulltxt'].lower()).group(0) for r in h)
    print(w,len(h),'hits; sides',dict(collections.Counter(r['opt'].split()[1] for r in h)),'won',sum('win' in r['state'] for r in h),'| books',c.most_common(6),'| first place it is found',ctx.most_common(4))
p=[r for r in R if r['book']=='apex_edge']; print('real Pullback trades',len(p),'of them found by typing Pullback',sum('pullback' in r['fulltxt'].lower() for r in p)); b=[r for r in R if r['book']=='noise_brk']; print('real Breakout trades',len(b),'found by typing Breakout',sum('breakout' in r['fulltxt'].lower() for r in b))
print('page text size per row, middle',sorted(len(r['fulltxt']) for r in R)[167])
print('reasons',collections.Counter(re.sub(r'[\d.+\-−]+','#',r['reason']) for r in R).most_common(40))
