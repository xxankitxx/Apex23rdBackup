"""Display-only Summit odds. Fixed reference days, no market connection."""
import copy
import json
import pytest
from apex.engine import summit_odds as odds, tradecard

DAY = "2026-12-21"
POS = dict(t_in=0, entry_ask=100., key="A", src="noise_brk", expiry="2026-12-22")
QUOTE = dict(bid=103., ask=103.1, key="A", age=.5)


def test_agreement_does_not_count_the_lead_or_copies():
    from apex import config
    from apex.engine import agree
    from apex.engine.tradecard import leaders
    for helper in (agree,leaders):
        assert all(helper.is_voice(src) for src in odds.SOURCES)
        assert not any(helper.is_voice(name) for name in config.SUMMIT_LIVE_BOOKS+config.SUMMIT_AUXILIARY)


def test_pressure_warnings_do_not_claim_a_sale_or_an_owner_exit():
    from types import SimpleNamespace
    from apex.engine.decision_commentary import summit_commentary
    out={"mode":"HOLDING","hold":{"src":"spot_pb45"},"lines":["Nothing says sell yet. I hold."]}
    summit_commentary(out,dict(exit_plan="premium",pressure_at=55),{},SimpleNamespace())
    assert "premium exit plan" in out["commentary"] and "full position" in out["commentary"]
    assert not out["lines"]


def test_counts_and_sparse_entry():
    table = odds.load()
    assert table["n"] == sum(row["n"] for row in table["books"].values()) == 237
    assert table["won"] == sum(row["won"] for row in table["books"].values()) == 152
    r = odds.chance(DAY, dict(POS,src="spot_pb45"), None, 59.9)
    assert r["source"] == "entry reference" and r["book_won"] == r["book_n"] == 10
    assert r["p"] == round(100*(10+20*152/237)/30,1) < 100
    assert odds.chance(DAY, POS, QUOTE, 0, blackout=True)["p"] is None


@pytest.mark.parametrize("q", [None, {}, dict(QUOTE, key="B"), dict(QUOTE, age=None),
    dict(QUOTE, bid=None, last=110),dict(QUOTE, age=-.01),dict(QUOTE, age=5.01),
    dict(QUOTE, bid=104),dict(QUOTE, ask=float("nan")),dict(QUOTE, bid=0)])
def test_stale_quotes(q):
    r=odds.chance(DAY, POS, q, 60)
    assert r["p"] is None and r["p_show"] is None and r["reason"]


def test_time_source_and_file_boundaries():
    assert odds.chance("2026-12-18",POS,QUOTE,100)["p"] is None
    for t in (-1,1800.01,float("nan")):
        assert odds.chance(DAY,POS,QUOTE,t)["p"] is None
    for p in (dict(POS,src="other"),dict(POS,entry_ask=0),dict(POS,entry_ask=None)):
        assert odds.chance(DAY,p,QUOTE,60)["p"] is None
    assert odds.chance(DAY,POS,QUOTE,60,blackout=True)["p"] is None
    assert odds.chance(DAY,POS,QUOTE,60,table={})["p"] is None
    table=copy.deepcopy(odds.load())
    table["weights"].pop()
    assert odds.chance(DAY,POS,QUOTE,60,table=table)["p"] is None


@pytest.mark.parametrize("src",odds.SOURCES)
def test_bid_order_and_held_limit(src):
    for sec in (60,120,450,1800):
        results=[odds.chance(DAY,dict(POS,src=src),dict(QUOTE,age=5,ask=b+.05,bid=b),sec)
                 for b in (78,88,95,100,105,110,120,150)]
        values=[r["p"] for r in results]
        assert values==sorted(values) and values[0]==values[1]<values[2]<values[-2]==values[-1]
        assert results[0]["clipped"] and results[-1]["clipped"]
        for r in results:
            b=r["band"]
            assert b["lo"] <= r["p"] <= b["hi"] and b["low"]<=b["happened"]<=b["high"]
            json.dumps(r,allow_nan=False)


@pytest.mark.parametrize("seconds,quote",[(0,None),(60,QUOTE),(61,None)])
def test_card_never_falls_back_to_gross_or_rounded_probability(seconds,quote):
    ch=odds.chance(DAY,POS,quote,seconds)
    head=tradecard.headline({"book":POS["src"]},ch,12,seconds)
    assert head["chance"]==head["net_odds"]==ch and head["run"] is None
    assert head["chance_source"]==ch["source"]
