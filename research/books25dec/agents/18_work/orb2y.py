# how often would the range book's reversal come at the very moment of its own sale (45 min, 10 % stop), two years of minute bars
import os; os.chdir('D:/ApexOptions/research/live23dec/N'); src=open('orb_grid.py',encoding='utf-8').read(); i=src.index('def run(day)'); 
import re; pre=src[:i].replace("EXP=dict","EXP=dict"); exec(pre)
n=both=same=0; near=[]
for day in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(day+" 09:15",day+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); hi,lo=np.nanmax(sp[:45,1]),np.nanmin(sp[:45,2]); br=[(m,1 if sp[m,3]>hi else -1) for m in range(45,330) if sp[m,3]>hi or sp[m,3]<lo]
    if not br: continue
    n+=1; m,s=br[0]; m2=next((q for q,z in br if z!=s),None)
    if m2 is None: continue
    both+=1; k=round(sp[m,3]/50)*50; o=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[day],float(k),'call' if s>0 else 'put',day+" 09:15",day+" 15:30")))
    ff(o); en=o[m+1,0]
    if not en>5: continue
    x=next((q for q in range(m+1,345) if o[q,2]<=en*.9 or o[q,1]>=en*1.5),345)
    if x>=m2: same+=1; near.append((day,m,m2,round(hi-lo)))
print('days',len(days),'with a break',n,'both sides broken',both,'second side broke while (or in the minute) the first was still held',same,near[:20])
