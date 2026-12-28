from sim import *; import pickle,pandas as pd,csv,bisect,time
K,R=pickle.load(open('mat_C.pkl','rb')); E=events(K,L.ALL); i30=np.arange(16,46); i16=np.arange(16); x1,x2=i30[:15],i30[15:]
CB=[b for b in BOOKS if not b.startswith('spot_orb45')]
for b in('sq_expand','rev_fbreak','apex_edge','orb_right','t28_fill','ts_c20_9y','c20_9x_r002','m2.0_s0.5_trend'):
    ds=[d for d in L.ALL if L.legs(b,d)]; print(b,'first',ds[0],'days',len(ds))
g=lambda x:(round(x.sum()),round(float(np.prod(1+x/100)),2),int((x<0).sum()))
for p in(['apex_edge'],['apex_edge','orb_right'],['apex_edge','sq_expand'],['apex_edge','orb_right','rev_fbreak'],['apex_edge','orb_right','sq_expand','rev_fbreak'],['c20_9y'],['random_entry']):
    v=L.acct(p,L.ALL)['days'].values; print('>'.join(p),'1-15',g(v[x1]),'16-30',g(v[x2]),'odd',g(v[i30[::2]]),'even',g(v[i30[1::2]]),'early16',g(v[i16]))
for k,(P,M) in R.items(): m=np.exp(GR(M[:,i30])/100); print(k,'median group: growing',np.median(m).round(3),'share ending above 1 lakh',(m>1).mean().round(4),'share above x8.21',(m>8.21).mean().round(5))
print('== k=4 splits')
for name,(x,y) in {'1-15 -> 16-30':(x1,x2),'16-30 -> 1-15':(x2,x1),'odd -> even':(i30[::2],i30[1::2]),'even -> odd':(i30[1::2],i30[::2]),'early16 -> last30':(i16,i30)}.items():
    P,M=quads(E,R,x)
    for o,f in OBJ.items(): r=int(f(M[:,x]).argmax()); print(name,o,'>'.join(K[i] for i in P[r]),'chosen',g(M[r,x]),'judged',g(M[r,y]))
print('== best n trades a day, hindsight'); 
for n in(1,2,3,5,10):
    out=[]
    for d in L.L30:
        S=sorted({(x['a'],x['z'],round(x['cost'],2)) for b in CB for x in L.legs(b,d) if x['cost']>0},key=lambda x:x[1]); zs=[s[1] for s in S]; prev=[0.]*(len(S)+1)
        for _ in range(n):
            cur=[0.]
            for i,s in enumerate(S): cur.append(max(cur[-1],prev[bisect.bisect_right(zs,s[0]-1,0,i)]+np.log1p(s[2]/100)))
            prev=cur
        out.append((np.exp(prev[-1])-1)*100)
    out=np.array(out); print(n,'fresh',round(out.sum()*1000),'median day',round(np.median(out),1),'log10 grow',round(np.log10(1+out/100).sum(),2),'wo3 fresh',round(np.sort(out)[:-3].sum()*1000))
a=L.acct(['apex_edge','orb_right','sq_expand','rev_fbreak']); T=pd.DataFrame(a['trades']); T['time']=[time.strftime('%H:%M:%S',time.gmtime(9*3600+s)) for s in T.a]
c=['day','time','book','rr','strike','cost','how','peak_bid','t_peak','after10','prem60','vs_avg10','spread_pct','dear_n','dip60','reason']; c=[x for x in c if x in T]
T['mins']=((T.z-T.a)/60).round(1); c.append('mins'); pd.set_option('display.width',250); f=T.how.notna()
print('BEST\n',T.nlargest(10,'cost')[c].round(2).to_string()); print('WORST STRAIGHT\n',T[T.how=='STRAIGHT'].nsmallest(6,'cost')[c].round(2).to_string()); print('WORST DEAR\n',T[T.dear==True].nsmallest(5,'cost')[c].round(2).to_string()); print('GAVE BACK\n',T[(T.cost<=0)&(T.peak_bid>=5)].nlargest(5,'peak_bid')[c].round(2).to_string())
print(T[f].how.value_counts().to_dict(),'by book',T.groupby('book').cost.agg(['size',lambda v:(v<=0).sum(),'mean','sum']).round(2).to_string()); v=a['days']; print('best days',v.nlargest(5).round(1).to_dict(),'share of sum from best 3',round(v.nlargest(3).sum()/v.sum(),2))
WF=pickle.load(open('wf.pkl','rb'))[0]; best=__import__('json').load(open('best_C.json')); base=L.acct(['apex_edge','orb_right']); bt={d:len([t for t in base['trades'] if t['day']==d]) for d in L.L30}
w=csv.writer(open('rules.csv','w',newline='')); w.writerow('idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split())
for s,p in best.items():
    r=L.acct(p)
    for d in L.L30: w.writerow(['HINDSIGHT best group',s,'>'.join(p),d,round(base['days'][d],2),round(r['days'][d],2),len({(t['a'],t['rr'],t['strike']) for t in r['trades'] if t['day']==d}^{(t['a'],t['rr'],t['strike']) for t in base['trades'] if t['day']==d})])
for s,x in WF.items():
    for d,q in zip(L.L30,x): w.writerow(['walk-forward best so far',s,'changes daily',d,round(base['days'][d],2),round(float(q),2),''])
