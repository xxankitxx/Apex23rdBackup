# The same question with a learner that may bend and combine as it likes (boosted trees), and the simple one judged on the 46 newest days. skill2.py <folder>
import sys; S=sys.argv[1]; sys.argv=["skill.py",S,"r"]
src=open("skill.py",encoding="utf-8").read(); head=src[:src.index("m1,m2=")]; exec(head)
from sklearn.ensemble import HistGradientBoostingClassifier
def go(lab,a1,a2,tree=True):
    m=lambda t:t.nm&np.isfinite(t.a["y"])&np.isfinite(t.a["pace"]); m1,m2=m(a1),m(a2); y1,y2=a1.a["y"][m1],a2.a["y"][m2]; d=(a2.a["day"][m2]-a2.lo).astype(int); n=np.bincount(d,minlength=a2.n); B={}
    for nm,f in (("place",0),("place + everything",1)):
        q1,q2=X(a1,f)[m1],X(a2,f)[m2]; mu,sd=q1.mean(0),q1.std(0)+1e-9
        B[nm]=(LogisticRegression(C=.1,max_iter=300).fit((q1-mu)/sd,y1).predict_proba((q2-mu)/sd)[:,1]-y2)**2
        if tree: B[nm+", trees"]=(HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=8,learning_rate=.05,min_samples_leaf=300,l2_regularization=5.,random_state=1).fit(q1,y1).predict_proba(q2)[:,1]-y2)**2
    print(lab,"learned on",int(m1.sum()),"judged on",int(m2.sum()),"|"," ".join(f"{k} {v.mean():.6f}" for k,v in B.items()))
    for a,b in ([("place","place + everything")]+([("place, trees","place + everything, trees")] if tree else [])): x=np.bincount(d,B[a]-B[b],a2.n); q=(a2.W@x)/np.maximum(a2.W@n,1e-9); print(f"   {b}: gain over the place alone {x.sum()/n.sum():+.6f} ({np.percentile(q,2.5):+.6f} to {np.percentile(q,97.5):+.6f}), better on {int((x>0).sum())} of {int((n>0).sum())} days")
go("index, second half",a1,a2); go("future, second half",T(S,"fut","1"),T(S,"fut","2")); go("46 newest days",T(S,"r","all"),T(S,"q","25-71"))
