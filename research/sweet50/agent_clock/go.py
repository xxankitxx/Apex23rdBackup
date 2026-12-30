"""go.py from to  : run MECHS[from:to]"""
import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50"); import bench as b
from multiprocessing import Pool
PATH="D:/ApexOptions/research/sweet50/agent_clock/mech.py"
if __name__=="__main__":
    M=b.mechs(PATH); a,z=int(sys.argv[1]),int(sys.argv[2]); P=b.load(); H,Z=P["days"][:15],P["days"][15:]
    open("D:/ApexOptions/research/sweet50/agent_clock/count.log","a").write("".join(m["name"]+"\n" for m in M[a:z]))
    with Pool(2) as Q:
        for i,r in Q.imap(b._one,[(PATH,i,"open") for i in range(a,min(z,len(M)))]):
            if isinstance(r,str): print(i,M[i]["name"],"ERROR",r,flush=True); continue
            s=b.stat(r); print(i,f"{M[i]['name'][:34]:34}",b.line("",s)[59:],f"| {b.stat(r,H)['score']:+.2f} {b.stat(r,Z)['score']:+.2f}",flush=True)
