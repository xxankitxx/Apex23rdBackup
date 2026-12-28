import json,glob,os,pandas as pd,sys
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); 
rows=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/events_2026-??-??.jsonl')):
    d=os.path.basename(p)[7:17]; st=None
    for l in open(p,encoding='utf-8'):
        if 'index' not in l: continue
        try: e=json.loads(l)
        except Exception: continue
        if 'not trusted' in e.get('x',''): st=(e['t'],e['x'],e.get('mkt_t'))
        elif 'trusted again' in e.get('x','') and st: rows.append((d,st[0],e['t'],e.get('mkt_t',0) and st[2] and round(e['mkt_t']-st[2],1),st[1][25:110])); st=None
    if st: rows.append((d,st[0],None,None,st[1][25:110]))
w=pd.DataFrame(rows,columns='day a b secs why'.split()); w.to_pickle('dis.pkl')
i=w[(w.a>='09:15:00')&(w.a<'15:00:00')]; print(len(w),'spells;',len(i),'began 09:15-15:00 on',i.day.nunique(),'days'); print(i.to_string())
print(w[w.a>='15:00:00'].groupby('day').agg(first=('a','min'),n=('a','size')).to_string())
