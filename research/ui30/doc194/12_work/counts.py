import json,glob,csv,re,os
from collections import Counter
tot=Counter();files=0;flag=0;mis=0;gap=stale=0;bases=Counter()
for f in sorted(glob.glob('data/paper/20??-??-??.json')):
    files+=1
    d=json.load(open(f,encoding='utf-8'))
    bk=d.get('books') or d
    if files==1: print(list(d)[:15])
    for n,b in bk.items():
        if not isinstance(b,dict): continue
        for t in b.get('trades') or []:
            tot['n']+=1
            if t.get('true_fill'):
                flag+=1; x=t.get('net_rs')
                bases[(t.get('fill_in'),t.get('fill_out'))]+=1
                try:
                    if abs((t['fill_exit']-t['fill_entry'])*t['qty']-t['fees_rs']-x)>.02: mis+=1
                except Exception: tot['err']+=1
            else: x=t.get('pnl_rs')
            tot['w' if (x or 0)>0 else 'l' if (x or 0)<0 else 'f']+=1
            gap+=bool(t.get('gap')); stale+=bool(t.get('stale_exit'))
    del d
print('ledgers',files,dict(tot),'fill',flag,'mis',mis,'gap',gap,'stale',stale); print(bases.most_common())
c=Counter();money=0;fees={};empty=0;n=0;zero=0
for f in sorted(glob.glob('data/paper/trades_*.csv')):
    r=list(csv.DictReader(open(f,encoding='utf-8-sig'))); n+=1; empty+=not r
    day=f[-14:-4]
    key='net_rs' if day>='2026-12-23' else 'pnl_rs'
    g='old' if day<'2026-12-23' else day
    for t in r:
        x=float(t[key]); c[g,'n']+=1; c[g,'w' if x>0 else 'l' if x<0 else 'f']+=1; c[g,'rs']+=x
        if g!='old': c[g,'fees']+=float(t['fees_rs'])
print('exports',n,'empty',empty,dict(c))
