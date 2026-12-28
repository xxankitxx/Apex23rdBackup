# Can a hold be forecast at all? Learned on the first half, judged on the second. Three forecasts of "held first": the usual share; the place of the price (the coin); everything the page knows about the level.
from stats16 import *
from sklearn.linear_model import LogisticRegression
S,name=sys.argv[1:3]; a1,a2=T(S,name,"1"),T(S,name,"2")
def X(t,full):
    a=t.a; c=np.clip(a["coin"],.02,.98); lg=np.log(c/(1-c)); z=np.nan_to_num; k=a["kind"].astype(int)
    if not full: return lg[:,None]
    return np.c_[lg,*[((k&b)>0).astype(float) for b in KIND],np.minimum(a["Hd"],3)==1,np.minimum(a["Hd"],3)==2,a["Hd"]>=3,np.minimum(a["Fd"],3),np.isfinite(a["ageT"]),np.exp(-np.where(np.isfinite(a["ageH"]),a["ageH"],1e3)/TAU),z(a["S"])/100,1-.5**(a["H"]+a["F"]+.5*a["T"]),np.minimum(z(a["travel"]),6)/6,1/(1+z(a["delay"])/45),a["nk"]>=2,a["flip"],np.log(np.clip(a["pace"],.05,3)),np.clip(a["app10"]/a["U"],-5,5),a["side"],a["k"]/375.]
m1,m2=a1.nm&np.isfinite(a1.a["y"])&np.isfinite(a1.a["pace"]),a2.nm&np.isfinite(a2.a["y"])&np.isfinite(a2.a["pace"]); y1,y2=a1.a["y"][m1],a2.a["y"][m2]; P={"usual share":np.full(m2.sum(),y1.mean()),"coin from the place":np.clip(a2.a["coin"][m2],.02,.98)}
for nm,f in (("place, learned",0),("place + everything about the level",1)): q1,q2=X(a1,f)[m1],X(a2,f)[m2]; mu,sd=q1.mean(0),q1.std(0)+1e-9; P[nm]=LogisticRegression(C=.1,max_iter=300).fit((q1-mu)/sd,y1).predict_proba((q2-mu)/sd)[:,1]
d=(a2.a["day"][m2]-a2.lo).astype(int); n=np.bincount(d,minlength=a2.n); B={k:(p-y2)**2 for k,p in P.items()}; print(name,"learned on",int(m1.sum()),"judged on",int(m2.sum()),"visits,",a2.span)
for k in P: print(f"   {k:36s} error {B[k].mean():.6f}")
def gain(a,b,dn=""): x=np.bincount(d,B[a]-B[b],a2.n); q=(a2.W@x)/(a2.W@n); print(f"   from '{a}' to '{b}': gain {x.sum()/n.sum():+.6f} ({np.percentile(q,2.5):+.6f} to {np.percentile(q,97.5):+.6f}); better on {int((x>0).sum())} of {int((n>0).sum())} days")
gain("usual share","place, learned"); gain("usual share","coin from the place"); gain("place, learned","place + everything about the level"); p=P["place + everything about the level"]-P["place, learned"]; print("   visits the full forecast calls 3 points or more better than the place alone:",int((p>.03).sum()),"held",round(100*y2[p>.03].mean(),1),"place said",round(100*P["place, learned"][p>.03].mean(),1),"| 3 or more worse:",int((p<-.03).sum()),"held",round(100*y2[p<-.03].mean(),1),"place said",round(100*P["place, learned"][p<-.03].mean(),1))
