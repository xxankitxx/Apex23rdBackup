"""LATER CHECK on the same December (weaker than the first judgement): the usual movement of any strike taken as a share of delta.
The share is counted on October and November only: average minute change of the option / (NIFTY's usual 7.2 x size of delta)."""
from f0 import *
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; PR=np.arange(5,100,10); RC=np.interp(-PR/100,-RE,ST); WN=["90 s","5 min","10 min","20 min"]
def get(part): A,D=load("opt",part,None); k=np.isfinite(A[:,10])&np.isfinite(A[:,16]); return A[k],D[k]
F,DF=get("fit"); J,DJ=get("judge"); r=F[:,16]*.7979/(7.2*np.abs(F[:,10])); print("Oct-Nov, option's average minute change / (7.2 x delta), by strike:",{int(o):round(float((F[F[:,2]==o,16]*.7979).mean()/(7.2*np.abs(F[F[:,2]==o,10])).mean()),3) for o in (-50,0,50,100,150)}); share=float((F[:,16]*.7979).sum()/(7.2*np.abs(F[:,10])).sum()); print("one share for all: %.3f"%share)
for lab,uf in (("4.8 for every strike",lambda a:np.full(len(a),4.8)),("7.2 x delta x %.2f"%share,lambda a:7.2*np.abs(a[:,10])*share)):
    print("\nDecember, usual movement =",lab)
    for o in (-50,0,50,100,150):
        k=J[:,2]==o; a,d=J[k],DJ[k]; m=(a[:,16]*.7979+uf(a))/2
        for h in (1,2,3):
            ok=np.isfinite(a[:,20+h])&np.isfinite(a[:,24+h]); f=m[ok]*math.sqrt(HM[h]); x=np.r_[a[ok,20+h]/f,a[ok,24+h]/f]; seen=np.array([(x>=q-1e-9).mean()*100 for q in RC]); e=seen-PR; print("%4d points in the money %-6s"%(o,WN[h])," ".join("%5.1f"%v for v in seen)," widest %+.1f mean %.1f"%(e[np.argmax(abs(e))],abs(e).mean()))
