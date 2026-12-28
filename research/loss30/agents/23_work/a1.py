from g import *
# matrix of all books & accounts
N=names(); bk=[b if b!='spot_orb45' else 'orb_right' for n,b in N if n<=13]+['spot_orb45']; ac=[b for n,b in N if n>13]
M={b:ser([b]) for b in bk+ac}; T={b:traded([b]) for b in bk+ac}
pickle.dump((pd.DataFrame(M),pd.DataFrame(T),bk,ac),open(H+'M.pkl','wb'))
ctl={'straddle_spike','futures_only','random_entry','premium_momentum'}
c=[b for b in bk if b not in ctl and '_ctl_' not in b and b!='spot_orb45' and T[b][L30].sum()>=15]
U,why=distinct(c,['apex_edge','c20_9y']); print(len(c),len(U),U); print(why)
ca=[b for b in ac if T[b][L30].sum()>=15 and sum(d>='2026-11-17' for d in L30 if len(L.legs(b,d)))>=20]; UA,wa=distinct(ca); print(len(ca),len(UA),UA); print(wa)
json.dump(dict(U=U,why=why,UA=UA,wa=wa,few=[b for b in bk if T[b][L30].sum()<15],fewA=[b for b in ac if b not in ca]),open(H+'U.json','w'))
