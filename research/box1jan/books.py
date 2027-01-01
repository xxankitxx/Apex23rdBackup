"""Every individual book's recorded trades, 0.5 % costs a trade, each day a fresh Rs 1 lakh all in. Reads data/paper only."""
import json,glob,re,collections,numpy as np
B=collections.defaultdict(dict); days=[]
for f in sorted(glob.glob('D:/ApexOptions/data/paper/20*.json')):
    m=re.search(r'(\d{4}-\d\d-\d\d)\.json$',f)
    if not m or m[1]<'2026-11-09': continue
    D=json.load(open(f,encoding='utf-8')); D=D.get('books',D); d=m[1]; days.append(d)
    for b,v in D.items():
        if isinstance(v,dict) and 'trades' in v and not re.match(r'conductor|trial_|RAW|random',b): B[b][d]=[t['ret_pct']-.5 for t in v['trades'] if t.get('ret_pct') is not None]
print(len(days),days[0],days[-1],len(B),'books')
def st(v,ds):
    r=[x for d in ds for x in v.get(d,[])]; dr=np.array([100*(np.prod([1+x/100 for x in v.get(d,[])])-1) for d in ds if v.get(d)])
    if not r: return None
    r=np.array(r); s=np.sort(dr)[::-1]
    return dict(n=len(r),l=int((r<=0).sum()),a=r.mean(),dl=int((dr<0).sum()),dn=len(dr),rs=dr.sum()*1000,n3=s[3:].sum()*1000,w=dr.min())
half=days[:len(days)//2],days[len(days)//2:]; last=[d for d in days if d>='2026-12-24']
R=[]
for b,v in B.items():
    a=st(v,days)
    if a and a['n']>=15: R.append((b,min(v),a,st(v,half[0]),st(v,half[1]),st(v,last)))
def show(t,R):
    print('\n'+t)
    for b,f,a,h1,h2,l in R[:14]: print(f"{b:24} since {f[5:]} | lost {a['l']:3}/{a['n']:3} {100*a['l']/a['n']:3.0f}% days lost {a['dl']:2}/{a['dn']:2} | avg {a['a']:+5.2f} | Rs {a['rs']:+9,.0f} w/o best3 {a['n3']:+9,.0f} worst {a['w']:+4.0f}% | halves {h1['rs'] if h1 else 0:+9,.0f} {h2['rs'] if h2 else 0:+9,.0f} | 24Dec+ {l['rs'] if l else 0:+8,.0f} {str(l['l'])+'/'+str(l['n']) if l else '-'}")
show('MONEY',sorted(R,key=lambda x:-x[2]['rs'])); show('MONEY WITHOUT THE BEST 3 DAYS',sorted(R,key=lambda x:-x[2]['n3']))
show('FEWEST LOSSES, profitable',sorted([x for x in R if x[2]['rs']>0],key=lambda x:x[2]['l']/x[2]['n']))
show('PROFIT IN BOTH HALVES AND WITHOUT BEST 3',sorted([x for x in R if x[3] and x[4] and min(x[3]['rs'],x[4]['rs'],x[2]['n3'])>0],key=lambda x:-min(x[3]['rs'],x[4]['rs'])))
show('LIVE',[x for x in R if x[0] in('apex_edge','spot_orb45','spot_orb45_r003')]); print('books with 15+ trades',len(R),'in profit',sum(x[2]['rs']>0 for x in R))
