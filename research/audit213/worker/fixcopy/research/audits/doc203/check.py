"""Reproducibility checks for dated costs, chronology and admissions. No external input required."""
from ledger import *
def check():
    os.environ['APEX_DATA']=str(B/'unit')
    sys.path.insert(0,str(B/'code'))
    from apex.engine.summit_entry import fees as original,funded_buy as solve
    from apex.engine.truefill import _afford
    from apex import config
    n=0
    for d in ['2026-10-19','2026-11-02','2026-12-24']:
        for q in (65,1755,1820,3510,3575):
            for buy in [True,False]:
                assert abs(original(q,q*121.33,buy,d)-fees(q,q*121.33,buy,d))<1e-8;n+=1
        for price in (.05,20.,23.5,32.2,58.4,100.,1900.):
            for cash in (500.,10000.,100000.,220000.):
                assert affordable(cash,price,d)==_afford(cash,price,d);n+=1
    now=1800000000;key1='NIFTY|OPT|2026-12-29|25000|CE'
    def make(row,p):
        return [ns(row),key1,ns(row),[p,p,600,p+.05,600,240.,now],ns(row),
             [[p,600,p+.05,600],[p-.05,550,p+.1,550],[p-.1,500,p+.2,500]],None,None]
    q=quote(make(now,100))
    assert not quote([*make(now,100)[:2],ns(now-6),*make(now,100)[3:]])
    assert sweep(q,600,False)==100 and sweep(q,700,False)<100
    assert sweep(q,1755,True) is None and sweep(q,65,True,now+.2) is None
    dup={**q,'book':[q['book'][0],q['book'][0]]};assert sweep(dup,700,True) is None
    snap={'aqty':[600],'apx':[[100.05,100.1,100.2]],'aq':[[600,550,500]]}
    for cash in (1000,26000,50000,100000,125000,164999,300000):
        native=solve(dict(ask=100.05,id=0),snap,cash,d);ours=order(cash,q,d,now-1)
        if native:assert native[0]==ours[0] and abs(native[1]-ours[1])<1e-8 and ours[2]=='sweep'
        else:assert not ours or ours[2]=='touch'
        n+=1
    m={};tr=[]
    def t(s,e,b,k,r='RANGE'):
        a=now+s;z=now+e
        for j in range(s-1,e+1):m[ns(now+j),key1]=make(now+j,100+j*.1)
        x=dict(key=key1,trigger_t=a-1,t_in=a,t_out=z,book=b,id=k,rr='CE',signal_trig=dict(regime=r,regime_dir=1))
        x['feature']=features(x,m);return x
    tr=[t(1,10,PULL,1),t(4,11,ORB,2),t(11,13,ORB,3)]
    a=estimate(tr,'pair',m,d,'x')
    assert a['valid'] and a['trades']==2 and a['events'][1]['decision']=='busy'
    assert estimate(tr,'orb_aligned',m,d,'x')['trades']==1
    assert estimate(tr,'pair',m,d,'x',.0025)['profit']<a['profit']
    del m[(ns(now+10),key1)]
    assert estimate(tr,'pair',m,d,'x')['profit'] is None
    assert estimate(tr,'pair',m,d,'x')['events'][0]['decision']=='missing sell'
    print('Validated',n,'cash, fee and depth cases and causal timing, overlap, stress, missing prices')
if __name__=='__main__':check()
