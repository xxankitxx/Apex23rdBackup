"""23 Dec evening (docs/187, research/live23dec): the pair account inside the WHOLE engine, for day 2026-12-24.

Two parts. (1) In this process, the engine as a replay or a simulator builds it (no launcher settings): the pair
is the live account, a Pullback signal is taken by all four pair accounts and left with the source, and conductor_pp
leaves an Opening-range trade on Pullback's premium target and on its stop. (2) In a private child process with the
LAUNCHER's own settings (run_apex.child_env("live"), as the engine is started every morning): start-up readiness for
the old shape on 23 Dec and the new shape on 24 Dec, wrong shapes refused, the eight accounts, the panel rows with
their labels, a signal the old account refuses, journals, the one-a-minute path line, and a restart in mid-trade.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import run_apex
from apex import config

ROOT = Path(__file__).resolve().parents[1]
DAY, BEFORE, EXP = "2026-12-24", "2026-12-23", "2026-12-29"
KEY = f"NIFTY|OPT|{EXP}|25200|CE"
PAIRS = ("conductor", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")
OLDS = ("conductor_y23", "trial_summit", "trial_plan_pressure", "trial_entry")
FILL = ("fill_entry", "fill_exit", "fill_in", "fill_out", "fees_rs", "net_rs")


def journal(name, event=None, day=DAY):
    path = os.path.join(config.PAPER_DIR, f"{name}_{day}.jsonl")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        rows = [json.loads(x) for x in fh if x.strip()]
    return [r for r in rows if event is None or r["event"] == event]


def fire(eng, book, why, key=KEY, knife=False):
    """a source book's signal on this step, shown to every account on this same step (as run_books does)."""
    from apex.engine import paper
    src = eng.books[book]
    paper.request_entry(src, eng.ctx, eng.ctx["by_key"][key], why)
    if knife:                                              # the reading the old account's falling-knife refusal looks at
        src.ctl["pending_entry"]["signal_trig"] = {"z": -2.0}
    eng._conductor_step(eng.ctx)
    for n, c in eng.shadow_conductors.items():
        c.step(eng.books[n], eng.books, eng.ctx)
    return src


def with_depth(rig):
    """five visible levels of 5,000 on each side of every option, stamped with the step's own time."""
    write = rig.write

    def both(f):
        write(f)
        r = rig.t.rows
        for i in rig.opt.values():
            r["bqty"][i] = r["aqty"][i] = 5000
            r["depth_ns"][i] = int(rig.now * 1e9)
            for price, qty, field in (("apx", "aq", "ask"), ("bpx", "bq", "bid")):
                r[price][i, 0] = r[field][i]
                r[qty][i, 0] = 5000
    rig.write = both


# ── (1) the engine without the launcher's settings: a replay or a simulator of the day ───────────────────────────────
@pytest.fixture
def rig(monkeypatch):
    from tests import test_wp2
    from apex import engine_main
    monkeypatch.setattr(test_wp2, "EXP", EXP)
    lines = []
    monkeypatch.setattr(engine_main, "log", lambda x, *a, **k: lines.append(str(x)))
    from apex.engine import paper
    paper.save_flush()
    assert Path(config.PAPER_DIR).resolve() != (ROOT / "data" / "paper").resolve()       # the conftest fence
    for f in os.listdir(config.PAPER_DIR):                 # each test starts the day afresh: no books, no journals
        if DAY in f:
            try:
                os.remove(os.path.join(config.PAPER_DIR, f))
            except OSError:                                # an earlier engine's own open log: not a book or a journal
                assert not f.startswith(("conductor", DAY)), f
    r = test_wp2.Rig("pair24", DAY)
    r.lines = lines
    try:
        r.warm(25240.0)
        yield r
    finally:
        r.close()


def test_the_day_starts_as_the_pair_and_says_so(rig):
    from apex.engine import conductor
    eng = rig.eng
    assert type(eng.conductor) is conductor.PairConductor and eng.conductor.policy == "pair"
    assert [m["book"] for m in eng.conductor.members] == ["apex_edge", "spot_orb45"]
    assert any(x == "CONDUCTOR PAIR: Pullback (apex_edge) first, Opening range (spot_orb45) second; no refusals; "
                    "each trade leaves with its source book (docs/187, research/live23dec)" for x in rig.lines)
    for n, policy in (("conductor_pf", "pf"), ("conductor_p4", "p4"), ("conductor_pp", "pp"), ("conductor_pl", "pl")):
        assert type(eng.shadow_conductors[n]) is conductor.PairConductor and eng.shadow_conductors[n].policy == policy
    assert "conductor_y23" not in eng.books                # the launcher's account: it needs the Summit inputs
    assert not eng._err_t, eng._err_t


def test_a_pullback_signal_under_the_knife_is_taken_and_left_with_the_source(rig):
    from apex.engine import paper
    eng = rig.eng
    src = fire(eng, "apex_edge", "PULLBACK test", knife=True)
    assert all(eng.books[k].ctl["owner"]["book"] == "apex_edge" for k in PAIRS)
    assert "falling knife" in journal("conductor_s17", "rule_block")[-1]["why"]      # the account as it was: refused
    rig.step(25240.0, 30)
    assert src.pos is not None
    for k in PAIRS:
        p = eng.books[k].pos
        assert p and p["src"] == "apex_edge" and p["true_fill"] and p["exit_plan"] == "source", (k, eng.books[k].blocked)
        assert p["qty"] * p["fill_entry"] + p["buy_fee"] <= config.START_CAPITAL + 1e-6
    fire(eng, "spot_orb45", "ORB test", key=KEY[:-2] + "PE")                        # a second signal while holding
    assert journal("conductor", "occupied")[-1]["book"] == "spot_orb45" and eng.books["conductor"].pos["src"] == "apex_edge"
    o = eng.ctx["by_key"][KEY]
    paper.close_trade(src, eng.ctx, float(o["ltp"]), "TEST source exit", o)
    rig.step(25240.0, 1)
    for k in PAIRS:
        b = eng.books[k]
        assert b.pos is None and len(b.trades) == 1 and b.trades[0]["reason"] == "TEST source exit", k
        t, row = b.trades[0], journal(k, "exit")[-1]
        assert row["book"] == "apex_edge" and all(row[f] == t[f] for f in FILL), (k, row)
        assert b.capital == pytest.approx(config.START_CAPITAL + t["net_rs"])
        assert journal(k, "path") and journal(k, "path")[0]["book"] == "apex_edge"
    said = {e["k"]: e["x"] for e in eng.events}                # the account's own lines on the event list
    assert "via apex_edge" in said["COND-ENTRY"] and "account paid" in said["COND-ENTRY"]
    assert "TEST source exit" in said["COND-EXIT"] and "account after charges" in said["COND-EXIT"]
    assert not eng._err_t, eng._err_t


@pytest.mark.parametrize("move, reason", [(+0.5, "TARGET (premium +2"), (-0.5, "STOP (premium -1")])
def test_pp_leaves_an_opening_range_trade_on_the_premium_target_and_on_the_stop(rig, move, reason):
    eng = rig.eng
    src = fire(eng, "spot_orb45", "ORB test")
    rig.step(25240.0, 30)
    pp, live = eng.books["conductor_pp"], eng.books["conductor"]
    assert pp.pos["exit_plan"] == "premium" and live.pos["exit_plan"] == "source" and src.pos is not None
    entry, F = pp.pos["entry"], 25240.0
    for _ in range(400):
        F += move
        rig.step(F, 1)
        if pp.pos is None:
            break
    assert pp.pos is None and len(pp.trades) == 1, (F, eng.guard.on)
    t = pp.trades[0]
    assert t["reason"].startswith(reason), t["reason"]
    assert (t["ret_pct"] >= 20.0) if move > 0 else (-14.0 < t["ret_pct"] <= -10.0)
    assert t["exit"] == pytest.approx(entry * (1 + t["ret_pct"] / 100.0), rel=1e-4)
    row = journal("conductor_pp", "exit")[-1]
    assert row["plan"] == "premium" and row["reason"] == t["reason"] and all(row[f] == t[f] for f in FILL)
    assert pp.capital == pytest.approx(config.START_CAPITAL + t["net_rs"])
    if move > 0:                # the book itself (and so the live pair) is still in its trade at +20 %: only the plan left
        assert src.pos is not None and live.pos is not None and not live.trades
    else:                       # the live pair left with the book's own exit, not on the plan
        assert live.pos is None and live.trades[0]["reason"] == src.trades[-1]["reason"]
    assert not eng._err_t, eng._err_t


def test_pl_reads_the_exchanges_open_and_leaves_a_late_opening_range_signal(rig):
    from apex.engine import conductor
    eng = rig.eng
    snap, i = eng.ctx["_m"].snap, eng.ctx["_eng"]["spot_id"]
    sp = float(eng.ctx["spot"])
    snap["open"][i] = sp / 1.006                                    # Nifty 0.6 % over its open: a call is late
    assert conductor.index_move(eng.ctx) == pytest.approx(.6, abs=.002)
    fire(eng, "spot_orb45", "ORB test")
    assert not eng.books["conductor_pl"].ctl.get("owner")
    assert journal("conductor_pl", "rule_block")[-1]["why"].startswith("late: Nifty is already 0.60 %")
    assert all(eng.books[k].ctl["owner"]["book"] == "spot_orb45" for k in PAIRS if k != "conductor_pl")
    rig.step(25240.0, 30)
    assert eng.books["conductor"].pos and eng.books["conductor_pl"].pos is None and not eng.books["conductor_pl"].trades
    assert not eng._err_t, eng._err_t


def test_pp_plan_has_the_thirty_minute_clock(rig):
    eng = rig.eng
    fire(eng, "spot_orb45", "ORB test")
    rig.step(25240.0, 30)
    pp = eng.books["conductor_pp"]
    t_in = pp.pos["t_in"]
    rig.now = t_in + 1799.0                                # the tape jumps: the data guard pauses, then lifts
    rig.step(25240.0, 260)
    assert pp.pos is None and pp.trades[0]["reason"] == "TIME (max hold 30 min)", (pp.pos, eng.guard.on)
    assert pp.trades[0]["t_out"] - t_in >= 1800.0


# ── (2) the launcher's configuration, in a private child process ─────────────────────────────────────────────────────
@pytest.mark.parametrize("part", ["readiness", "session"])
def test_live_launch_on_the_first_pair_day(tmp_path, monkeypatch, part):
    for key in list(os.environ):
        if key.startswith("APEX_"):
            monkeypatch.delenv(key)
    env = run_apex.child_env("live", str(tmp_path))
    env.update(APEX_RESEARCH=str(tmp_path / "research"), APEX_PORT="32981")
    run = subprocess.run([sys.executable, "-B", "-c",
                          "import sys; from tests import test_pair_engine_24dec as T; getattr(T, 'live_' + sys.argv[1])()",
                          part], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=240)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-6000:]
    assert f"PAIR {part} OK" in run.stdout


def _live_setup():
    from apex import config as cfg
    assert cfg.FILL_NEXT_PRINT
    from tests import test_wp2
    os.environ["APEX_DATA"] = cfg.DATA_DIR
    cfg.FILL_NEXT_PRINT = True
    from apex.engine import learning
    assert Path(cfg.DATA_DIR).resolve() != (ROOT / "data").resolve()
    assert not cfg.validate() and cfg.PAPER_ONLY and cfg.SUMMIT_LIVE_PARALLEL
    assert cfg.PAIR_FROM == DAY and cfg.SUMMIT_FEATURES == "entry_plan_pressure"     # the shipped day, no override
    state = learning.load_state()
    state["champion"] = "conductor"
    learning.load_state = lambda: state
    test_wp2.EXP = EXP
    Path(learning.STATE).parent.mkdir(parents=True, exist_ok=True)
    Path(learning.STATE).write_text('{"champion":"conductor"}', "utf8")
    return cfg, test_wp2


def _built(day):
    from apex import config as cfg
    from apex.engine import conductor
    order = list(cfg.VARIANTS)
    lead = conductor.live_conductor(day, order)
    par = {n: conductor.comparison_conductor(day, order, n, cfg.VARIANTS[n]) for n in cfg.live_books(day)[1:]}
    return order, lead, par


def live_readiness():
    cfg, _ = _live_setup()
    from apex.engine import conductor, summit_readiness as ready
    from apex.engine.summit_policy import ManagedSummit
    assert set(OLDS) | set(PAIRS) <= set(cfg.VARIANTS) and cfg.VARIANTS["conductor_y23"]["shadow_policy"] == "summit"
    five = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45")
    # 23 Dec: exactly the account that traded today, and the old check passes
    order, lead, par = _built(BEFORE)
    assert type(lead) is ManagedSummit and lead.features == {"entry", "plan", "pressure"} and lead.policy == "summit"
    assert tuple(m["book"] for m in lead.members) == five and set(par) == set(cfg.SUMMIT_LIVE_BOOKS[1:])
    ready.check_accounts("conductor", order, lead, par)
    run_apex.summit_preflight(BEFORE)
    y = conductor.comparison_conductor(BEFORE, order, "conductor_y23", cfg.VARIANTS["conductor_y23"])
    assert y.members == []                                 # that day the live account itself is this account
    pair_then = conductor.PairConductor(BEFORE, order, "pair", "conductor")
    for bad in (pair_then, conductor.PairConductor(DAY, order, "pair", "conductor")):
        try:
            ready.check_accounts("conductor", order, bad, par)
        except ValueError:
            pass
        else:
            raise AssertionError("a pair lead passed the readiness of a day it does not belong to")
    # 24 Dec: the new shape passes, at the engine's check and at the launcher's
    order, lead, par = _built(DAY)
    assert type(lead) is conductor.PairConductor and tuple(m["book"] for m in lead.members) == ("apex_edge", "spot_orb45")
    y = par["conductor_y23"]
    assert type(y) is ManagedSummit and y.features == {"entry", "plan", "pressure"} and y.policy == "summit"
    assert tuple(m["book"] for m in y.members) == five
    from apex.engine import summit
    assert summit.rules_for(y.policy, DAY) == summit.rules_for("summit", BEFORE)     # every rule as on 23 Dec
    assert summit.exit_rules_for(y.policy, DAY) == ("late_take",)
    assert set(par) == set(OLDS) | set(PAIRS[1:])
    ready.check_accounts("conductor", order, lead, par)
    run_apex.summit_preflight(DAY)
    run_apex.summit_preflight_shape(DAY)
    ready.check_restored(DAY, None)                        # a first start: no saved books, no journals

    def refused(what, lead_=None, **swap):
        try:
            ready.check_accounts(swap.pop("champion", "conductor"), swap.pop("order", order), lead_ or lead, dict(par, **swap))
        except ValueError as e:
            return str(e)
        raise AssertionError("a wrong shape passed readiness: " + what)

    old_lead = ManagedSummit(DAY, order, "conductor", "entry_plan_pressure")
    assert "conductor" in refused("the old account as the live one", lead_=old_lead)
    flipped = conductor.PairConductor(DAY, order, "pair", "conductor")
    flipped.members = flipped.members[::-1]
    assert "conductor" in refused("Opening range before Pullback", lead_=flipped)
    more = conductor.PairConductor(DAY, order, "p4", "conductor")
    assert "conductor" in refused("a third book in the live account", lead_=more)
    guarded = conductor.PairConductor(DAY, order, "pair", "conductor")
    guarded.guards = [("R-032", 1)]
    assert "conductor" in refused("a guard on the pair", lead_=guarded)
    ruled = conductor.PairConductor(DAY, order, "pair", "conductor")
    ruled.members = [dict(m, rule="R-023") for m in ruled.members]
    assert "conductor" in refused("a rule on a pair book", lead_=ruled)
    assert "conductor_pf" in refused("a shadow missing", conductor_pf=None)
    assert "conductor_pp" in refused("a shadow of the wrong kind",
                                     conductor_pp=conductor.PairConductor(DAY, order, "pf", "conductor_pp"))
    assert "conductor_y23" in refused("yesterday's account without its features",
                                      conductor_y23=ManagedSummit(DAY, order, "conductor_y23", "entry"))
    assert "conductor_y23" in refused("yesterday's account as a plain shadow",
                                      conductor_y23=conductor.AdaptiveConductor(DAY, order, "summit", "conductor_y23"))
    assert "trial_entry" in refused("a trial account changed",
                                    trial_entry=ManagedSummit(DAY, order, "trial_entry", "plan"))
    assert refused("another champion", champion="c20_9x")
    assert refused("no summit_turn book", order=[n for n in order if n != "summit_turn"])
    # a journal that shows trading with no saved books is still a refused start, for a new account too
    os.makedirs(cfg.PAPER_DIR, exist_ok=True)
    path = os.path.join(cfg.PAPER_DIR, f"conductor_pf_{DAY}.jsonl")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"event": "entry"}) + "\n")
    try:
        ready.check_restored(DAY, None)
    except ValueError as e:
        assert "conductor_pf" in str(e)
    else:
        raise AssertionError("trading with no saved books passed")
    os.remove(path)
    print("PAIR readiness OK")


def live_session():
    cfg, test_wp2 = _live_setup()
    from apex import engine_main
    from apex.engine import conductor, paper
    from apex.engine.summit_policy import ManagedSummit
    lines = []
    engine_main.log = lambda x, *a, **k: lines.append(str(x))
    run_apex.summit_preflight(DAY)
    rig = test_wp2.Rig("pair24live", DAY)
    with_depth(rig)
    try:
        rig.warm(25240.0)
        eng = rig.eng
        # the accounts of the day
        assert eng.champion == "conductor" and type(eng.conductor) is conductor.PairConductor
        assert type(eng.shadow_conductors["conductor_y23"]) is ManagedSummit
        assert eng.shadow_conductors["conductor_y23"].features == {"entry", "plan", "pressure"}
        assert type(eng.shadow_conductors["trial_summit"]) is conductor.AdaptiveConductor
        assert eng.shadow_conductors["trial_entry"].features == {"entry"}
        assert eng.shadow_conductors["trial_plan_pressure"].features == {"plan", "pressure"}
        assert [eng.shadow_conductors[k].policy for k in PAIRS[1:]] == ["pf", "p4", "pp", "pl"]
        assert "summit_turn" in eng.books and eng.summit_entry is not None
        assert any(x.startswith("CONDUCTOR PAIR: Pullback (apex_edge) first, Opening range (spot_orb45) second; "
                                "no refusals; each trade leaves with its source book") for x in lines), lines[-30:]
        assert any("LIVE PAPER champion=conductor conductor=pair" in x and "conductor_y23" in x for x in lines)
        assert all(eng._is_priority_book(k) for k in PAIRS + OLDS)
        assert all(eng.books[k].capital == cfg.START_CAPITAL and not eng.books[k].trades for k in PAIRS + OLDS)
        assert not eng._err_t, eng._err_t
        # a Pullback signal the account of 23 Dec refuses (falling knife): the pair accounts take it
        src = fire(eng, "apex_edge", "PULLBACK test", knife=True)
        assert {k for k in PAIRS + OLDS if eng.books[k].ctl.get("owner")} == set(PAIRS)
        for k in ("conductor_y23", "trial_summit"):
            assert "falling knife" in journal(k, "rule_block")[-1]["why"], k
        eng._shadow_save_t = eng.now_s
        rig.step(25241.0, 30)
        assert src.pos is not None and not eng._err_t, eng._err_t
        for k in PAIRS:
            p = eng.books[k].pos
            assert p and p["src"] == "apex_edge" and p["true_fill"] and p["exit_plan"] == "source", (k, eng.books[k].blocked)
            assert p["live_buy"]["book"] == k and "funded" in p            # the order-book evidence and the funded ledger
        assert all(eng.books[k].pos is None for k in OLDS)
        # the panel: six rows, in order, each with its own label
        view = eng._conductor_view()
        rows = view["parallel"]
        assert [r["book"] for r in rows] == list(cfg.PAIR_PANEL)
        assert [r["label"] for r in rows] == ["Live account: Pullback, then Opening range",
                                              "Account: live rules as on 23 December", "Live pair with a +3 % profit floor",
                                              "Live pair plus the Leader and the Breakout",
                                              "Live pair, Opening range on Pullback's exits",
                                              "Live pair, no late Opening range buys"]       # apex/book_names.py
        assert [r["policy"] for r in rows] == ["pair", "summit", "pf", "p4", "pp", "pl"]
        assert [r["holding"] for r in rows] == [True, False, True, True, True, True] and all(r["active"] for r in rows)
        assert view["policy"] == "pair" and view["features"] == [] and view["src"] == "apex_edge"
        assert [m["book"] for m in view["members"]] == ["apex_edge", "spot_orb45"]
        print("ROW KEYS", sorted(rows[0]))
        before = dict(eng.books["conductor"].pos)
        eng.publish()
        assert eng.books["conductor"].pos == before
        snap = json.loads(eng.blob.read()[1])
        assert [r["book"] for r in snap["conductor"]["parallel"]] == list(cfg.PAIR_PANEL)
        assert snap["pos"]["src"] == "apex_edge" and snap["pos"]["exit_plan"] == "source"
        assert snap["book"]["capital_exact"] == eng.books["conductor"].capital
        # one path line a minute while holding
        rig.step(25241.0, 640)
        for k in PAIRS:
            path = journal(k, "path")
            assert len(path) == 2 and path[1]["t"] - path[0]["t"] >= 60.0, (k, path)
            assert path[1]["bid_basis"] == "sweep" and path[1]["acct_pct"] is not None and path[1]["book"] == "apex_edge"
        assert journal("conductor_y23", "path") == []
        assert not eng._err_t, eng._err_t
        # a restart in mid-trade: a new engine on the same table and the same saved books
        eng._shadow_save_t = eng._exit_sig_t = None
        rig.step(25241.0, 1)
        assert paper.save_flush()
        disk = paper.load_books(DAY)
        assert all(disk[k].pos and disk[k].pos["key"] == KEY for k in PAIRS) and all(disk[k].pos is None for k in OLDS)
        for obj in ("eplog", "watch", "ideas", "ledger", "missed"):
            close = getattr(getattr(eng, obj, None), "close", None)
            if close:
                close()
        old = eng
        new = rig.eng = engine_main.Engine(rig.t, rig.blob, "sim")
        new.load_registry()
        rig.step(25241.0)
        assert new.guard.on and type(new.conductor) is conductor.PairConductor
        for k in PAIRS:
            a, b = new.books[k], old.books[k]
            assert a is not b and a.capital == b.capital == cfg.START_CAPITAL
            for f in ("key", "t_in", "entry", "fill_entry", "qty", "lots", "buy_fee", "src", "exit_plan", "live_buy", "funded"):
                assert a.pos[f] == b.pos[f], (k, f)
        rig.step(25241.0, 230)
        assert not new.guard.on and not new._err_t, new._err_t
        assert all(new.books[k].pos["key"] == KEY and not new.books[k].trades for k in PAIRS)
        eng = new
        src = eng.books["apex_edge"]
        assert src.pos is not None
        # the source leaves: every pair account leaves with it, and the journal row carries the whole fill
        o = eng.ctx["by_key"][KEY]
        paper.close_trade(src, eng.ctx, o["bid"], "TEST close", o)
        eng._conductor_step(eng.ctx)
        for n, c in eng.shadow_conductors.items():
            c.step(eng.books[n], eng.books, eng.ctx)
        for k in PAIRS:
            b = eng.books[k]
            assert b.pos is None and len(b.trades) == 1 and b.trades[0]["reason"] == "TEST close", k
            t, row = b.trades[0], journal(k, "exit")[-1]
            assert t["live_sell"]["book"] == k and "funded" in t
            assert row["book"] == "apex_edge" and all(row[f] == t[f] for f in FILL), (k, row)
            assert b.capital == round(cfg.START_CAPITAL + t["net_rs"], 2)
        # a plain Pullback signal: yesterday's account and the trial accounts take it as well
        rig.step(25241.0, 20)
        fire(eng, "apex_edge", "PULLBACK two")
        took = {k for k in PAIRS + OLDS if eng.books[k].ctl.get("owner")}
        print("SECOND SIGNAL TAKEN BY", sorted(took), {k: (journal(k, "rule_block") or [{}])[-1].get("why") for k in OLDS})
        assert set(PAIRS) <= took
        rig.step(25241.0, 30)
        assert all(eng.books[k].pos for k in took), {k: eng.books[k].blocked for k in took}
        view = eng._conductor_view()["parallel"]
        assert [r["trades"] for r in view][0] == 1 and view[0]["holding"]
        for k in cfg.PAIR_PANEL:                               # a journal for each of the five, written today
            assert journal(k), k
        assert not eng._err_t, eng._err_t
        paper.save_books(eng.books, DAY, full=True)
        assert all(k in paper.load_books(DAY) for k in PAIRS + OLDS)
        print("PAIR session OK")
    finally:
        rig.close()


if __name__ == "__main__":
    globals()["live_" + sys.argv[1]]()
