from lib import *
P=g[(g.ep_type=='SPOT-PULLBACK')].sort_values('trigger_t').drop_duplicates('setup'); o=[]
gap,req,d20=[g[g.book==b].groupby('setup').size() for b in('t28_gap','t28_req','t28_dur20')]
for day,z in P.groupby('day'):
    M=Day2(day)
    for r in z.itertuples():
        i=M.D.sec(r.trigger_t); d=1 if r.rr=='CE' else -1; a,b=M.legs(i,d); k=M.D.ix.get(B.key(r)); x=M.gr(k,int(r.strike),r.rr,i); bd=M.band(r.rr,i)
        o.append((day,r.time_in,r.book,r.setup in gap,r.setup in req,r.setup in d20,(b-a)/60,M.room(x,i),bd and bd['K'],r.strike,abs(r.delta_in),abs(x['delta'])))
o=pd.DataFrame(o,columns='day t book gap req d20 mins room bandK K dl dlc'.split()); o.to_csv('pcand.csv',index=False)
print(len(o),'in gap',o.gap.sum(),'| delta err',(o.dl-o.dlc).abs().median().round(3))
q=o[o.gap]; print('dur20: rule>=20 agrees with book',((q.mins>=20)==q.d20).mean().round(3)); print('room agrees',((~q.room)==q.req).mean().round(3))
q=o[o.gap&(o.book!='t28_d46')]; print('band strike same',(q.bandK==q.K).mean().round(3)); print(o[~o.gap].to_string())
