import pandas as pd, sys
d=pd.read_csv('research/loss30/agents/30_work/all_books.csv'); assert len(d)==171 and d.book.nunique()==171
n=lambda x,f='.0f':'-' if pd.isna(x) else format(float(x),f)
t=lambda s,k:'-' if pd.isna(s) else (lambda q:q if len(q)<=k else q[:k].rsplit(' ',1)[0]+' ...')(str(s).replace('|','/').replace('\n',' ').strip())
rows=[]
for r in d.sort_values(['agent','trades'],ascending=[True,False]).itertuples():
    v=r.verdict if r.checker_verdict=='as verdict' else r.checker_verdict
    if r.trades==0: rows.append(f'| {r.book} | no trade | - | - | - | - | - | {t(v,90)} |'); continue
    rows.append(f"| {r.book} | {n(r.lost)} of {n(r.trades)} | {n(r.straight)} | {n(r.gave_back)} | {n(r.dear_lost)} of {n(r.dear)} | {n(r.avg,'+.2f')} | {t(r.main_reason_lost,170)} | {t(v,110)} |")
b=open('research/loss30/body.md',encoding='utf8').read(); L=open('research/loss30/luck.md',encoding='utf8').read().strip() if len(sys.argv)<2 else 'DRAFT'
open('docs/193_WHY_EVERY_TRADE_LOST_25DEC.md','w',encoding='utf8',newline='\n').write(b.replace('@LUCK@',L)+"\n| Book | Lost | Straight | Gave back | Dear ones lost | Average trade % | Main reason | Decision |\n|-|-|-|-|-|-|-|-|\n"+'\n'.join(rows)+'\n'); print(len(rows))
