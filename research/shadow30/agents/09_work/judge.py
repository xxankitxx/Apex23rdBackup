from lib import *
import pickle
R,RC=pickle.load(open('tape2.pkl','rb')); RB,RCB,used=pickle.load(open('bench2.pkl','rb')); ROWS=[]; L=Q.L30
P=[('1 SQ-FAIL','sq_expand','sq base',['sq edge-5','sq middle','sq far edge']),('2 SQ-MORE','sq_expand','sq base',['sq box .8','sq 10-min box','sq day .10%']),('3 FB-MORE','rev_fbreak','rv base',['rv 10 min old','rv expiry too','rv yesterday too']),('4 NB-AGAIN','noise_brk','nb base',['nb again 5','nb again 15','nb again 30']),('5 CH-RENT','ch_break','ch base',['ch rent 1.25','ch rent 1.5','ch rent 2.0']),('8 ITM-HOLD','itm_vw','iv hold 1',['iv hold 2','iv hold 3','iv hold 5'])]
KEY=['day','t_in','sg','strike']
def dd(x,ds): return (Q.daily(x) if len(x) else pd.Series(dtype=float)).reindex(ds).fillna(0)
def cmp(n,o,w,ds,sess):
    a,b=dd(o,sess),dd(w,sess); z=(b-a).values; r=np.random.default_rng(1); m=[z[r.integers(0,len(z),len(z))].mean() for _ in range(1500)]
    q=o.merge(w,on=KEY,how='outer',suffixes=('_o','_n'),indicator=True); new=q[q._merge=='right_only']; gone=q[q._merge=='left_only']; rep=q[(q._merge=='both')&((q.cost_o-q.cost_n).abs()>.01)]; ch=pd.concat([new,gone,rep])
    print(f"    {n:9} trades {len(o)}>{len(w)} lost {(o.cost<=0).sum()}>{(w.cost<=0).sum()} avg {o.cost.mean():+.2f}>{w.cost.mean():+.2f} | day {a.mean():+.2f}>{b.mean():+.2f} losing days {(a<0).sum()}>{(b<0).sum()} gain {z.mean():+.2f} ({np.percentile(m,5):+.2f},{np.percentile(m,95):+.2f}) odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} no best day {(z.sum()-z.max())/(len(z)-1):+.2f} | added {len(new)} avg {new.cost_n.mean():+.2f} lost {(new.cost_n<=0).sum()}; removed {len(gone)} avg {gone.cost_o.mean():+.2f} (winners {(gone.cost_o>0).sum()}); re-priced {len(rep)} {rep.cost_o.mean():+.2f}>{rep.cost_n.mean():+.2f}; changed days {ch.day.nunique()}")
    return a,b,ch.groupby('day').size()
for idea,book,base,S in P:
    print('\n'+idea)
    for s in S:
        print('  '+s)
        if base in R:
            o,w=frame(R[base]),frame(R[s]); fl=lambda x,q:x[x.day.isin(q)]
            a,b,c=cmp('30 days',fl(o,L),fl(w,L),None,L); cmp('early 16',fl(o,Q.E16),fl(w,Q.E16),None,Q.E16)
            if idea[0] in '234':
                for d in L: ROWS.append((idea,s[3:],book,d,round(a[d],3),round(b[d],3),int(c.get(d,0))))
        cmp('two years',frame(RB[base]),frame(RB[s]),None,used if base!='iv hold 1' else sorted(set(frame(RB['iv hold 1']).day)))
rc=pd.DataFrame(RC,columns=['tag','day','i','sg','k','cost','j','pk']); rb=pd.DataFrame(RCB,columns=rc.columns); print('\nrandom times and sides, same exits: tape 30 days / early / two years'); 
for t in ('sq','rv','nb','iv'): print(t,*[f"{len(x)} avg {x.cost.mean():+.2f} lost {100*(x.cost<=0).mean():.0f}%" for x in (rc[(rc.tag==t)&rc.day.isin(L)],rc[(rc.tag==t)&~rc.day.isin(L)],rb[rb.tag==t])],sep=' | ')
exp={d for d in used if Mins(d).dte0} if len(used) else set()
print('\nbases on two years, split'); 
for n in ('sq base','rv base','nb base','ch base','iv hold 1'):
    x=frame(RB[n]); h=used[len(used)//2]
    for lab,y in (('expiry',x[x.day.isin(exp)]),('normal',x[~x.day.isin(exp)]),('1st half',x[x.day<h]),('2nd half',x[x.day>=h])):
        if len(y): r=np.random.default_rng(1); g=y.groupby('day').cost.agg(['sum','size']).values; ii=r.integers(0,len(g),(2000,len(g))); q=g[ii].sum(1); q=q[:,0]/q[:,1]; print(f"  {n} {lab}: {len(y)} trades {y.day.nunique()} days lost {(y.cost<=0).mean()*100:.0f}% avg {y.cost.mean():+.2f} ({np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f}) without best 2 {(y.cost.sum()-y.cost.nlargest(2).sum())/max(1,len(y)-2):+.2f}")
pickle.dump(ROWS,open('rows_tape.pkl','wb'))
