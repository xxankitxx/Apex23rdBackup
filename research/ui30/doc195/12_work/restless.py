# How often do the numbers of the new line change? Two updates a second or so; own option and the other side apart.
import re,glob,sys
sys.stdout.reconfigure(encoding='utf-8')
P=re.compile(r'(PUT|CALL) ([\d.]+)(?: ▲([\d.]+)([●○]))?(?: ▼([\d.]+)([●○]))?')
for f in sorted(glob.glob('lines_*.txt')):
    L=[l for l in open(f,encoding='utf8').read().split('\n') if l]; S=[P.findall(l) for l in L]; n=len(L); out=[]
    for i,name in ((0,'own'),(1,'other')):
        q=[s[i] if len(s)>i else None for s in S]; q=[x for x in q if x]
        if len(q)<50: out.append(name+' too few'); continue
        ch=sum(a[2]!=b[2] for a,b in zip(q,q[1:])),sum(a[4]!=b[4] for a,b in zip(q,q[1:])),sum(a[3]!=b[3] or a[5]!=b[5] for a,b in zip(q,q[1:]))
        gap=[float(x[2])-float(x[1]) for x in q if x[2]]+[float(x[1])-float(x[4]) for x in q if x[4]]; gap.sort()
        out.append(f"{name}: above changed {ch[0]}, below {ch[1]}, dot {ch[2]} in {len(q)} updates; middle distance Rs {gap[len(gap)//2]:.1f}")
    print(f[6:-4],'·',' · '.join(out))
