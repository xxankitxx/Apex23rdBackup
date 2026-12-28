import pandas as pd,re
v=pd.read_csv('research/shadow30/verdicts.csv'); s=pd.read_csv('research/shadow30/books.csv'); d=v.merge(s,on='book')
A=set("sl wp60 d1 fd fo xs rt v1 candidate g1 g2 g3 g4 f1 f2 f3 f4 f5 f6 ts alt f7 f8 nd rg cy p1 fl c9s cxe alpha s17".split()); A={'conductor_'+x for x in A}
def fin(r):
    b=r.book
    if b in('conductor_pf','conductor_p4'): return 'Keep (checker: one live day only)'
    if b=='p02_clock': return 'Keep (checker: twin of p05_adaptive)'
    if b=='c20_9s': return 'Keep (its old-move rule is being counted)'
    if b=='fx_c20_9y': return 'Keep (pause fixed 24 Dec; its new idea broke)'
    if b=='m2.0_s0.5_novol': return 'Keep (trend rule counted in futures_only)'
    if b=='random_entry': return 'Keep until a fair yardstick is built'
    if b=='futures_only': return 'Fix later (not while the trend lead is counted)'
    if b=='p05_adaptive': return 'Fixed 24 Dec, judge from 28 Dec'
    if b=='straddle_spike': return 'Fix (no profit expected)'
    if r.verdict=='RETIRE': return 'Retire: safe now' if b in A else 'Retire: only with other changes'
    return {'KEEP':'Keep','TOO FEW':'Too few trades'}[r.verdict]
d['final']=d.apply(fin,axis=1); g=d.final.str.split(r'[ :(]').str[0]
n=lambda t:int(d.final.str.startswith(t).sum())
cnt=dict(a=n('Retire: safe'),b=n('Retire: only'),keep=n('Keep'),few=n('Too few'),fix=n('Fix')); assert sum(cnt.values())==171 and cnt['a']==32 and cnt['b']==65,cnt
print(cnt)
num=lambda x,f:'-' if pd.isna(x) else format(x,f)
rows=[]
for a,q in d.groupby('agent',sort=True):
    for r in q.itertuples():
        rows.append(f"| {r.book} | {num(r.lost,'.0f')} of {r.trades} | {num(r.losing_days,'.0f')} of {num(r.days,'.0f')} | {num(r.avg,'+.2f')} | {num(r.avg_without_best2,'+.2f')} | {str(r.main_cause).replace('|','/').strip()} | {r.final} |")
body=open('research/shadow30/body.md',encoding='utf8').read()
for k,x in cnt.items(): body=body.replace('{'+k+'}',str(x))
assert '{' not in body
open('docs/192_IMPROVING_THE_SHADOW_BOOKS_25DEC.md','w',encoding='utf8').write(body+"\n| Book | Lost trades | Losing days | Average trade % | Without best two % | Main cause of its losses | Decision |\n|-|-|-|-|-|-|-|\n"+"\n".join(rows)+"\n")
