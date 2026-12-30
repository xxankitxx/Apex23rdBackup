"""30 Dec 2026 (docs/245): conductor_ee and conductor_e50 in the WHOLE engine with the LAUNCHER's own settings, on the eve
of the 5 January 2027 expiry: start checks, the panel, a trade held past its source, a restart, the +10 % sale."""
import json
import os
import subprocess
import sys

import pytest

import run_apex
from tests import test_pair_engine_24dec as pair

EVE, EXP, QUIET, BEFORE = "2027-01-04", "2027-01-05", "2026-12-31", "2026-12-30"
KEY = f"NIFTY|OPT|{EXP}|25200|CE"
NEW = ("conductor_ee", "conductor_e50")
CP = "conductor_cp"                                             # docs/246: climb out, then protect


@pytest.mark.parametrize("part,port", [("readiness", "32983"), ("session", "32984")])
def test_with_the_launchers_settings(part, port, tmp_path, monkeypatch):
    for key in list(os.environ):
        if key.startswith("APEX_"):
            monkeypatch.delenv(key)
    env = run_apex.child_env("live", str(tmp_path))
    env.update(APEX_RESEARCH=str(tmp_path / "research"), APEX_PORT=port)
    run = subprocess.run([sys.executable, "-B", "-c",
                          "import sys; from tests import test_eve_engine_30dec as T; getattr(T, 'live_' + sys.argv[1])()",
                          part], cwd=pair.ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=240)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-6000:]
    assert f"EVE {part} OK" in run.stdout


def live_readiness():
    cfg, _ = pair._live_setup()
    from apex.engine import conductor, summit_readiness as ready
    for day, extra in ((BEFORE, set()), (QUIET, {*NEW, CP}), (EVE, {*NEW, CP}), (EXP, {*NEW, CP})):
        order, lead, par = pair._built(day)
        assert set(par) == set(pair.OLDS) | set(pair.PAIRS[1:]) | extra
        ready.check_accounts("conductor", order, lead, par)
        run_apex.summit_preflight(day)
        run_apex.summit_preflight_shape(day)
        ready.check_restored(day, None)
    for bad in (None, conductor.PairConductor(EXP, order, "ee", "conductor_e50")):
        try:
            ready.check_accounts("conductor", order, lead, dict(par, conductor_e50=bad))
        except ValueError as e:
            assert "conductor_e50" in str(e)
        else:
            raise AssertionError("a wrong or missing account passed")
    try:
        ready.check_accounts("conductor", order, lead, {k: v for k, v in par.items() if k != CP})
    except ValueError as e:
        assert CP in str(e)
    else:
        raise AssertionError("a missing conductor_cp passed")
    print("EVE readiness OK")


def live_session():
    cfg, test_wp2 = pair._live_setup()
    test_wp2.EXP = EXP
    from apex import engine_main
    from apex.engine import conductor, paper
    lines = []
    engine_main.log = lambda x, *a, **k: lines.append(str(x))
    rig = test_wp2.Rig("eve30live", EVE)
    pair.with_depth(rig)
    try:
        rig.warm(25240.0)
        eng = rig.eng
        assert [eng.shadow_conductors[k].policy for k in NEW] == ["ee", "e50"]
        eng.books[CP].capital = 1.06 * cfg.START_CAPITAL                 # a day already 6 % up: its goal is +8 %
        src = pair.fire(eng, "apex_edge", "PULLBACK test", key=KEY)
        assert all(eng.books[k].ctl.get("owner") for k in pair.PAIRS + NEW)
        rig.step(25241.0, 30)
        for k in NEW:
            p = eng.books[k].pos
            assert p and p["key"] == KEY and p["exit_plan"] == "hold" and p["true_fill"] and "funded" in p, eng.books[k].blocked
            assert p["live_buy"]["book"] == k
        p = eng.books[CP].pos
        assert p and p["day_goal"] == 8. and p["exit_plan"] == "source" and "funded" in p and p["live_buy"]["book"] == CP
        o = eng.ctx["by_key"][KEY]
        paper.close_trade(src, eng.ctx, o["bid"], "TEST close", o)
        rig.step(25241.0, 5)
        assert all(eng.books[k].pos is None and len(eng.books[k].trades) == 1 for k in pair.PAIRS)
        assert all(eng.books[k].pos and not eng.books[k].trades for k in NEW)
        assert eng.books[CP].pos is None and len(eng.books[CP].trades) == 1       # it leaves with its source too
        rows = eng._conductor_view()["parallel"]
        assert [r["book"] for r in rows] == list(cfg.PAIR_PANEL) + list(NEW) + [CP] and all(r["active"] for r in rows)
        assert [r["holding"] for r in rows[-3:]] == [True, True, False] and rows[-2]["label"].startswith("Expiry and eve")
        eng.publish()
        assert len(json.loads(eng.blob.read()[1])["conductor"]["parallel"]) == 9
        # a restart while they hold and their source does not
        eng._shadow_save_t = eng._exit_sig_t = None
        rig.step(25241.0, 1)
        paper.save_books(eng.books, EVE, full=True)
        assert paper.save_flush()
        for obj in ("eplog", "watch", "ideas", "ledger", "missed"):
            close = getattr(getattr(eng, obj, None), "close", None)
            if close:
                close()
        old, eng = eng, engine_main.Engine(rig.t, rig.blob, "sim")
        rig.eng = eng
        eng.load_registry()
        rig.step(25241.0, 230)
        assert not eng._err_t, eng._err_t
        for k in NEW:
            assert eng.books[k].pos["fill_entry"] == old.books[k].pos["fill_entry"] and not eng.books[k].trades
            assert not any(r["event"] == "integrity" for r in pair.journal(k, day=EVE))
        spot = 25241.0
        while any(eng.books[k].pos for k in NEW) and spot < 25500:      # the index walks up; both sell on the way
            spot += 2.0
            rig.step(spot, 2)
        for k in NEW:
            b = eng.books[k]
            assert b.pos is None and len(b.trades) == 1, (k, spot, b.pos and (b.pos["last"], b.pos["fill_entry"]))
            t = b.trades[0]
            assert t["reason"].startswith("TARGET") and t["net_rs"] >= .0999 * t["fill_entry"] * t["qty"]
            assert t["fill_out"] == "sweep" and t["live_sell"]["book"] == k
        pair.fire(eng, "apex_edge", "PULLBACK two", key=KEY)
        assert eng.books["conductor"].ctl.get("owner") and not any(eng.books[k].ctl.get("owner") for k in NEW)
        assert "one trade" in pair.journal(NEW[0], "rule_block", EVE)[-1]["why"]
        # conductor_cp sells the second trade by itself at its goal while the source book and the live pair still hold
        spot += 1.0
        rig.step(spot, 30)                                # a changed price is the print that fills the order
        assert eng.books[CP].pos and eng.books["conductor"].pos, (eng.books[CP].ctl, eng.books["apex_edge"].blocked)
        while eng.books[CP].pos and spot < 25800:
            assert eng.books["apex_edge"].pos, "the source left first: the test shows nothing"
            spot += 1.0
            rig.step(spot, 1)
        t = eng.books[CP].trades[-1]
        assert len(eng.books[CP].trades) == 2 and t["reason"].startswith("TARGET (+"), (spot, t["reason"])
        assert eng.books["apex_edge"].pos and eng.books["conductor"].pos and t["live_sell"]["book"] == CP
        assert t["net_rs"] >= .0499 * t["fill_entry"] * t["qty"]
        assert not eng._err_t, eng._err_t
        assert type(eng.conductor) is conductor.PairConductor and eng.conductor.policy == "pair"
        print("EVE session OK")
    finally:
        rig.close()
