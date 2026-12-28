"""An account never books an offer its book's last print has already passed. Constructed quotes only; no data is read or written."""
import importlib.util,random
import pytest
from apex import config
from apex.engine import truefill as new
from apex.engine.summit_entry import fees
_s=importlib.util.spec_from_file_location('apex.engine.truefill_before','D:/ApexOptions/research/ui30/doc195/25_work/tree_before/apex/engine/truefill.py')
old=importlib.util.module_from_spec(_s); _s.loader.exec_module(old)
DAY,LOT='2026-12-29',config.LOT_SIZE; KEY='NIFTY|OPT|2026-12-29|25000|CE'
def market(asks,last,age=.1,now=101.,depth=100.9):
    q=dict(key=KEY,id=0,bid=asks[0][0]-.3,ask=asks[0][0],age=age,ltp=last); s=int(depth*1e9)
    snap=dict(depth_ns=[s],recv_ns=[s],aqty=[asks[0][1]],bqty=[500],apx=[[p for p,_ in asks]],aq=[[n for _,n in asks]],bpx=[[asks[0][0]-.3]],bq=[[500]])
    return dict(now_s=now,by_key={KEY:q},entry_snap=snap),q,dict(key=KEY,id=0,entry=last,trigger_t=100.,t_in=now,qty=LOT)
def test_shipped_off(): assert config.FILL_FLOOR_FROM=='9999-12-31'
def test_off_gives_the_same_answer_as_today():
    r=random.Random(195); seen=set()
    for _ in range(4000):
        a=round(r.uniform(5,300),2); asks=[(round(a+.05*i,2),r.choice([65,650,5000])) for i in range(5)]
        ctx,q,pos=market(asks,round(a*r.uniform(.95,1.05),2),age=r.choice([.1,2.,9.]),depth=r.choice([100.9,99.])); cash=r.choice([900.,3e4,1e5,3e5]); w0,w1=[],[]
        if r.random()<.1: ctx['blackout']={'on':True}
        x=old.buy(ctx,q,pos,cash,DAY,w0); assert x==new.buy(ctx,q,pos,cash,DAY,w1) and w0==w1; seen.add(x and x[3])
    assert seen=={None,'sweep','touch','ltp'}
@pytest.fixture
def on(monkeypatch): monkeypatch.setattr(config,'FILL_FLOOR_FROM','2026-12-28')
def test_print_above_the_offer_is_what_is_paid(on):
    ctx,q,pos=market([(171.55,5000)],173.45)                                   # 23 Dec 09:33:48: next offer was 173.45
    assert old.buy(ctx,q,pos,1e5,DAY)[1]==171.55
    qty,px,fee,basis=new.buy(ctx,q,pos,1e5,DAY); assert (px,basis)==(173.45,'sweep') and qty%LOT==0
    assert fee==pytest.approx(fees(qty,qty*px,True,DAY)) and qty*px+fee<=1e5<(qty+LOT)*px+fees(qty+LOT,(qty+LOT)*px,True,DAY)
def test_same_for_the_best_offer_when_the_ladder_is_thin(on):
    ctx,q,pos=market([(182.55,65)],184.5); assert new.buy(ctx,q,pos,1e5,DAY)[1::2]==(184.5,'touch')
def test_print_below_or_at_the_offer_changes_nothing(on):
    for last in (100.,99.,60.): ctx,q,pos=market([(100.,5000)],last); assert new.buy(ctx,q,pos,1e5,DAY)==old.buy(ctx,q,pos,1e5,DAY)
def test_dearer_full_walk_is_kept(on):
    ctx,q,pos=market([(100.,65),(101.,5000)],100.2); assert new.buy(ctx,q,pos,1e5,DAY)==old.buy(ctx,q,pos,1e5,DAY)   # the walk already costs more than the print
def test_no_quote_or_guard_is_as_before(on):
    ctx,q,pos=market([(100.,5000)],103.,age=9.); assert new.buy(ctx,q,pos,1e5,DAY)==old.buy(ctx,q,pos,1e5,DAY)
def test_unaffordable_at_the_print_is_refused(on):
    ctx,q,pos=market([(100.,5000)],110.); assert old.buy(ctx,q,pos,LOT*105.,DAY) and new.buy(ctx,q,pos,LOT*105.,DAY) is None
def test_earlier_sessions_stay_as_recorded(on):
    ctx,q,pos=market([(171.55,5000)],173.45); assert new.buy(ctx,q,pos,1e5,'2026-12-24')==old.buy(ctx,q,pos,1e5,'2026-12-24')
def test_sales_are_untouched(on):
    ctx,q,pos=market([(100.,5000)],103.); pos.update(exit_trigger_t=100.5); assert new.sell(ctx,q,pos,98.)==old.sell(ctx,q,pos,98.)
