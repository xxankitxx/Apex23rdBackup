"""Test for 195_section4_table.patch. With the document's screen ON my count must give the document's own table; with it OFF, the patched table."""
import hdr, sys, re, subprocess, shutil, os, pandas as pd
DOC='D:/ApexOptions/docs/195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md'; B=['apex_edge','spot_orb45','conductor','noise_brk','ts_c20_9y','random_entry']
shutil.copy(DOC,'_t.md')
subprocess.run('patch --binary -s _t.md < 195_section4_table.patch',shell=True,check=True); new=open('_t.md',encoding='utf-8').read(); old=open(DOC,encoding='utf-8').read()
both=open('D:/ApexOptions/research/ui30/doc195/25_work/tree/docs/195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md',encoding='utf-8').read()
if len(sys.argv)>1: new=both
for f in ('_t.md','_t.md.orig','_t.md.rej'):
    if os.path.exists(f): os.remove(f)
D=pd.read_pickle('D:/ApexOptions/research/ui30/doc195/06_work/D.pkl.gz'); D['end']=D.t_out.fillna(D.hold_s); D['hi5']=D.hi.round(5)>=5; ok=bad=0
def same(n,a,b):
    global ok,bad
    if a==b: ok+=1
    else: bad+=1; print('FAILS',n,'text',a,'count',b)
num=lambda s:[int(v.replace(',','')) for v in re.findall(r'\d[\d,]*',s)]
def rows(t,head):
    L=t.splitlines(); i=next(k for k,v in enumerate(L) if v.startswith(head)); return [v.strip('|').split('|') for v in L[i+2:i+8]]
for b,c in zip(B,rows(old,'| Actual saved book | Rows')):
    x=D[(D.book==b)]; y=x[x.ok]; l=y.res<0
    same('document '+b,sum((num(v) for v in c[1:]),[]),[len(x),len(y),int((y.res>0).sum()),int(l.sum()),int((l&(y.best_net<=0)).sum()),int((l&y.hi5).sum())])
for b,c in zip(B,rows(new,'| Book | Trades | Lost')):
    x=D[D.book==b]; y=x[x.st=='seen']; l=y.res<0
    same('patched '+b,sum((num(v) for v in c[1:]),[]),[len(x),int((x.res<0).sum()),int((l&y.hi5).sum()),int(y.hi5.sum()),int((l&(y.best_net<=0)).sum()),x.day.nunique()])
K=['day','key','t_in','t_out','hold_s','paid','sold','qty','basis']; K=[k if k in D else {'paid':'paid_per_unit','sold':'sold_per_unit'}.get(k,k) for k in K]
u=D.drop_duplicates(K); y=u[u.ok]; l=y.res<0; t=next(v for v in old.splitlines() if v.startswith('These are **not matched'))
same('document: distinct, screened, lost, never green, +5 %',[n for n in num(t) if n>1000][1:],[len(u),len(y),int(l.sum()),int((l&(y.best_net<=0)).sum()),int((l&y.hi5).sum())])
u=D.drop_duplicates(['day','key','t_in','end']); y=u[u.st=='seen']; l=y.res<0; t=next(v for v in new.splitlines() if v.startswith('All 46 sessions, every trade'))
same('patched: different trades, seen, lost, never, +5 %',[n for n in num(t) if n>1000][1:],[len(u),len(y),int(l.sum()),int((l&(y.best_net<=0)).sum()),int((l&y.hi5).sum())])
print(ok,'passed',bad,'failed')
