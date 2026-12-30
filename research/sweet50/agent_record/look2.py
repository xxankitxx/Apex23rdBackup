import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50")
import bench as B
P=B.load(); R=B.run(B.pair)
for d in P["days"]:
    f=P["data"][d]["facts"]; print(d,"X" if f["expiry"] else "e" if f["eve"] else "-", " ".join(f"{'A' if m.book=='apex_edge' else 'O'}{m.i//60}:{m.r:+.0f}" for m in R[d]))
