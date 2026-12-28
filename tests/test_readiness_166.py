"""Fault injection and generated quotes. Does not use recorded trading inputs."""
from datetime import date
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import numpy as np
import run_apex

from apex import breadth_live, config, feed_breeze
from apex.engine import paper, summit_entry, summit_net, summit_readiness
from apex.engine.levels import Pressure
from apex.engine_main import Engine


DAY = "2026-12-22"


def test_expiry_iv_matches_unabridged_per_second_calculation():
    from apex.engine.council import LiveDay
    from apex.engine.council.c20_9x import LiveStrategy
    # Same-day late start, missing minutes, a midpoint tie, then a band expansion.
    n = 1900
    d = LiveDay.__new__(LiveDay)
    d.K = np.array([100.,100.,150.,150.])
    d.col = {(k,s):2*j+i for j,k in enumerate((100,150,200)) for i,s in enumerate(("CE","PE"))}
    d._strike_source = d._iv_reading = None
    d.fwd = np.full(n,np.nan)
    d.spot = d.fwd.copy()
    d.spot[810:] = 125.
    d.fwd[830:] = 150+48*np.sin(np.arange(n-830)/7)
    d.iv = np.random.default_rng(166).uniform(9,22,(n,6)).astype("f4")
    d.iv[961:1007,:] = np.nan
    d.iv[::17,1] = np.nan
    def state():
        return SimpleNamespace(_ivl=-1,_q2=0.,_qn=0,r=dict(IZ_AVG=30,IZ_W=300),
                    dW=np.full(n,np.nan),_ivr=np.full(n,np.nan),_ivs=np.full(n,np.nan),
                    cs2=np.zeros(n),cn=np.zeros(n,dtype=int))
    actual, other, ref = state(),state(),state()
    for i in (800,810,812,900,996,1001,1301,1500,1888,1899):
        d.i=i
        if i==1301:
            d.K=np.append(d.K,[200.,200.])
        LiveStrategy._ivz_upto(actual,i,d)
        LiveStrategy._ivz_upto(other,i,d)
        for j in range(ref._ivl+1,i+1):
            price = d.fwd[j] if np.isfinite(d.fwd[j]) else d.spot[j]
            if np.isfinite(price):
                ks = np.unique(d.K)
                k = int(ks[np.argmin(np.abs(ks-price))])
                ref._ivr[j]=.5*(float(d.iv[j,d.col[k,"CE"]])+float(d.iv[j,d.col[k,"PE"]]))
            s=ref._ivr[max(0,j-29):j+1]
            if np.isfinite(s).any():
                ref._ivs[j]=s[np.isfinite(s)].mean()
            if j>=600:
                ref.dW[j]=ref._ivs[j]-ref._ivs[j-300]
            if np.isfinite(ref.dW[j]):
                ref._q2+=ref.dW[j]*ref.dW[j]
                ref._qn+=1
            ref.cs2[j],ref.cn[j]=ref._q2,ref._qn
        ref._ivl=i
    assert actual._qn>0
    for key in ("_ivr","_ivs","dW","cs2","cn"):
        for b in (actual,other):
            np.testing.assert_array_equal(getattr(ref,key),getattr(b,key))


def test_login_redirect_local_only(monkeypatch,tmp_path,capsys):
    monkeypatch.setattr(config,"SECRETS_DIR",str(tmp_path))
    p=tmp_path/"breeze.json"
    p.write_text(json.dumps(dict(api_key="dummy",api_secret="dummy",session_token="old")))
    monkeypatch.setattr(run_apex.webbrowser,"open",lambda url:True)
    monkeypatch.setattr(run_apex.getpass,"getpass",lambda _: "https://example.invalid/?API_Session=a%2Bb-9&x=2")
    run_apex.cmd_session("")
    assert json.loads(p.read_bytes())["session_token"]=="a+b-9"
    text=capsys.readouterr().out
    assert "dummy" not in text and "a+b-9" not in text
    assert "already open" in text and "reconnects by itself" in text and "not started yet: run" in text
    assert run_apex.session_value("apiSession=x-y_z")=="x-y_z"
    assert run_apex.session_value(" abc== ")=="abc=="
    before=p.read_bytes()
    for bad in ("", "https://example.invalid/?code=4","api_session=","a b"):
        monkeypatch.setattr(run_apex.getpass,"getpass",lambda _,x=bad:x)
        with pytest.raises(SystemExit):
            run_apex.cmd_session("")
        assert p.read_bytes()==before


def test_recording_status_survives_feed_restart(monkeypatch):
    monkeypatch.setattr(feed_breeze,"log",lambda _:None)
    fields={"rec_dropped":2,"packet_errors":3}
    f=SimpleNamespace(t=SimpleNamespace(c=fields.get,set=fields.__setitem__),
                      rec=SimpleNamespace(th=SimpleNamespace(is_alive=lambda:False),dropped=2,
                                          q=SimpleNamespace(qsize=lambda:13)),bad_packets=1)
    for _ in range(2):
        feed_breeze.BreezeFeed._record_health(f)
    assert fields==dict(rec_state=-1,rec_dropped=4,rec_backlog=13,packet_errors=4)


def test_option_cache_refreshes_age_iv_and_session():
    from apex.table import ROW_DTYPE
    raw=np.zeros(1,dtype=ROW_DTYPE)
    raw["ltp"]=100
    raw["ltt"]=100
    raw["bid"]=99.95
    raw["ask"]=100.05
    raw["recv_ns"]=100000000000
    o=dict(id=0,key="held",expiry=DAY,strike=25200,rr="PE")
    e=SimpleNamespace(opts=[o],greek={0:dict(iv=13.)},t=SimpleNamespace(now_ns=lambda:101000000000),
                      _session_open_epoch=lambda:80)
    def row():
        return Engine.option_rows(e,raw)[0]
    r=row()
    assert r["age"]==1.
    r["delta"]=42
    raw["recv_ns"]=100900000000
    assert row()["age"]==.1 and row()["delta"] is None
    e.greek[0].update(iv=12.5)
    assert row()["iv"]==12.5
    e._session_open_epoch=lambda:101
    assert row()["age"]>1e6


def test_independent_receipt_time_invalidates_optimistic_age():
    ctx,o,pos=market()
    b=paper.Book("conductor",{},DAY)
    for ns in (99000000000,102000000000,0,float("nan")):
        ctx["entry_snap"]["recv_ns"]=[ns]
        assert summit_net.buy(b,ctx,o,pos)["missing"]


def market():
    snap = dict(ask=[100], aqty=[5000], apx=[[100]], aq=[[5000]], bqty=[5000],
                bpx=[[99.95]], bq=[[5000]], depth_ns=[101000000000])
    return (dict(now_s=101., entry_snap=snap),
            dict(id=0, key="held", age=.1, bid=99.95, ask=100.),
            dict(key="held", t_in=101., trigger_t=100.))


def test_two_lots_schedules_round_trip_and_cost_carry():
    ctx, o, pos = market()
    b = paper.Book("conductor", {}, DAY)
    b.pos = pos
    entry = pos["funded"] = summit_net.buy(b, ctx, o, pos)
    assert entry["qty"] == 975 and entry["unused"] >= 0
    assert entry["buy_fee"] == pytest.approx(1.18*(20+.0003563*97500)+.00003*97500)
    b = paper.Book.from_json(json.loads(json.dumps(b.to_json())))
    ctx["now_s"] = 105.
    o.update(bid=90., ask=90.05)
    ctx["entry_snap"].update(bpx=[[90.,89.]], bq=[[650,325]], depth_ns=[105000000000])
    sale = summit_net.sell(b, ctx, o, b.pos)
    proceeds = 90*650 + 89*325
    fees = entry["buy_fee"] + 1.18*(20+.0003563*proceeds)+.0015*proceeds
    assert sale["balance"] == round(100000+proceeds-97500-fees,2)
    assert sale["net"] == round(proceeds-97500-fees,2)
    b.trades.append({"funded":sale})
    ctx,o,pos = market()
    again = summit_net.buy(b,ctx,o,pos)
    assert again["start"] == sale["balance"] and again["qty"] == 845
    assert b.capital == config.START_CAPITAL
    b.trades[-1]["adjustment"] = "recovery"
    assert summit_net.buy(b,ctx,o,pos)["missing"] == "earlier balance"


def test_expensive_ladder_fee_limit_and_small_price():
    ctx,o,pos = market()
    snap = ctx["entry_snap"]
    snap.update(apx=[[100.,200.]], aq=[[65,910]])
    q, avg, fee = summit_entry.funded_buy(o,snap,100000,DAY)
    assert q == 520 and q*avg+fee <= 100000 and q*avg+fee+65*200 > 100000
    snap.update(aq=[[65,845]])
    assert summit_entry.funded_buy(o,snap,100000,DAY) is None
    snap.update(aq=[[2000000]], apx=[[.05]], aqty=[2000000])
    o["ask"] = .05
    q, avg, fee = summit_entry.funded_buy(o,snap,100000,DAY)
    assert q*avg+fee <= 100000
    more = q+65
    assert more*avg+summit_entry.fees(more,more*avg,True,DAY)>100000


@pytest.mark.parametrize("case",["late","stale","before","thin","crossed","wrong","blackout","nan","future"])
def test_net_coverage_does_not_restart_with_gross(case):
    ctx,o,pos = market()
    b = paper.Book("conductor",{},DAY)
    pos["funded"] = summit_net.buy(b,ctx,o,pos)
    ctx["now_s"] = 102.
    snap = ctx["entry_snap"]
    if case=="late": pos["late_source_exit"]=True
    if case=="stale": o["age"]=7.
    if case=="before": pos["exit_trigger_t"]=101.5
    if case=="thin": snap["bqty"]=[910]
    if case=="crossed": o["ask"]=99.
    if case=="wrong": o["key"]="other"
    if case=="blackout": ctx["blackout"]=dict(on=True)
    if case=="nan": snap["bq"]=[[float("nan")]]
    if case=="future": snap["depth_ns"]=[103000000000]
    sale = summit_net.sell(b,ctx,o,pos)
    assert "missing" in sale and "balance" not in sale
    b.trades.append(dict(funded=sale))
    assert summit_net.buy(b,*market()) == {"missing":"earlier balance"}


def test_strict_load_never_quarantines_or_overwrites(tmp_path,monkeypatch):
    monkeypatch.setattr(config,"PAPER_DIR",str(tmp_path))
    assert paper.load_books(DAY,strict=True) is None
    path = tmp_path / (DAY+".json")
    path.write_bytes(b'{"bad":')
    with pytest.raises(RuntimeError,match="Original file retained"):
        paper.load_books(DAY,strict=True)
    assert path.read_bytes() == b'{"bad":'
    monkeypatch.setattr(paper,"save_flush",lambda:False)
    with pytest.raises(RuntimeError,match="outstanding"):
        paper.load_books(DAY,strict=True)


def test_same_day_missing_policy_or_bad_position(monkeypatch):
    saved = {}
    for name in (*summit_readiness.FEATURES,"summit_turn"):
        monkeypatch.setitem(config.VARIANTS,name,dict(conductor=True))
        saved[name]=paper.Book(name,config.VARIANTS[name],DAY)
    summit_readiness.check_restored(DAY,saved)
    saved["trial_entry"].pos = dict(key="bad",qty=1,entry=100,lots=1)
    with pytest.raises(ValueError,match="position"):
        summit_readiness.check_restored(DAY,saved)
    del saved["trial_entry"]
    with pytest.raises(ValueError,match="trial_entry"):
        summit_readiness.check_restored(DAY,saved)


def test_stop_checkpoint_waits_for_previous_writer():
    calls = []
    prev = SimpleNamespace(join=lambda timeout:calls.append("join"),is_alive=lambda:False)
    def save():
        calls.append("warm")
        e._warm_writer = prev
    e = SimpleNamespace(_summit_saver=prev,_warm_writer=prev,day_is_over=lambda:False,
                        summit_tape=SimpleNamespace(k=1,save=lambda _:not calls.append("summit")),
                        _save_warm=save)
    Engine._finish_checkpoints(e)
    assert calls==["join","summit","join","warm","join"]
    calls.clear()
    prev.is_alive=lambda:True
    Engine._finish_checkpoints(e)
    assert calls==["join","join"]


def test_observer_supervisor_retries_child_only(monkeypatch):
    calls=[]
    def child(*args):
        calls.append("child")
        if len(calls)<5:
            raise RuntimeError("must stay private")
    monkeypatch.setattr(breadth_live,"launch",child)
    monkeypatch.setattr(feed_breeze,"log",lambda msg: pytest.fail(msg) if "private" in msg else None)
    stop=SimpleNamespace(is_set=lambda:False, wait=lambda delay:calls.append(delay))
    feed=SimpleNamespace(day=config.now_ist().date().isoformat(),breeze=None,_breadth_stop=stop)
    feed_breeze.BreezeFeed._observe_breadth(feed)
    assert calls==["child",3,"child",6,"child"]


def test_chain_pairing_and_times(tmp_path,monkeypatch):
    from tests.test_wp1 import _fake_feed
    monkeypatch.setattr(config,"DATA_DIR",str(tmp_path))
    monkeypatch.setattr(feed_breeze,"log",lambda *_:None)
    exp=config.now_ist().date()            # an expiry that is never in the past on the day the test runs
    contracts = [{"strike_price":25000+50*i,"open_interest":100,"expiry_date":exp.strftime("%d-%b-%Y").upper()} for i in range(6)]
    f=_fake_feed({"call":{"Success":contracts},"put":{"Success":contracts}})
    f.w0=exp
    f.poll_chain()
    assert f.t.c("chain_version")==1
    file=Path(tmp_path)/"chain_latest.json"
    good=json.loads(file.read_bytes())
    assert good["pair_skew_s"]>=0 and len(good["oi"])==6
    p=Pressure()
    p._load(good["received_ns"]["put"],good["received_ns"]["put"])
    assert p.view(25000)["pair_skew_s"]==good["pair_skew_s"]
    for put in ([dict(r,strike_price=r["strike_price"]+500) for r in contracts],
                contracts+[contracts[0]], [dict(contracts[0],open_interest=-1)]+contracts[1:],
                [dict(contracts[0],right="call")]+contracts[1:],
                [dict(contracts[0],expiry_date="29-Dec-2099")]+contracts[1:]):
        f=_fake_feed({"call":{"Success":contracts},"put":{"Success":put}})
        f.w0=exp
        f.poll_chain()
        assert f.t.c("chain_version")==0 and json.loads(file.read_bytes())==good


def test_a_half_line_that_was_no_trade_never_blocks_a_second_restart(tmp_path, monkeypatch):
    """23 Dec review: the first restart ends the half line with a newline; the second one refused the start."""
    from datetime import date
    from apex import config
    from apex.engine import summit_readiness as R
    monkeypatch.setattr(config, "PAPER_DIR", str(tmp_path))
    p, day = tmp_path / "conductor_2026-12-24.jsonl", date(2026, 12, 24)
    half = '{"t": 1.0, "time": "09:01:00", "event": "flat", "why": "no elig'
    whole = '{"t": 2.0, "time": "09:02:00", "event": "flat", "why": "x"}\n'
    for text in (half, half + "\n" + whole):
        p.write_text(text, encoding="utf-8")
        R._check_first_start(day)
    p.write_text(half.replace("flat", "entry") + "\n" + whole, encoding="utf-8")
    with pytest.raises(ValueError):
        R._check_first_start(day)
