# The 51 in both halves against the rule fixed beforehand: same direction in both, and beyond 3.29 standard errors in the second. verdict.py <folder> <name>
import json,sys,math
S,n=sys.argv[1:3]; L=lambda x,h:json.load(open(f"{S}/{x}_{h}.json"))["R"]; a,b=L(n,1),L(n,2); f={h:[L("f1",h),L("f2",h)] for h in (1,2)}
def z(r,h,k):
    x=r[k]
    if not k.startswith("size|"): return x["est"],x["se"]
    g=[q[k] for q in f[h]]; return x["est"]-(g[0]["est"]+g[1]["est"])/2,math.sqrt(x["se"]**2+(g[0]["se"]**2+g[1]["se"]**2)/4)
P=[];Q=[];one=[0,0]
for k in a:
    (e1,s1),(e2,s2)=z(a,1,k),z(b,2,k); z1,z2=e1/s1,e2/s2; one[0]+=abs(z1)>1.96; one[1]+=abs(z2)>1.96
    if z1*z2>0 and abs(z2)>3.29: P.append(k)
    if z1*z2>0 and abs(z1)>1.96 and abs(z2)>1.96: Q.append((k,round(z1,1),round(z2,1)))
print(n,"of",len(a),"| pass",P,"| beyond 1 in 20 in both halves, same direction",Q,"| beyond 1 in 20: first",one[0],"second",one[1],"(luck alone: about",round(.05*len(a),1),"in each)")
for k in a:
    if k.startswith("size|"): print("  ",k,*(f"{e:+.2f} (z {e/s:+.1f})" for e,s in (z(a,1,k),z(b,2,k))))
print("smallest effect the second half could have seen (2.8 standard errors), in 100:",{k.split("|")[1][:44]:round(280*b[k]["se"],1) for k in b if k.startswith(("ex_|","rec|"))}); print("smallest 10 and 30 minute move, points:",round(2.8*b["m10|all levels"]["se"],1),round(2.8*b["m30|all levels"]["se"],1))
