"""Which kinds of book can carry the engine's pause mark: by the kind of book, and what the accounts' mark says on trades that were held through a pause."""
import hdr, numpy as np, pandas as pd
D=pd.read_pickle('D.pkl.gz'); D['book']=D.book.astype(str); D['g']=D.gap=='True'
b=D.groupby('book').agg(n=('g','size'),g=('g','sum'),days=('day','nunique'),council=('ep_type',lambda s:(s.astype(str)=='COUNCIL').mean()))
b['fam']=np.where(b.index.str.startswith('conductor')|b.index.str.startswith('trial')|b.index.str.startswith('summit')|b.index.str.startswith('old_'),'account',np.where(b.council>.5,'council','standard'))
print(b.groupby('fam').agg(books=('n','size'),rows=('n','sum'),marked_rows=('g','sum'),books_with_mark=('g',lambda s:int((s>0).sum()))))
print('accounts that do carry it',b[(b.fam=='account')&(b.g>0)][['n','g']].to_dict('index')); print('council that do carry it',b[(b.fam=='council')&(b.g>0)][['n','g']].to_dict('index')); print('standard that never do',b[(b.fam=='standard')&(b.g==0)][['n','g']].to_dict('index'))
print('gap values',D.gap.value_counts(dropna=False).to_dict())
# rows of the document's "ledger gap" for the account: how many of the 334
