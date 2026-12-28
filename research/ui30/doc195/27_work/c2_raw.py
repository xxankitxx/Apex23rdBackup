# agents 09, 13: the futures packets straight from the raw tape (my own reader), first part of the file, against agent 09's extract.
import hdr; from hdr import *
import zlib
dd,LIM=sys.argv[1],float(sys.argv[2])
tok=b'4.1!58875'
d=zlib.decompressobj(31);carry=b'';mine=[];t0=time.time();last=0
with open(R+f"data/ticks/2026-12-{dd}.jsonl.gz","rb") as f:
    while time.time()-t0<LIM:
        raw=f.read(1<<20)
        if not raw: break
        x=carry+d.decompress(raw)
        while d.eof and d.unused_data:
            u=d.unused_data;d=zlib.decompressobj(31);x+=d.decompress(u)
        k=x.rfind(b'\n');chunk,carry=x[:k+1],x[k+1:]
        for l in chunk.split(b'\n'):
            if tok in l:
                try:r=json.loads(l)
                except Exception:continue
                q=r.get("d")
                if r.get("k")=="p" and isinstance(q,list) and len(q)==23 and q[0]=="4.1!58875":
                    mine.append((r["t"]/1e9,float(q[2]),float(q[21])));last=r["t"]/1e9
his=[]
for l in gzip.open(R+f"research/ui30/doc195/09_work/fut_{dd}.jsonl.gz","rt"):
    r=json.loads(l)
    if r[0]=="p" and r[1]<=last: his.append((r[1],float(r[2]),float(r[6])))
A,B=set((round(a,4),b,c) for a,b,c in mine),set((round(a,4),b,c) for a,b,c in his)
print(dd,"raw packets",len(mine),"different",len(A),"| extract",len(his),"different",len(B),"| in both",len(A&B),"| up to",hms(last),"|",round(time.time()-t0,1),"s")
print("only raw",sorted(A-B)[:4],"only extract",sorted(B-A)[:4])
