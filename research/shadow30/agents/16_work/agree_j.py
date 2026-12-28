from ana_exits import lohi
def judge(old,new,L):
    z=(new-old).reindex(L).values; return f"day gain {z.mean():+.2f} {lohi(z)} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} without best day {(z.sum()-z.max())/(len(z)-1):+.2f} better/worse {(z>0).sum()}/{(z<0).sum()}"
