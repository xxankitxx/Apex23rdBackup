exec(open('g1.py').read().split("F=pd.read_pickle('feat.pkl');rows=[]")[0]);import time
X=pd.read_pickle('x.pkl');U=X.sort_values('book',key=lambda s:s!='c20_9y').drop_duplicates('sig');U=U[~U.book.str.startswith('thr')]
o=[]
for r in U.sort_values('t_in').itertuples():
    D=B.day(r.day);k=D.ix.get(B.key(r));s=D.sec(r.t_in);P=mk(D,k,s,float(r.ask),r.rr=='CE',r.dte==0,r.strike,r.iv_in,r.dte)
    if P is None:continue
    a=run2(P);res={n:run2(P,('D',n))[0] for n in(2,3,5,10,20)};b=P['b']/P['e']-1;j=np.argmax(b<=-.15) if (b<=-.15).any() else -1
    o.append(dict(book=r.book,day=r.day,hm=r.hm,k=f"{r.strike:.0f}{r.rr}",ask=r.ask,rec=r.cost,recwhy=r.reason[8:18],old=a[0],why=a[1],stop_s=a[2],under=(int((b[j:j+60]<=-.15).sum()) if j>=0 else 0),next10=(b[j:j+11]*100).round(0).tolist() if j>=0 else 0,**{f'd{n}':v for n,v in res.items()}))
W=pd.DataFrame(o);W['chg']=W.d3-W.old;pd.set_option('display.width',260,'display.max_columns',40,'display.max_colwidth',70)
Y=W[(W.chg.abs()>.01)].sort_values('chg',ascending=False);print(Y[['book','day','hm','k','ask','rec','recwhy','old','why','stop_s','d2','d3','d5','d10','d20','next10']].round(1).iloc[list(range(12))+list(range(-8,0))].to_string())
for nm,g in(('c20_9y',W[W.book=='c20_9y']),('own buys of fx, rx, ts, st15',W[W.book!='c20_9y'])):
    for n in(2,3,5,10,20):
        z=g[f'd{n}']-g.old;c=z[z.abs()>.01];print(nm,n,'n',len(g),'chg',len(c),'sum',round(z.sum(),1),'without best 3',round(z.sum()-z.nlargest(3).sum(),1),'better',(c>0).sum(),'worse',(c<0).sum(),'median',round(c.median(),2),'L>W',((g.old<=0)&(g[f'd{n}']>0)).sum(),'W>L',((g.old>0)&(g[f'd{n}']<=0)).sum())
