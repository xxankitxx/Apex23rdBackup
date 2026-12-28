"""AVWAP decisions on closed artificial candles only. No historical feed."""
from datetime import datetime
from apex import config
from apex.dashboard_anchors import Anchors
from apex.option_swings import _Day

def example(traded=True):
    d=_Day('token')
    # Same valid 5m bounce off both lines. Only the 1m volume changes.
    for i in range(361):
        px=[102,101,99,101,103,104,104][i//60]
        qty=i+1 if traded or i<300 else 300
        d.observe(i,px,100.,qty,(100.,1e6))
    return d.stage

def test_both_independent_references_survive_to_the_consumer():
    s=example()
    assert s["c5"]["ref"]=="prior" and s["c5"]["follow"]
    assert s["c5_alt"]==dict(s["c5"],ref="today")

def test_one_minute_with_no_volume_is_not_a_follow():
    s=example(False)
    assert s["c5"]["follow"] is False and "c5_alt" not in s
    assert s["miss1"] == "no traded volume"


def test_equal_prices_do_not_accidentally_count_as_below():
    d=_Day('token')
    for i in range(901):
        d.observe(i,100.1,100.1,1+i,(100.1,19))
    assert d.stage["run"]==0 and "c15" not in d.stage
    assert all(r[10]==(0.,0.,0.,0.) for r in d.bars.values())

def test_bounce_reason_for_a_completed_grid_candle():
    d=_Day("t")
    for i in range(361):
        d.observe(i,103.,100.,i+1,(100.,1e6))
    assert d.stage["miss5"]==["09:20","never touched","never touched"]

def test_rounded_line_keeps_full_precision_only_on_ties(tmp_path):
    a=Anchors("2026-12-24",tmp_path,tmp_path,persist=False)
    key="2026-12-29|25000|PE"
    a.closes[a.prev][key]=(100.01,2)
    now=datetime(2026,12,24,10,0,tzinfo=config.IST).timestamp()
    data=lambda px:a.view(now,{key:(100,3)}, {},None,"2026-12-29",a.month,marks={"25000|PE":[px,now]})
    assert data(100)["options"]["25000|PE"][1]==100.
    assert abs(data(100)["exactLines"]["25000|PE"][1]-100.004)<1e-9
    assert not data(101)["exactLines"]
