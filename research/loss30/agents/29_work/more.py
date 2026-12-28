from lib29 import *
M,Z=load(); M=pd.read_pickle(H+'M30b.pkl'); u0=(M.chdays>=10)&~M.nochange&~M.dup&~M.blank; b,al=share(Z['o'],Z['n']); n=Z['n']; keep=~np.isin(Z['days'].astype(str),OUT)
M.loc[(M.ag=='03')&M.idea.str.startswith('1 best'),'use']=False; calm=(u0&M.use&(M.old>-2)).values; r=test(al[calm],'BEYOND TRADING LESS, books not losing over 2 a day',M[calm][K+['chg','chdays','old','new']]); print(r.head(5).round(2).to_string()); test(al[calm][:,keep],'same, no3',M[calm][K+['chg','chdays','old','new']])
x=(u0&M.use&~((M.ag=='18')&M.idea.str.startswith('8'))).values; r=test(al[x],'BEYOND TRADING LESS without neighbour-strike rows',M[x][K+['chg','chdays','old','new']]); s=r[r.pass10]; print('pass',len(s),'old loses >5',int((s.old<-5).sum()),'new>0',int((s.new>0).sum()),s.groupby(['ag','idea']).size().sort_values(ascending=False).head(12).to_dict())
c=(u0&(M.kind=='control')).values; r=test(Z['z'][c],'CONTROLS day gain',M[c][K+['chg','chdays','old','new']]); r=test(n[c],'CONTROLS make money',M[c][K+['chg','chdays','old','new']]); print(r.head(4).round(3).to_string())
for k in('search pick','hindsight'):
    q=(u0&(M.kind==k)).values; r=test(n[q],k+' makes money',M[q][K+['chg','chdays','old','new']]); print(r.head(4).round(3).to_string())
# s03 burst 6: kept trades
i=M.index[(M.ag=='13')&(M.idea=='3 BURST')&(M.book=='s03_recruit')]; print([(M.setting[j],round(M.new[j],2),round(n[j][keep].mean(),2),round(np.sort(n[j])[:-3].mean(),2)) for j in i]); j=[k for k in i if M.setting[k]=='6.0'][0]; print(np.round(n[j],1))
