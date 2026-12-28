import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np, pandas as pd
e,pk=60.6,65.6; g=pk/e-1; print('c20_9e edge', repr(e*(1+g)-e), e*(1+g)-e>=5)
x=pd.read_pickle(B.H+'agents/11_work/raw.pkl')
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',300)
q=x[(x.day=='2026-12-22')&(x.strike==25250)&(x.rr=='CE')&(x.book.isin(['c20_9e','c20_9x','c20_9h','c20_9t','c20_9y']))][['book','t_in','entry','exit','reason','ret_pct','peak_bid','earned_floor_val','earned_floor_kind']]; print(q.to_string())
q=x[(x.day=='2026-12-01')&(x.strike==25950)&(x.rr=='CE')&x.peak_bid.notna()][['book','t_in','t_out','entry','exit','reason','ret_pct','peak_bid','earned_floor_val']]; print(q.to_string())
D=B.day('2026-12-01'); k=D.ix['NIFTY|OPT|2026-12-01|25950|CE']; r=q[q.book=='tp_c20_9y'].iloc[0]; i=D.sec(r.t_in); print('bid',D.bid[k,i+60:i+180].round(2).tolist())
# exit-of-other family rules: c20_8x + sq_expand, rev_fbreak, summit_turn, mem_brk
sp={'rev_fbreak':(.13,.20,2400),'summit_turn':(.10,.20,1800)}
rows=[]
for b in('c20_8x','sq_expand','rev_fbreak','summit_turn','adv_expand','mem_brk','fade3x'):
    for r in x[(x.book==b)&x.t_out.notna()&x.day.isin(B.days())&x.peak_bid.notna()].itertuples():
        D=B.day(r.day); k=D.ix.get(r.key)
        if k is None: continue
        i=D.sec(r.t_in); dl=r.exit_fill_delay_s; j=D.sec(r.t_out-(dl if dl==dl else 0)); v=D.bid[k,i:j+5]; pk=v[0]; hit=None; e=r.entry; x0=r.expiry==r.day; new=r.day>='2026-11-23'
        for s,p in enumerate(v):
            if p!=p: continue
            pk=max(pk,p); g=pk/e-1
            if b in sp:
                sl,tp,h=sp[b]; hit='SL' if p<=e*(1-sl) else 'TP' if p>=e*(1+tp) else 'TIME' if s>=h else None
            elif b=='sq_expand': hit='SL' if p<=.85*e else 'GIVEBACK' if g>=.3 and p<=e*(1+.5*g) else 'BE' if g>=.15 and p<=e else None
            elif b in('c20_8x',): hit='SL' if p<=.85*e else 'GIVEBACK' if g>=.6 and p<=e*(1+.7*g) else 'BE_LOCK' if g>=.15 and p<=e*(1+(max(.02,.2*g))) else None
            else: hit=None
            if hit: break
        rk=r.reason.replace('COUNCIL ','').split(' ')[0]
        rows.append((b,r.day,r.key[-8:],e,r.exit,rk,j-i,s if hit else None,hit,round(pk,2),r.peak_bid,r.ret_pct))
o=pd.DataFrame(rows,columns='book day key entry out reason held s hit pk pkrec ret'.split())
o['bad']=(o.s.notna()&(o.held-o.s>2))|((o.s.isna()|(o.held<o.s-2))&o.reason.isin(['SL','TP','GIVEBACK','BE','BE_LOCK']))
print(o.groupby('book').bad.agg(['size','sum'])); print(o[o.bad].to_string())
