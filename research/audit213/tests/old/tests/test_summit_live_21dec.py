"""Live launcher and all-in parallel accounting with a synthetic, private engine."""
import json
import os
from pathlib import Path
import subprocess
import sys
import run_apex
import pytest

ROOT=Path(__file__).resolve().parents[1]


def test_live_launch_only(monkeypatch):
    for key in ("APEX_SUMMIT_FEATURES","APEX_SUMMIT_COMPARISON","APEX_SUMMIT_LIVE"):
        monkeypatch.delenv(key,raising=False)
    assert run_apex.child_env("live")["APEX_SUMMIT_LIVE"]=="entry_plan_pressure"
    for mode in ("replay","sim"):
        assert "APEX_SUMMIT_LIVE" not in run_apex.child_env(mode)
    monkeypatch.setenv("APEX_SUMMIT_COMPARISON","entry")
    assert "APEX_SUMMIT_LIVE" not in run_apex.child_env("live")


@pytest.mark.parametrize("scenario",["fallback","decline","keep","expiry"])
def test_paper_feed_integration(tmp_path,monkeypatch,scenario):
    for key in list(os.environ):
        if key.startswith("APEX_"):
            monkeypatch.delenv(key)
    env=run_apex.child_env("live",str(tmp_path))
    env.update(APEX_RESEARCH=str(tmp_path/"research"),APEX_PORT="32764")
    subprocess.run([sys.executable,"-B","-c",
        "import sys; from tests.test_summit_live_21dec import exercise; exercise(sys.argv[1])",scenario],
        cwd=ROOT,env=env,check=True,timeout=90)


def setup_history(ctx,key,scenario):
    """Only market inputs are synthetic. Leave filters and policy order untouched."""
    from apex.engine.summit_entry import EntryTape, Frame
    now=ctx["now_s"]
    mate=key[:-2]+"PE"
    o,opp=(ctx["by_key"][k] for k in (key,mate))
    i=o["id"]
    snap=ctx["entry_snap"]
    snap["depth_ns"][i]=int((now-.1)*1e9)
    for price,qty,field in (("apx","aq","ask"),("bpx","bq","bid")):
        snap[price][i][0]=o[field]
        snap[qty][i][0]=5000
        snap[qty+"ty"][i]=5000  # the independent top quote agrees with visible size
    move=-.002 if scenario=="decline" else .002
    ctx["summit_peers"]=dict(bank=move,fin=move,basket=0.,coverage=1.)
    tape=ctx["entry_tape"]=EntryTape()
    for sec in range(int(now)-1500,int(now)):
        # Three-minute revaluations have no headroom on a static tape.
        # In the final seconds the call loses ground while the put rises.
        tape.frames[sec]=Frame(sec,25244.,{key:(o["bid"]+2,o["ask"]+2,o["iv"]),
                                         mate:(opp["bid"]-2,opp["ask"]-2,opp["iv"])})


def exercise(scenario="fallback"):
    from apex import config
    assert config.FILL_NEXT_PRINT
    from tests import test_wp2
    os.environ["APEX_DATA"]=config.DATA_DIR
    config.FILL_NEXT_PRINT=True
    from apex.engine import conductor,learning,paper,summit
    from apex.engine.summit_policy import ManagedSummit
    from apex.engine.summit_entry import EntryTape
    assert Path(config.DATA_DIR).resolve()!=(ROOT/"data").resolve()
    assert not config.validate() and config.PAPER_ONLY and config.SUMMIT_LIVE_PARALLEL
    assert set(config.SUMMIT_AUXILIARY).isdisjoint(learning.challengers(dict(champion="conductor",retired=[])))
    state=learning.load_state()
    state["champion"]="conductor"
    learning.load_state=lambda:state
    test_wp2.EXP="2026-12-22"
    expiry = scenario == "expiry"
    day = test_wp2.EXP if expiry else "2026-12-21"
    if expiry:
        scenario = "keep"
    Path(learning.STATE).parent.mkdir(parents=True,exist_ok=True)
    Path(learning.STATE).write_text('{"champion":"conductor"}',"utf8")
    run_apex.summit_preflight(day)
    rig=test_wp2.Rig("entry151live",day)
    if expiry:
        write = rig.write
        def with_depth(f):
            write(f)
            r = rig.t.rows
            for i in rig.opt.values():
                r["bqty"][i] = r["aqty"][i] = 5000
                r["depth_ns"][i] = int(rig.now*1e9)
                for price,qty,field in (("apx","aq","ask"),("bpx","bq","bid")):
                    r[price][i,0] = r[field][i]
                    r[qty][i,0] = 5000
        rig.write = with_depth
    try:
        rig.warm(25240.)
        eng=rig.eng
        assert eng.champion=="conductor" and type(eng.conductor) is ManagedSummit
        assert eng.conductor.features=={"entry","plan","pressure"}
        assert type(eng.shadow_conductors["trial_summit"]) is conductor.AdaptiveConductor
        assert eng.shadow_conductors["trial_entry"].features=={"entry"}
        assert eng.shadow_conductors["trial_plan_pressure"].features=={"plan","pressure"}
        assert isinstance(eng.summit_entry,EntryTape)
        assert "summit_turn" in eng.books and "edge_clock" not in eng.books
        assert all(x["active"] for x in eng._conductor_view()["parallel"])
        names=config.SUMMIT_LIVE_BOOKS
        assert all(eng._is_priority_book(k) for k in names)
        assert not eng._is_priority_book("summit_turn")
        assert len(set(id(eng.books[k]) for k in names))==4
        src=eng.books[summit.BRK]
        key=f"NIFTY|OPT|{test_wp2.EXP}|25200|CE"
        if scenario!="fallback":
            setup_history(eng.ctx,key,scenario)
        paper.request_entry(src,eng.ctx,eng.ctx["by_key"][key],"NOISE brk")
        def step_all():
            eng._conductor_step(eng.ctx)
            for k in names[1:]:
                eng.shadow_conductors[k].step(eng.books[k],eng.books,eng.ctx)
        step_all()
        trigger=src.ctl["pending_entry"]["t"]
        managed=("conductor","trial_entry")
        for k in managed:
            sc=eng.conductor if k=="conductor" else eng.shadow_conductors[k]
            reading=sc._entry_notes[summit.BRK,key,trigger]
            assert reading["action"]==scenario,reading
            if scenario!="fallback":
                assert reading["paths"]>=6 and reading["units"]>0
        taken={k for k in names if eng.books[k].ctl.get("owner")}
        expected=set(names)-set(managed) if scenario=="decline" else set(names)
        assert taken==expected
        assert all(eng.books[k].ctl["owner"]["book"]==summit.BRK for k in taken)
        assert all(not eng.books[k].pos for k in names)
        for k in set(managed) & taken:
            assert eng.books[k].ctl["owner"]["entry_model"]["action"] == scenario
        eng._shadow_save_t=eng.now_s  # keep ordinary research writes throttled
        rig.step(25241.,30)
        assert {k for k in names if eng.books[k].pos}==expected
        # Read from the engine's own async save, before any explicit save.
        assert paper.save_flush()
        actual=paper.load_books(day)
        assert actual and {k for k in names if actual[k].pos}==expected
        assert not eng._err_t,eng._err_t
        if scenario=="decline":
            assert all(eng.books[k].capital==config.START_CAPITAL and not eng.books[k].trades for k in managed)
            return
        for k in names:
            b=eng.books[k]
            assert b.pos,(k,b.ctl,b.trades)
            assert b.pos["t_in"]>trigger and b.pos["trigger_t"]==trigger
            assert b.pos["qty"]==int(100000//(65*b.pos["entry"]))*65
            assert b.pos["live_buy"]["book"]==k
            if expiry:
                assert b.pos["funded"]["qty"] > 0 and b.pos["funded"]["unused"] >= 0
            else:
                assert b.pos["funded"]["missing"]
        paper.save_books(eng.books,day,full=True)
        restored=paper.load_books(day)
        for k in names:
            assert restored[k].pos["live_buy"]==eng.books[k].pos["live_buy"]
            assert restored[k].pos["key"]==key
            assert restored[k].pos.get("exit_plan")==eng.books[k].pos.get("exit_plan")
        assert not src.pos.get("live_buy")
        before = dict(eng.books["conductor"].pos)
        eng.publish()
        assert eng.books["conductor"].pos == before
        snap=json.loads(eng.blob.read()[1])
        assert snap["pos"]["win_chance"]["source"]=="entry reference"
        assert snap["pos"]["entry_model"]["action"]==scenario
        assert snap["voice"]["summit"] and snap["conductor"]["inputs"]["tape"]
        assert "original Summit" not in snap["voice"]["commentary"]
        from apex.engine import indpanel
        indpanel.LIVE_DIR=str(Path(config.DATA_DIR)/"cards")
        Path(indpanel.LIVE_DIR).mkdir(exist_ok=True)
        eng._tc_key=None
        eng._tradecard_feed(eng.now_s,True)
        path=Path(indpanel.LIVE_DIR)/indpanel.live_name("trade_card")
        assert json.loads(path.read_bytes())["headline"]["net_odds"]==snap["pos"]["win_chance"]
        if scenario=="keep":
            exercise_gap(rig,names,key)
            eng=exercise_restart(rig,names,key)
            src=eng.books[summit.BRK]
        assert not eng._err_t,eng._err_t
        if scenario=="fallback":
            # A peer failure on the same step as a source close must not strand any account.
            def broken(*args):
                raise ValueError("synthetic registry change")
            eng.summit_peers.update=broken
            eng.summit_clock.observe=broken
        def close_source(ctx):
            o=ctx["by_key"][key]
            paper.close_trade(src,ctx,o["bid"],"TEST close",o)
        if scenario=="fallback":
            # As in production the source closes inside the same quote frame as its copies.
            run=eng.run_books
            def close_then_run(ctx):
                close_source(ctx)
                run(ctx)
            eng.run_books=close_then_run
            rig.step(25241.)
            assert eng.ctx["summit_peers"]=={}
            assert set(eng._err_t)=={"summit clock","summit peers"},eng._err_t
        else:
            close_source(eng.ctx)
            step_all()
        for k in names:
            b=eng.books[k]
            assert not b.pos and b.trades[-1]["live_sell"]["book"]==k
            assert ("entry_model" in b.trades[-1])==(k in ("conductor","trial_entry"))
        view = eng._conductor_view()["parallel"]
        assert len(view)==4
        if expiry:
            assert all(x["funded_net"] is not None for x in view), view
            for k in names:
                saved_net = eng.books[k].trades[-1]["funded"]
                assert saved_net["balance"] == round(100000 + saved_net["net"], 2)
        else:
            assert all(x["funded_net"] is None for x in view)
        paper.save_books(eng.books,day,full=True)
        saved=json.loads((Path(config.PAPER_DIR)/(day+".json")).read_bytes())
        sys.path.insert(0,str(ROOT/"research/audits/doc151"))
        import live
        summary,trades=live.price(saved,{})
        assert len(trades)==4
        if expiry:
            assert all(z["status"]=="priced" for z in summary), summary
            assert [z["net"] for z in summary]==[z["funded_net"] for z in view]
            assert len({z["net"] for z in summary})==1 and summary[0]["charges"]>0
            snap = saved["conductor"]["trades"][0]["live_sell"]
            snap["top_qty"]=1
            assert "net" not in live.price(saved,{})[0][0]
        else:
            assert all("net" not in z for z in summary),summary
        assert "Original Summit" in live.render(day,summary)
        saved["conductor"]["trades"][0].pop("live_buy")
        assert "net" not in live.price(saved,{})[0][0]
        assert all(k in paper.load_books(day) for k in names)
    finally:
        rig.close()


def exercise_gap(rig,names,key):
    eng=rig.eng
    # A reconnect can clear both underlying rows before the next option print.
    rig.now+=.2
    rig.write(25241.)
    for i in (rig.fut,rig.spot):
        for f in ("ltp","bid","ask","recv_ns"):
            rig.t.rows[f][i]=0
    eng.step()
    eng.publish()
    gap=json.loads(eng.blob.read()[1])
    assert eng.guard.on and gap["conductor"]["inputs"]["paused"]
    assert gap["spot"] is None and gap["fut"] is None and gap["voice"] is None
    assert gap["pos"]["win_chance"]["p"] is None
    assert all(eng.books[k].pos["key"]==key for k in names)
    rig.step(25241.,230)
    eng.publish()
    resumed=json.loads(eng.blob.read()[1])
    assert not eng.guard.on and not resumed["conductor"]["inputs"]["paused"]
    assert resumed["pos"]["win_chance"]["p"] is not None
    assert all(eng.books[k].pos["key"]==key and not eng.books[k].trades for k in names)


def exercise_restart(rig,names,key):
    """Arm pressure on a losing bid, then discard in-memory state during the five-second wait."""
    from apex.engine import paper
    from apex import engine_main
    eng=rig.eng
    previous=eng.conductor.step
    def opposing_turn(cb,books,ctx):
        turn=books["summit_turn"]
        old=turn.pos
        try:
            turn.pos=dict(t_in=ctx["now_s"],rr="PE",key=key[:-2]+"PE")
            return previous(cb,books,dict(ctx,summit_peers=dict(bank=-.002,fin=-.001)))
        finally:
            turn.pos=old
    eng.conductor.step=opposing_turn
    eng._shadow_save_t=eng._exit_sig_t=eng.now_s
    rig.step(25240.)
    assert eng.books["conductor"].pos.get("pressure_at")==eng.now_s
    assert not eng._err_t,eng._err_t
    assert paper.save_flush()
    disk=paper.load_books(eng.day)
    assert disk["conductor"].pos["pressure_at"]==eng.now_s
    for k in names:
        assert disk[k].pos["key"]==key
        assert disk[k].pos["live_buy"]==eng.books[k].pos["live_buy"]
        assert disk[k].pos["funded"]==eng.books[k].pos["funded"]
    # New engine, same private table and on-disk books. No stop_path or
    # explicit synchronous save before recovery, as with a process loss.
    for obj in ("eplog","watch","ideas","ledger","missed"):
        close=getattr(getattr(eng,obj,None),"close",None)
        if close:
            close()
    new=rig.eng=engine_main.Engine(rig.t,rig.blob,"sim")
    new.load_registry()
    rig.step(25241.)
    assert new.guard.on
    for k in names:
        assert new.books[k].pos["t_in"]==disk[k].pos["t_in"]
        assert new.books[k].pos["live_buy"]==disk[k].pos["live_buy"]
    rig.step(25241.,230)
    assert not new.guard.on and not new._err_t,new._err_t
    assert "pressure_at" not in new.books["conductor"].pos
    assert all(new.books[k].pos["key"]==key and not new.books[k].trades for k in names)
    return new
