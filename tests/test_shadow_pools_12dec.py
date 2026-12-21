"""12 Dec (owner: "Yes, set them up"; docs/128): two shadow accounts, each the live account with one difference.
conductor_cy: plain c20_9y in the leader's place. conductor_p1: the forecast book p02_top1 added."""
from types import SimpleNamespace

from apex import config
from apex.engine import conductor as cond
from apex.engine import learning

DAY = "2026-12-14"


def _acc(pol):
    return cond.AdaptiveConductor(DAY, list(config.VARIANTS), pol, "conductor_" + pol, log_dir="")


def _pe(side="CE"):
    return {"key": f"NIFTY|OPT|{DAY}|25000|{side}", "expiry": "2026-12-15", "why": "spot 25000.00"}


def test_both_accounts_are_registered_as_shadows_with_an_offline_twin():
    for pol in ("cy", "p1"):
        v = config.VARIANTS["conductor_" + pol]
        assert v["shadow_policy"] == pol and v.get("conductor") and v.get("twin")
        assert "conductor_" + pol in learning.SHADOW_ACCOUNTS and callable(cond.offline_admit(pol))
    assert config.validate() == []
    assert cond.BOOK == "conductor" and cond.REGIME_V4_LEAD == "ts_c20_9y"       # the live account is untouched


def test_pools_are_the_live_pool_with_one_difference():
    live = [m["book"] for m in cond.Conductor(DAY, list(config.VARIANTS), log_dir="").members]
    assert cond.REGIME_V4_LEAD in live
    cy = [m["book"] for m in _acc("cy").members]
    assert cy == ["c20_9y" if b == cond.REGIME_V4_LEAD else b for b in live if b != "c20_9y"]
    p1 = _acc("p1").members
    assert [m["book"] for m in p1 if m["book"] != "p02_top1"] == live
    extra = [m for m in p1 if m["book"] == "p02_top1"]
    assert len(extra) == 1 and cond.tier_of(extra[0]) == 1 and extra[0].get("shadow")


def test_admission_is_the_live_accounts_with_the_one_difference():
    cb = SimpleNamespace(trades=[])
    ctx = {"now_s": 1.0}
    m = lambda b: {"book": b, "tier": 1}
    cy, p1 = _acc("cy"), _acc("p1")
    assert cy.admit(m("c20_9y"), _pe(), cb, {}, ctx) is None
    assert "only" in cy.admit(m("ts_c20_9y"), _pe(), cb, {}, ctx)                 # the live leader is not in this account
    assert "only" in cy.admit(m("p02_top1"), _pe(), cb, {}, ctx)
    assert p1.admit(m("p02_top1"), _pe(), cb, {}, ctx) is None
    assert p1.admit(m("ts_c20_9y"), _pe(), cb, {}, ctx) is None
    assert "only" in p1.admit(m("c20_9y"), _pe(), cb, {}, ctx)
    for acc in (cy, p1):
        assert acc.admit(m("spot_orb45"), _pe(), cb, {}, ctx) is None and "only" in acc.admit(m("fade3x"), _pe(), cb, {}, ctx)
    # the live account's own call is unchanged: no lead, no extra
    assert cond.regime_admit(DAY, m("ts_c20_9y"), _pe()) is None
    assert "only" in cond.regime_admit(DAY, m("c20_9y"), _pe()) and "only" in cond.regime_admit(DAY, m("p02_top1"), _pe())


def test_same_side_rule_follows_the_accounts_own_leader():
    lost = [{"src": "c20_9y", "pnl_rs": -500.0, "key": _pe("CE")["key"], "side": "CE", "t_out": 1.0}]
    cb = SimpleNamespace(trades=lost)
    cy = _acc("cy")
    no = cy.admit({"book": "c20_9y", "tier": 1}, _pe("CE"), cb, {}, {"now_s": 5000.0})
    assert no and "same side" in no
    assert cy.admit({"book": "c20_9y", "tier": 1}, _pe("PE"), cb, {}, {"now_s": 5000.0}) is None
    # in the live account a c20_9y trade is not the leader's, so it sets no same-side refusal
    assert cond.regime_admit(DAY, {"book": "ts_c20_9y"}, _pe("CE"), closed=lost, now_s=5000.0) is None


def test_offline_twin_gives_the_same_answer():
    import datetime as dt
    trig = dt.datetime(2026, 12, 14, 10, 0, tzinfo=config.IST).timestamp()
    cy, p1 = cond.offline_admit("cy"), cond.offline_admit("p1")
    assert cy(trig, {"book": "c20_9y"}, _pe(), [], {}) is None and "only" in cy(trig, {"book": "ts_c20_9y"}, _pe(), [], {})
    assert p1(trig, {"book": "p02_top1"}, _pe(), [], {}) is None and "only" in p1(trig, {"book": "c20_9y"}, _pe(), [], {})


def test_c9s_account_has_c20_9s_in_the_leaders_place():
    """13 Dec (owner: "Yes, add the shadow"; docs/132)."""
    v = config.VARIANTS["conductor_c9s"]
    assert v["shadow_policy"] == "c9s" and v.get("conductor") and v.get("twin") and "conductor_c9s" in learning.SHADOW_ACCOUNTS
    live = [m["book"] for m in cond.Conductor(DAY, list(config.VARIANTS), log_dir="").members]
    c9s = [m["book"] for m in _acc("c9s").members]
    assert c9s == ["c20_9s" if b == cond.REGIME_V4_LEAD else b for b in live if b != "c20_9s"]
    cb, ctx, m = SimpleNamespace(trades=[]), {"now_s": 1.0}, (lambda b: {"book": b, "tier": 1})
    acc = _acc("c9s")
    assert acc.admit(m("c20_9s"), _pe(), cb, {}, ctx) is None
    assert "only" in acc.admit(m("ts_c20_9y"), _pe(), cb, {}, ctx)
    assert acc.admit(m("spot_orb45"), _pe(), cb, {}, ctx) is None
    import datetime as dt
    trig = dt.datetime(2026, 12, 14, 10, 0, tzinfo=config.IST).timestamp()
    off = cond.offline_admit("c9s")
    assert off(trig, {"book": "c20_9s"}, _pe(), [], {}) is None and "only" in off(trig, {"book": "ts_c20_9y"}, _pe(), [], {})
    assert cond.REGIME_V4_LEAD == "ts_c20_9y"                     # the live account is untouched


def test_cxe_account_picks_the_leader_by_the_kind_of_day():
    """15 Dec (owner: "Yes, add shadow A"; docs/135): the live leader on a contract that expires today, c20_9s otherwise."""
    v = config.VARIANTS["conductor_cxe"]
    assert v["shadow_policy"] == "cxe" and v.get("conductor") and v.get("twin") and "conductor_cxe" in learning.SHADOW_ACCOUNTS
    live = [m["book"] for m in cond.Conductor(DAY, list(config.VARIANTS), log_dir="").members if m["book"] != "c20_9s"]
    cxe = [m["book"] for m in _acc("cxe").members]
    i = live.index(cond.REGIME_V4_LEAD)
    assert cxe == live[:i + 1] + ["c20_9s"] + live[i + 1:]         # both leaders, the twin right after the live one
    cb, ctx, m = SimpleNamespace(trades=[]), {"now_s": 1.0}, (lambda b: {"book": b, "tier": 1})
    acc = _acc("cxe")
    normal, expiring = _pe(), dict(_pe(), expiry=DAY)
    assert acc.admit(m("c20_9s"), normal, cb, {}, ctx) is None and "only" in acc.admit(m("ts_c20_9y"), normal, cb, {}, ctx)
    assert acc.admit(m("ts_c20_9y"), expiring, cb, {}, ctx) is None and "only" in acc.admit(m("c20_9s"), expiring, cb, {}, ctx)
    assert acc.admit(m("spot_orb45"), normal, cb, {}, ctx) is None and acc.admit(m("spot_orb45"), expiring, cb, {}, ctx) is None
    import datetime as dt
    trig = dt.datetime(2026, 12, 14, 10, 0, tzinfo=config.IST).timestamp()
    off = cond.offline_admit("cxe")
    assert off(trig, {"book": "c20_9s"}, normal, [], {}) is None and "only" in off(trig, {"book": "ts_c20_9y"}, normal, [], {})
    assert off(trig, {"book": "ts_c20_9y"}, expiring, [], {}) is None and "only" in off(trig, {"book": "c20_9s"}, expiring, [], {})
    assert cond.shadow_kw(cond.REGIME_SHADOW["c9s"], DAY, expiring) == {"lead": "c20_9s"}     # the older shadow is unchanged
    assert cond.REGIME_V4_LEAD == "ts_c20_9y"                     # the live account is untouched
