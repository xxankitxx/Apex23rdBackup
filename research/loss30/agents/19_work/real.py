from f import *
F=rows('last30'); H=lambda s:f"{(s+33300)//3600:02d}:{(s+33300)%3600//60:02d}:{(s+33300)%60:02d}"; bk=F.groupby('trade').book.agg(lambda v:sorted(set(v)))
U=F[(F.cost<=0)&(F.peak_bid>=10)].drop_duplicates('trade').sort_values('cost'); pick=[]; seen=set()
for r in U.itertuples():
    k=(r.day,r.rr,r.a//600)
    if k in seen: continue
    seen.add(k); pick.append(r)
    if len(pick)==14: break
for r in sorted(pick,key=lambda r:r.day):
    D=day(r.day,True); prep(D); b=q(D,r.strike,r.rr); 
    if b is None or r.expiry!=D.exp: print(r.day,'other expiry'); continue
    i,z=r.a,min(r.z,N-2); net=100*(b[i:z+1]/r.ask-1); t=i+int(np.nanargmax(net)); sg=1 if r.rr=='CE' else -1; o=sm(D,r.strike,'PE' if r.rr=='CE' else 'CE'); off=np.flatnonzero(net[t-i:]<=np.nanmax(net)-5); w=t+off[0] if len(off) else z; zero=np.flatnonzero(net[t-i:]<=0); y=t+zero[0] if len(zero) else z
    print(f"{r.day} {H(i)} {int(r.strike)} {r.rr} {r.ask} ({len(bk[r.trade])}: {', '.join(bk[r.trade][:4])}) dte{r.dte}\n   best {net[t-i]:+.1f}% at {H(t)}, Nifty {sg*(D.spot[t]-D.spot[i]):+.0f}, vol {100*(D.iv[t]/D.iv[i]-1):+.1f}%, other side {100*(o[t]/o[i]-1):+.0f}%, big stocks 60 s {sg*D.hw60[t]:+.0f} vs Nifty {sg*D.s[60][t]:+.0f}, volume x{D.vol[t]:.1f} | 5 off at {H(w)}, zero at {H(y)} | sold {H(z)} {r.cost:+.1f}%, Nifty {sg*(D.spot[z]-D.spot[i]):+.0f}, vol {100*(D.iv[z]/D.iv[i]-1):+.1f}% | {r.reason}")
