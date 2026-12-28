from com import *
M=pd.read_csv(W+'moves.csv').fillna({'calm_names':''}); M=M[M.period=='last30']; F=L.facts(); F=F[(F.period=='last30')&~F.book.str.startswith('conductor')]
for e,x in M.groupby(M.dte==0):
    print('expiry' if e else 'other','moves',len(x),'calm',x.calm.value_counts().to_dict(),'median pts',x.pts.median(),'mins',x.mins.median())
    z=x[(x.calm_late>0)]; print(' late-buy average of calm books, move by move:',z.calm_lateavg.mean().round(2),'moves where it is a loss',(z.calm_lateavg<=0).sum(),'of',len(z)); print(' caught/ nobody from 14:00:',x[x.start>='14:00'].calm.value_counts().to_dict())
# each book: its trades, how many were an early buy of a listed move, how many of those made 10
H=[]
for d,td in F.groupby('day'):
    D=D_(d); q=[z for z in M[M.day==d].itertuples()]
    for r in td[['book','rr','t_in','cost']].itertuples():
        i=int(r.t_in-D.base)
        for z in q:
            if z.side==r.rr and z.i-60<=i<z.j: H.append((r.book,z.Index,(D.b[z.k,i]-z.ask)/(D.b[z.k,z.j]-z.ask)<=.4,r.cost)); break
H=pd.DataFrame(H,columns='book m early cost'.split()); g=F.groupby('book')
B0=[(b,len(t),round(len(t)/30,1),int((t.cost<=0).sum()),round(t.cost.mean(),2),H[(H.book==b)&H.early].m.nunique(),H[(H.book==b)&H.early&(H.cost>=10)].m.nunique(),int(((H.book==b)&~H.early).sum())) for b,t in g]
B0=pd.DataFrame(B0,columns='book trades aday lost avg early_moves made10_moves late_trades'.split()).sort_values('made10_moves',ascending=False); B0.to_csv(W+'who_caught.csv',index=False); print(B0.head(22).to_string(index=False)); print(B0[B0.book.isin(['apex_edge','spot_orb45','rev_fbreak','ch_break','noise_brk'])].to_string(index=False))
# narrative
pick_=[M[(M.calm=='NOBODY')&(M.dte>0)].nlargest(3,'gain'),M[(M['all']=='NOBODY')&(M.dte==0)].nlargest(3,'pts'),M[(M.calm=='LATE')&(M.dte>0)&(M.calm_lateavg<-5)].nlargest(4,'calm_late')]
for m in pd.concat(pick_).itertuples():
    D=D_(m.day); s=D.s; i,j,k=m.i,m.j,m.k; g=1 if m.side=='CE' else -1; o=OPEN; a=max(o,i-900)
    hi,lo=s[o:i+1].max(),s[o:i+1].min(); b=np.where(D.b[k,i:j+1]>=m.ask*1.08)[0]; t8=int(b[0]) if len(b) else -1
    print(f"{m.day} {m.start} {m.strike}{m.side} {m.calm} ask {m.ask} -> +{m.gain}% in {m.mins} min, Nifty {m.pts:+d}; before: 15 min {g*(s[i]-s[a]):+.0f} our way, {((hi-s[i]) if g>0 else (s[i]-lo)):.0f} short of the day extreme, day {g*(s[i]-s[o]):+.0f}; +8% after {t8}s with Nifty {g*(s[i+t8]-s[i]):+.0f}; calm early {m.calm_early} late {m.calm_late} late avg {m.calm_lateavg}")
