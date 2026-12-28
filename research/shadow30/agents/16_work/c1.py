from common import *
F=pd.read_pickle(W+'F30.pkl'); o=lambda h,m:(h-9)*3600+m*60
mv=[]
for d in Q.L30:
    s=pd.Series(B.day(d).spot).where(lambda v:v>0).ffill().values; a,b=o(9,16),o(15,20); used=[]
    g=np.arange(a,b,15); C=[]
    for L in range(300,3601,300):
        i=g[g+L<b]; C+=list(zip(np.abs(s[i+L]-s[i])/ (L**.25),i,np.full(len(i),L)))   # favours size, mildly favours speed
    C.sort(reverse=True)
    for z,i,L in C:
        if len(used)>=4: break
        if all(i+L<=u or i>=v for u,v in used): used.append((i,i+L)); mv.append((d,i,i+L,s[i+L]-s[i]))
M=pd.DataFrame(mv,columns='day i j pts'.split()); M['a']=M.pts.abs(); M=M.sort_values('a',ascending=False).head(30).reset_index(drop=True)
hm=lambda i:f"{9+i//3600:02d}:{i%3600//60:02d}"
rows=[]
for n,m in M.iterrows():
    D=B.day(m.day); s=pd.Series(D.spot).where(lambda v:v>0).ffill().values; sg=np.sign(m.pts); f=F[F.day==m.day].copy(); f['i']=(f.t_in-D.base).astype(int); f['left']=[(s[m.j]-s[k])*sg/m.a for k in f.i]
    w=f[(f.i>=m.i-120)&(f.i<m.j)]; good=w[(sgn(w.rr)==sg)&(w.left>=.5)]; bad=w[sgn(w.rr)!=sg]
    win=good[good.cost>=8]
    pre=s[max(0,m.i-1800):m.i]; pre=pre[pre>0]; 
    sess=s[o(9,15):m.i+1]
    rows.append(dict(day=m.day,t=hm(m.i),to=hm(m.j),pts=round(m.pts),pre30rng=round(np.ptp(pre)) if len(pre) else 0,day_so_far=round(np.ptp(sess)) if len(sess) else 0,
      right=good.fam.nunique(),paid8=' '.join(sorted(win.fam.unique())),wrong=bad.fam.nunique()))
    for q in F.fam.unique(): rows[-1]['_'+q]=int((good.fam==q).any())+int((win.fam==q).any()); rows[-1]['w_'+q]=int((bad.fam==q).any())
R=pd.DataFrame(rows); print(R[[c for c in R if c[0]!='_' and c[:2]!='w_']].to_string())
c=[c for c in R if c[0]=='_']; print(pd.DataFrame(dict(right_side_early=(R[c]>0).sum(),made8=(R[c]>1).sum(),wrong_side=[R['w'+k].sum() for k in c])).sort_values('made8',ascending=False).T.to_string()); R.to_csv(W+'moves_merged.csv',index=False)
