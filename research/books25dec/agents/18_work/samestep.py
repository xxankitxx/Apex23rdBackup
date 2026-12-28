import pickle,collections as C,sys,os
os.environ['APEX_PORT']='9880'; sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
from apex import config
X=pickle.load(open('ex.pkl','rb'))
for b in('apex_edge','spot_orb45','ts_c20_9y','noise_brk','spot_pb45','t28_fill','t28_fwd','c20_9y','adv_expand'):
    p=config.VARIANTS[b]; gaps=[]
    for d,D in X.items():
        T=sorted(D['books'].get(b,{}).get('trades',[]),key=lambda t:t['t_in'])
        gaps+=[(round(y.get('trigger_t',y['t_in'])-x['t_out'],2),d) for x,y in zip(T,T[1:])]
    g=sorted(gaps); print(b,'cooldown',p.get('cooldown_s','60 default'),'council',p.get('council'),'same step',sum(x[0]<=0 for x in g),'of',len(g),'nearest',g[:4])
# same-second / while-pending collisions among the pair on all days; and how a held first trade blocks
for d,D in X.items():
    A,O=(D['books'].get(b,{}).get('trades',[]) for b in('apex_edge','spot_orb45'))
    for a in A:
        for o in O:
            g=a['trigger_t']-o['trigger_t']
            if abs(g)<5: print('near-tie',d,a['time_in'],a['key'][-8:],a['ret_pct'],'|',o['time_in'],o['key'][-8:],o['ret_pct'],'pullback after range by',round(g,2),'s; range fill wait',o['fill_delay_s'],'pb wait',a['fill_delay_s'])
# simulate pair account over all days with source trades: overlap
