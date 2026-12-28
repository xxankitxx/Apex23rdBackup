# Two more signs of defence named in section 7.B, fixed before looking: (1) weakening: the farthest move away after the last hold is smaller than after the hold before it;
# (2) time spent beyond: a broken level comes back from the other side after 30 minutes or more beyond it, against less. more.py <folder> <spot|fut> <name>
from stats16 import *
S,which,name=sys.argv[1:4]; D,B,n=load(which)
for hf in ("1","2","all"):
    t=T(S,name,hf); a=t.a; N=t.nm; m=len(a["day"]); weak=np.full(m,np.nan); bey=np.full(m,np.nan); o=np.lexsort((a["k"],a["X"],a["day"])); d,X,k,r,s,out=[a[c][o] for c in ("day","X","k","r","side","out")]; i=0
    while i<m:
        j=i
        while j<m and d[j]==d[i] and X[j]==X[i]: j+=1
        b=B[int(d[i])]
        for q in range(i+1,j):
            H=[p for p in range(i,q) if s[p]==s[q] and out[p]==1 and r[p]<=k[q]]
            if len(H)>=2:
                e=[]
                for p in H[-2:]:
                    w=slice(int(r[p]),max(int(k[p+1]) if p+1<j else int(k[q]),int(r[p])+1)); e.append(b[w,1].max()-X[q] if s[q]>0 else X[q]-b[w,2].min())
                weak[o[q]]=float(e[1]<e[0])
            if s[q-1]!=s[q] and out[q-1]==0: bey[o[q]]=k[q]-r[q-1]
        i=j
    f=np.isfinite(a["y"]); say=lambda q:f"held {100*a['y'][q&f].mean():.1f} coin {100*a['coin'][q&f].mean():.1f}"
    r1=t.diff(N&(weak==1),N&(weak==0),"ex_"); r2=t.diff(N&(bey>=30),N&(bey<30),"ex_"); print(name,hf,f"| bounce getting smaller {say(N&(weak==1))} n {r1['n1']}, not smaller {say(N&(weak==0))} n {r1['n2']}: {rg(r1,100)} | 30 minutes or more beyond {say(N&(bey>=30))} n {r2['n1']}, less {say(N&(bey<30))} n {r2['n2']}: {rg(r2,100)}")
