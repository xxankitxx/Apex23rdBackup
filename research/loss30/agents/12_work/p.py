import pandas as pd; pd.set_option('display.width',250,'display.max_columns',40)
T=pd.read_pickle('D:/ApexOptions/research/loss30/agents/12_work/j.pkl'); print(T[T.Ln>=15].sort_values('Lnew',ascending=False).groupby('book').head(3).sort_values('book')['book idea set Ln Lbase Lnew odd even nobest Lrnd Ebase Enew win_lost los_saved chg'.split()].round(2).to_string(index=False))
x=T[T.idea.str[0]=='1']; print(x[x.set==.25]['book Ln Lbase Lnew dropped win_lost los_saved'.split()].round(2).to_string(index=False))
