"""Would the same fill have passed the after-the-trigger print test with a right clock? err=laptop slow seconds."""
import json,math,collections
P='D:/ApexOptions/data/paper/'
d=json.load(open(P+'2026-12-24.json',encoding='utf8')); BACK=1798096833.; ERR=1.865
c=collections.Counter(); ex=[]
for n,b in d.items():
    if not isinstance(b,dict): continue
    for t in b.get('trades') or []:
        for kind,tt,fi,ag in(('in',t.get('trigger_t'),t['t_in'],t.get('trade_age_in')),('out',t.get('exit_trigger_t'),t['t_out'],t.get('trade_age_out'))):
            if tt is None or ag is None: continue
            s=fi-ag; w='after' if fi>=BACK else 'before'
            e=ERR if w=='after' else 0
            c[w,kind,'n']+=1
            if s+0.01<math.floor(tt+e): c[w,kind,'print older than true trigger second']+=1; w=='after' and ex.append((n,kind,round(tt+e-s,2),t['ret_pct']))
            if s>fi+0: c[w,kind,'stamp ahead of laptop']+=1
            c[w,kind,'max ahead']=max(c[w,kind,'max ahead'],round(s-fi,2))
for k in sorted(c): print(k,c[k])
print(len({e[0] for e in ex}),ex[:12])
import glob,os
print('ACCOUNTS: entries after 12:50')
for f in sorted(glob.glob(P+'conductor*_2026-12-24.jsonl')):
    a=0;o=0;late=[]
    for ln in open(f,encoding='utf8'):
        r=json.loads(ln); t=r.get('t_in') or 0
        if 't_out' not in r or not r.get('t_out'): continue
        a+=1
        if t>=BACK: o+=1; late.append((r.get('time_in'),r.get('time_out'),r.get('book')))
    print(os.path.basename(f)[:-17],'closed rows',a,'after',o,late[:4])
