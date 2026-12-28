"""One comparison missing from a1: the 17 readings against distance alone (its logarithm and its cap), December, days resampled."""
src=open("a2_leaks.py",encoding="utf-8").read(); exec(src[:src.index("# thrown out although")])
di=[ALL.index("logd"),ALL.index("dcap")]; pd_=fit(X[tr][:,di],Y[tr])(X[te][:,di]); d=days_better((pd_-yt)**2,la,st); print("distance alone %.6f, all 17 %.6f, all 17 better on %d of %d days, by %.5f"%(B(pd_,yt),B(pa,yt),(d>0).sum(),len(d),d.mean()),rng_(d))
