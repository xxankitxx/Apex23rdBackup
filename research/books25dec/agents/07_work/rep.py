import pandas as pd; pd.set_option('display.width',250); pd.set_option('display.max_rows',400)
T=pd.read_csv('books.csv'); s=T[~T.acct]; f='book days n won won_h flip back mean mean_q mean_h tot fee hon deep two gap rk_tot rk_hon'.split()
print(len(T),len(s),'plus by rule',(s.tot>0).sum(),'plus honest',(s.hon>0).sum(),'deep',(s.deep>0).sum(),'2s',(s.two>0).sum()); print('spearman',s.tot.corr(s.hon,method='spearman'))
print(s.sort_values('tot',ascending=False)[f].round(2).to_string()); a=T[T.acct]; print('accounts +',(a.tot>0).sum(),(a.hon>0).sum(),len(a)); print(a.sort_values('tot',ascending=False)[f].round(2).to_string())
