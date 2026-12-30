import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50"); import bench as b, os
HERE=os.path.dirname(os.path.abspath(__file__))
def thin(books):
    P=b.load()
    for d in P["days"]:
        D=P["data"][d]; D["groups"]=[g for g in D["groups"] if any(r[1] in books for r in g[1])]
    return P
def show(items,log=True):
    P=b.load(); H=P["days"][:15]; Z=P["days"][15:]
    for n,mk in items:
        try: r=b.run(mk)
        except Exception as e: print(n,"ERROR",repr(e),flush=True); continue
        s=b.stat(r)
        if log: open(HERE+"/count.log","a").write(n+"\n")
        print(f"{n[:44]:44}",b.line("",s)[59:],f"| {b.stat(r,H)['score']:+.2f} {b.stat(r,Z)['score']:+.2f}",flush=True)
