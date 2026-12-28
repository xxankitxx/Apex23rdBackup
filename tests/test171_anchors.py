"""Read-only generated tests. No service, instrument file, or stored history."""
import json
from datetime import datetime

import pytest
from apex import dashboard_anchors as av

DAY = "2026-12-22"
EXP = "2026-12-29"
T = datetime(2026,12,22,10,0,tzinfo=av.config.IST).timestamp()
KEY = EXP+"|25000|CE"
ITEM = dict(id=0,key="NIFTY|OPT|"+KEY,kind="opt",week=0,expiry=EXP,token=1)


def observe(row, stable=True):
    samples, marks = {}, {}
    out = av.observations([ITEM], [row], T, [stable], samples, marks, opened=T-2700)
    return out, samples, marks


@pytest.mark.parametrize("field", ["avg", "ttq"])
def test_prices_are_independent_of_avwap(field):
    row=dict(avg=98.,ttq=50.,ltp=100.,recv_ns=int((T-.3)*1e9),ltt=T-1)
    row[field]=0
    out, samples, marks=observe(row)
    assert marks=={"25000|CE":[100,T-1]}
    assert out[3]==EXP and not out[0] and not samples
    assert not observe(row,False)[2]
    for bad in (dict(ltt=T+5.1),dict(ltt=T-5.01),dict(recv_ns=int((T-5.01)*1e9)),
                dict(recv_ns=int((T+.1)*1e9)),dict(ltp=0.)):
        assert not observe({**row,**bad})[2]


def test_malformed_prior_isolated(tmp_path):
    (tmp_path/"fall_levels.json").write_text(json.dumps({"days":{"bad":{"asof":"2026-12-21",
        "expiry":EXP,"avwap":[]}, "other":{"asof":"2026-12-18","expiry":EXP,
        "avwap":{"25000|CE":[100,1]}}},"next":{"asof":"2026-12-21","expiry":EXP,
        "avwap":{"25000|CE":[200,3]}}}))
    (tmp_path/"observer_close_2026-12-21.json").write_text(json.dumps(
        dict(day="2026-12-21",options=None,future_exp=EXP,future=[200,3])))
    a=av.Anchors(DAY,tmp_path,tmp_path,persist=False)
    data=a.view(T,{KEY:(300,6)}, {},(300,6),EXP,EXP)
    assert data["options"]["25000|CE"]==[300,266.67,250]
    assert data["future"]["previous"]==266.67


def test_invalid_journal_volume_not_a_bar(tmp_path):
    p=tmp_path/"generated.jsonl"
    p.write_text(json.dumps(dict(b=0,h=102,l=90,c=97,v=True))+"\n")
    assert not av.minutes(p,1)


def test_all_eight_swings_confirm_at_fifth_close_and_reset():
    sw = av.OptionSwings()
    keys = [f"{EXP}|{25000+d*step*50}|{side}"
            for side,d in (("CE",-1),("PE",1)) for step in (0,1,2,-1)]
    total = 0.
    for i in range(301):
        px = [100,102,110,102,100,130][i//60]
        total += px
        samples = {key:(j,px,total/(i+1),i+1) for j,key in enumerate(keys)}
        view = sw.update(i+.4,EXP,0,samples)
        if i==299:
            assert all(not r["pivots"] for r in view["rows"].values())
    assert len(view["rows"]) == 8
    for row in view["rows"].values():
        p, = row["pivots"]
        assert (p["kind"],p["known"],p["line"])==("high","09:20",104)
    assert sw.update(301,EXP,1,samples)["rows"]=={}
    assert sw.update(302,"2027-01-05",1,samples)["rows"]=={}

