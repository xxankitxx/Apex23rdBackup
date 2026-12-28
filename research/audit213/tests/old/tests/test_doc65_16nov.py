"""16 Nov (owner: the live account must check the photograph before it buys, and pool more than one family; docs/65).

The machinery, not the findings:
1. a register rule can carry several yes/no checks (allow_all / block_any), each on ONE photograph item;
2. a rule can see the ACCOUNT's own day (acct_* items), the same in the engine and in the offline simulator;
3. the pool file refuses a rule that cannot be checked as written;
4. the account as it traded until 16 Nov stays on as the shadow account conductor_v1.
"""
import json
import pytest
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apex import config  # noqa: E402
from apex.conductor import account_sim as sim  # noqa: E402
from apex.engine import conductor as cond, learning, paper, rules  # noqa: E402

DAY = "2026-11-17"
T0 = datetime(2026, 11, 17, 10, 30, 0, tzinfo=config.IST).timestamp()


@pytest.fixture
def proposed_pool(monkeypatch):
    """Exercise the dated proposal independently of the later rejection verdict."""
    original = cond.load_pool
    def load(*args, **kwargs):
        return dict(original(*args, **kwargs), activation_decisions=[])
    monkeypatch.setattr(cond, "load_pool", load)


# ── 1. composite rules ──────────────────────────────────────────────────────────
def test_a_rule_can_carry_several_yes_no_checks():
    r = {"id": "R-T", "allow_all": [{"factor": "delta", "op": ">=", "line": 0.52}],
         "block_any": [[{"factor": "er_day", "op": "<", "line": 0.10}, {"factor": "mins_open", "op": "<", "line": 60}],
                       [{"factor": "regime=CHOP", "op": ">=", "line": 0.5}]]}
    assert rules.rule_problems(r) == []
    ok = {"delta": 0.55, "er_day": 0.30, "mins_open": 48.0, "regime": "DIRECTIONAL"}
    assert rules.generic(r, ok) is None
    msg = rules.generic(r, dict(ok, er_day=0.076))                           # both checks of veto 1 hold: refused
    assert msg.startswith("R-T: veto 1") and "er_day = 0.076 < 0.1" in msg and "mins_open = 48 < 60" in msg
    assert rules.generic(r, dict(ok, er_day=0.076, mins_open=75.0)) is None  # one check of the group fails: allowed
    assert "veto 2" in rules.generic(r, dict(ok, regime="CHOP"))             # an indicator factor, as R-019's family
    # a veto never turns a missing measurement into a missed trade ...
    assert rules.generic(r, {"delta": 0.55, "mins_open": 48.0, "regime": "DIRECTIONAL"}) is None
    # ... but an allow_all check does refuse on an unknown item, as every register rule has
    assert "delta unknown" in rules.generic(r, {"er_day": 0.3, "mins_open": 48.0})
    assert "needs delta >= 0.52" in rules.generic(r, dict(ok, delta=0.40))
    # the single factor / op / line form is untouched
    old = {"id": "R-019", "factor": "agree_same", "op": ">=", "line": 7.0}
    assert rules.generic(old, {"agree_same": 7}) is None and "agree_same = 6" in rules.generic(old, {"agree_same": 6})
    assert "unknown" in rules.generic(old, {})


def test_a_rule_that_cannot_be_checked_is_named():
    bad = {"id": "R-B", "block_any": [[{"factor": "er_day", "op": ">", "line": 0.1}], [], [{"factor": "x", "op": "<", "line": "abc"}]]}
    probs = rules.rule_problems(bad)
    assert len(probs) == 3 and all(p.startswith("R-B: block_any group") for p in probs)
    pool = {"entries": [{"book": "c20_9y", "rule": "R-B", "standing": "low", "ret_per_trade": 1.0, "from": DAY}]}
    assert any("R-B: block_any group 1" in p for p in cond.pool_problems(pool, reg={"R-B": bad}))
    assert cond.pool_problems({"entries": [dict(pool["entries"][0], rule="R-G")]},
                              reg={"R-G": {"id": "R-G", "block_any": [[{"factor": "er_day", "op": "<", "line": 0.1}]]}}) == []


# ── 2. the account's own day ────────────────────────────────────────────────────
def test_account_items_describe_the_accounts_own_day():
    assert cond.acct_items([], T0, "CE") == {"acct_n_today": 0.0, "acct_losses_today": 0.0, "acct_wins_today": 0.0,
                                             "acct_ret_today": 0.0, "acct_streak": 0.0, "acct_idle_min": 75.0}
    tr = [{"pnl_rs": 5000.0, "ret_pct": 5.0, "t_out": T0 - 3000, "rr": "CE"},
          {"pnl_rs": -9000.0, "ret_pct": -9.0, "t_out": T0 - 1200, "rr": "PE"},
          {"pnl_rs": -6000.0, "ret_pct": -6.0, "t_out": T0 - 600, "rr": "CE"}]
    a = cond.acct_items(tr, T0, "CE")
    assert a["acct_n_today"] == 3 and a["acct_losses_today"] == 2 and a["acct_wins_today"] == 1
    assert a["acct_ret_today"] == -10.0 and a["acct_streak"] == -2 and a["acct_last_ret"] == -6.0
    assert a["acct_mins_since_exit"] == 10.0 and a["acct_last_same_side_lost"] == 1.0
    assert cond.acct_items(tr, T0, "PE")["acct_last_same_side_lost"] == 0.0
    assert cond.acct_items(tr[:1], T0, "CE")["acct_streak"] == 1
    assert cond._rr_of({"key": "NIFTY|OPT|2026-11-17|25000|PE"}) == "PE" and cond._rr_of({"rr": "CE", "key": "x"}) == "CE"


def _opt(strike=25000, rr="CE", ltp=150.0):
    return {"key": f"NIFTY|OPT|{DAY}|{strike}|{rr}", "id": 7, "strike": float(strike), "rr": rr, "expiry": DAY,
            "ltp": ltp, "bid": ltp - 0.5, "ask": ltp + 0.5, "age": 0.2, "delta": 0.55 if rr == "CE" else -0.55, "iv": 14.0}


def _ctx(t, opts=()):
    return {"now_s": t, "now_dt": datetime.fromtimestamp(t, config.IST), "fut": 25010.0, "fut_mid": None, "spot": 25005.0,
            "advisors": {}, "episode": None, "domino": {}, "regime": {}, "by_key": {o["key"]: o for o in opts}}


def test_a_pool_rule_on_the_accounts_day_agrees_between_the_engine_and_the_simulator(tmp_path):
    """"No entry after one loss today" as a pool rule: the engine's account and the offline simulator refuse the same
    second trigger. (Not a rule of the live pool: on the recorded sessions it costs far more than it saves.)"""
    reg = {"R-D": {"id": "R-D", "block_any": [[{"factor": "acct_losses_today", "op": ">=", "line": 1}]]}}
    pool = {"entries": [{"book": "A", "rule": "R-D", "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01"}]}
    bs = {"A": paper.Book("A", config.VARIANTS["spot_dc12_t12"], DAY),
          "conductor": paper.Book("conductor", config.VARIANTS["conductor"], DAY)}
    c = cond.Conductor(DAY, ["A", "conductor"], pool=pool, log_dir=str(tmp_path))
    o = _opt()
    real = rules.register_rules
    rules.register_rules = lambda path=None: reg                             # the engine path reads the register
    try:
        # trade 1: taken, loses
        paper.request_entry(bs["A"], _ctx(T0, [o]), o, "SPOT brk")
        assert c.step(bs["conductor"], bs, _ctx(T0, [o]))[0] == "owner"
        assert paper.try_fill_entry(bs["A"], _ctx(T0 + 1, [dict(o, age=0.2)]))[0]
        assert c.step(bs["conductor"], bs, _ctx(T0 + 1, [o]))[0] == "entry"
        paper.close_trade(bs["A"], _ctx(T0 + 60, [dict(o, ltp=130.0)]), 130.0, "STOP", dict(o, ltp=130.0))
        assert c.step(bs["conductor"], bs, _ctx(T0 + 60, [dict(o, ltp=130.0)]))[0] == "exit"
        assert bs["conductor"].trades[-1]["pnl_rs"] < 0
        # trade 2: the book fires again; the account refuses it by the rule
        paper.request_entry(bs["A"], _ctx(T0 + 300, [o]), o, "SPOT brk")
        assert c.step(bs["conductor"], bs, _ctx(T0 + 300, [o])) is None and "owner" not in bs["conductor"].ctl
        assert paper.try_fill_entry(bs["A"], _ctx(T0 + 301, [dict(o, age=0.2)]))[0]
        paper.close_trade(bs["A"], _ctx(T0 + 400, [dict(o, ltp=180.0)]), 180.0, "TRAIL", dict(o, ltp=180.0))
    finally:
        rules.register_rules = real
    rows = [json.loads(x) for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    blocks = [x for x in rows if x["event"] == "rule_block"]
    assert len(blocks) == 1 and "R-D: veto 1 (acct_losses_today = 1 >= 1)" in blocks[0]["why"]
    assert len(bs["conductor"].trades) == 1 and len(bs["A"].trades) == 2      # the book traded twice, the account once
    # the offline simulator, from the book's two recorded trades, says the same
    books = {"A": {"trades": bs["A"].trades}}
    off = sim.simulate_day(DAY, books, cond.active_entries(pool, DAY, ""), {"A": 0}, reg=reg)
    assert off["n"] == 1 and off["counts"]["rule_block"] == 1 and off["trades"][0]["pnl_rs"] < 0


# ── 3. the old pool stays on as a shadow account ────────────────────────────────
def test_the_account_as_it_traded_until_16_nov_is_kept_as_a_shadow():
    names = list(config.VARIANTS)
    v = config.VARIANTS["conductor_v1"]
    assert v.get("conductor") and v.get("shadow_policy") == "v1" and v.get("twin") and config.validate() == []
    v1 = cond.AdaptiveConductor("2026-12-01", names, "v1", "conductor_v1", log_dir="")
    assert [m["book"] for m in v1.members] == ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]
    assert all(m.get("rule") is None for m in v1.members)                    # every trigger taken, as until 16 Nov
    assert v1.admit(v1.members[0], {"key": "NIFTY|OPT|2026-12-01|25000|CE"}, None, {}, {"now_s": 0.0}) is None
    assert cond.offline_admit("v1")(0.0, None, {}, [], {}) is None
    assert cond.V1_DAY == "2026-11-16"
    assert "conductor_v1" in learning.SHADOW_ACCOUNTS


# ── 4. the owner's at-or-in-the-money rule, at the account ──────────────────────
def test_the_account_refuses_an_option_under_the_delta_line_whatever_book_brings_it(tmp_path):
    """From 17 Nov the pool holds books of other families; some aim at |delta| 0.46 on normal days. The owner's rule
    (|delta| >= 0.52) is enforced by the account itself, the same in the engine and in the offline simulator."""
    assert config.CONDUCTOR_MIN_DELTA == 0.52 == config.MIN_ABS_DELTA
    assert cond.delta_block({"delta": 0.53}) is None and cond.delta_block({"delta": -0.61}) is None
    assert "under 0.52" in cond.delta_block({"delta": 0.46}) and "under 0.52" in cond.delta_block({"delta": -0.43})
    assert cond.delta_block({}) is None and cond.delta_block(None, {"delta_in": None}) is None   # unknown: not refused
    assert "under 0.52" in cond.delta_block({}, {"delta_in": -0.40})          # the trade's own delta when the photo has none
    pool = {"entries": [{"book": "A", "rule": None, "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01"}]}
    bs = {"A": paper.Book("A", config.VARIANTS["spot_dc12_t12"], DAY),
          "conductor": paper.Book("conductor", config.VARIANTS["conductor"], DAY)}
    c = cond.Conductor(DAY, ["A", "conductor"], pool=pool, log_dir=str(tmp_path))
    o = _opt()
    paper.request_entry(bs["A"], _ctx(T0, [o]), o, "SPOT brk")
    bs["A"].ctl["pending_entry"]["weather_trig"] = {"delta": 0.46}
    assert c.step(bs["conductor"], bs, _ctx(T0, [o])) is None and "owner" not in bs["conductor"].ctl
    bs["A"].ctl.pop("pending_entry")
    paper.request_entry(bs["A"], _ctx(T0 + 60, [o]), o, "SPOT brk")
    bs["A"].ctl["pending_entry"]["weather_trig"] = {"delta": 0.55}
    assert c.step(bs["conductor"], bs, _ctx(T0 + 60, [o]))[0] == "owner"
    rows = [json.loads(x) for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert [x["why"] for x in rows if x["event"] == "rule_block"] == ["account rule: |delta| 0.46 is under 0.52 (at or in the money only)"]
    tr = lambda t, d: {"t_in": t, "t_out": t + 60, "entry": 100.0, "exit": 110.0, "key": o["key"], "ret_pct": 10.0, "weather_trig": {"delta": d}}  # noqa: E731
    off = sim.simulate_day(DAY, {"A": {"trades": [tr(T0, 0.46), tr(T0 + 600, 0.55)]}}, cond.active_entries(pool, DAY, ""), {"A": 0})
    assert off["n"] == 1 and off["counts"]["rule_block"] == 1 and off["trades"][0]["t_in"] == T0 + 600


# ── 5. tiers and the take-over ──────────────────────────────────────────────────
def _two_tier(folder, rule=None):
    os.makedirs(folder, exist_ok=True)
    pool = {"entries": [{"book": "M", "rule": rule, "standing": "full", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1},
                        {"book": "F", "rule": None, "standing": "low", "ret_per_trade": 9.0, "from": "2026-11-01", "tier": 2}]}
    bs = {"M": paper.Book("M", config.VARIANTS["spot_dc12_t12"], DAY), "F": paper.Book("F", config.VARIANTS["spot_dc12_t12"], DAY),
          "conductor": paper.Book("conductor", config.VARIANTS["conductor"], DAY)}
    return pool, bs, cond.Conductor(DAY, ["M", "F", "conductor"], pool=pool, log_dir=str(folder))


def _enter(c, bs, name, t, o):
    paper.request_entry(bs[name], _ctx(t, [o]), o, "SPOT brk")
    r = c.step(bs["conductor"], bs, _ctx(t, [o]))
    assert paper.try_fill_entry(bs[name], _ctx(t + 1, [dict(o, age=0.2)]))[0]
    return r


def test_tiers_order_the_pool_and_the_main_family_wins_a_tie(tmp_path):
    pool, bs, c = _two_tier(tmp_path)
    assert [m["book"] for m in c.members] == ["M", "F"]                      # tier 1 first, whatever the return figure
    assert cond.tier_of({"tier": 2}) == 2 and cond.tier_of({}) == 1 and cond.tier_of({"tier": "x"}) == 1
    assert cond.pool_problems({"entries": [dict(pool["entries"][0], tier=3)]}, variants={"M": {}}) != []
    o, p = _opt(25000, "CE"), _opt(25000, "PE")
    paper.request_entry(bs["F"], _ctx(T0, [o, p]), p, "x")                   # both fire on one second
    paper.request_entry(bs["M"], _ctx(T0, [o, p]), o, "x")
    r = c.step(bs["conductor"], bs, _ctx(T0, [o, p]))
    assert r[0] == "owner" and r[1]["book"] == "M" and r[1]["tier"] == 1


def test_the_main_family_takes_the_account_over_from_a_filler(tmp_path):
    pool, bs, c = _two_tier(tmp_path)
    put, call = _opt(25000, "PE", 100.0), _opt(25000, "CE", 150.0)
    assert _enter(c, bs, "F", T0, put)[0] == "owner"
    assert c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))[0] == "entry" and bs["conductor"].pos["tier"] == 2
    cap0 = bs["conductor"].capital
    # the main family fires while the account holds the filler's put, which now trades at 108
    now_put = dict(put, ltp=108.0, bid=107.8, ask=108.2, age=0.3)
    paper.request_entry(bs["M"], _ctx(T0 + 300, [now_put, call]), call, "COUNCIL pb")
    r = c.step(bs["conductor"], bs, _ctx(T0 + 300, [now_put, call]))
    assert r[0] == "exit" and r[1]["reason"] == "TAKEOVER by M" and r[1]["takeover"] == "M"
    assert r[1]["exit"] == 107.8                                             # the BID: what an immediate sale gets, not the last print
    assert bs["conductor"].pos is None and bs["conductor"].ctl["owner"]["book"] == "M"      # flat, waiting for M's fill
    assert bs["conductor"].capital > cap0 and bs["F"].pos is not None        # the filler book keeps its own trade
    assert paper.try_fill_entry(bs["M"], _ctx(T0 + 301, [now_put, dict(call, age=0.2)]))[0]
    r = c.step(bs["conductor"], bs, _ctx(T0 + 301, [now_put, call]))
    assert r[0] == "entry" and bs["conductor"].pos["src"] == "M" and bs["conductor"].pos["tier"] == 1
    # the filler closing its own trade later does not touch the account
    paper.close_trade(bs["F"], _ctx(T0 + 400, [dict(put, ltp=90.0)]), 90.0, "STOP", dict(put, ltp=90.0))
    assert c.step(bs["conductor"], bs, _ctx(T0 + 400, [now_put, call])) is None and bs["conductor"].pos["src"] == "M"
    ev = [json.loads(x) for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert [x["event"] for x in ev if x["event"] != "flat"] == ["owner", "entry", "takeover", "exit", "owner", "entry"]
    assert [x for x in ev if x["event"] == "takeover"][0]["to"] == "M"
    # the offline simulator prices the same take-over when it is given the option's price at that second
    paper.close_trade(bs["M"], _ctx(T0 + 900, [dict(call, ltp=165.0)]), 165.0, "TRAIL", dict(call, ltp=165.0))
    books = {"M": {"trades": bs["M"].trades}, "F": {"trades": bs["F"].trades}}
    ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
    off = sim.simulate_day(DAY, books, ms, {"M": 0, "F": 1}, price_at=lambda held, when: 108.0)
    assert off["counts"]["takeover"] == 1 and [t["src"] for t in off["trades"]] == ["F", "M"]
    assert off["trades"][0]["exit"] == 108.0 and off["trades"][0]["reason"] == "TAKEOVER by M" and off["trades"][1]["exit"] == 165.0
    plain = sim.simulate_day(DAY, books, ms, {"M": 0, "F": 1})               # no price: the trigger is lost, as before
    assert plain["counts"]["takeover"] == 0 and plain["counts"]["occupied"] == 1 and [t["src"] for t in plain["trades"]] == ["F"]


def test_no_take_over_without_a_fresh_quote_in_a_blackout_from_the_main_family_or_against_a_rule(tmp_path):
    put, call = _opt(25000, "PE", 100.0), _opt(25000, "CE", 150.0)
    # 1. the held option's quote is old: no take-over, the trigger is logged as occupied
    pool, bs, c = _two_tier(tmp_path / "a")
    _enter(c, bs, "F", T0, put)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
    old = dict(put, ltp=108.0, age=config.EXIT_QUOTE_STALE_S + 1.0)
    paper.request_entry(bs["M"], _ctx(T0 + 300, [old, call]), call, "x")
    assert c.step(bs["conductor"], bs, _ctx(T0 + 300, [old, call])) is None and bs["conductor"].pos["src"] == "F"
    ev = [json.loads(x)["event"] for x in open(tmp_path / "a" / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert "takeover_skipped" in ev and "occupied" in ev and "takeover" not in ev
    # 2. a blackout: nothing is bought, so nothing is handed over
    pool, bs, c = _two_tier(tmp_path / "b")
    _enter(c, bs, "F", T0, put)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
    paper.request_entry(bs["M"], _ctx(T0 + 300, [put, call]), call, "x")
    assert c.step(bs["conductor"], bs, dict(_ctx(T0 + 300, [dict(put, age=0.2), call]), blackout={"on": True})) is None
    assert bs["conductor"].pos["src"] == "F"
    # 3. the account holds a MAIN-family trade: nothing takes it over
    pool, bs, c = _two_tier(tmp_path / "c")
    _enter(c, bs, "M", T0, call)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [call]))
    paper.request_entry(bs["F"], _ctx(T0 + 300, [put, dict(call, age=0.2)]), put, "x")
    assert c.step(bs["conductor"], bs, _ctx(T0 + 300, [put, dict(call, age=0.2)])) is None and bs["conductor"].pos["src"] == "M"
    # 4. the main family's trigger is refused by its own rule: the filler trade stays
    reg = {"R-N": {"id": "R-N", "allow_all": [{"factor": "never", "op": ">=", "line": 1}]}}
    pool, bs, c = _two_tier(tmp_path / "d", rule="R-N")
    real = rules.register_rules
    rules.register_rules = lambda path=None: reg
    try:
        _enter(c, bs, "F", T0, put)
        c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
        paper.request_entry(bs["M"], _ctx(T0 + 300, [dict(put, age=0.2), call]), call, "x")
        assert c.step(bs["conductor"], bs, _ctx(T0 + 300, [dict(put, age=0.2), call])) is None
        assert bs["conductor"].pos["src"] == "F"
    finally:
        rules.register_rules = real


def test_the_combined_leader_is_c20_9y_with_both_exit_changes():
    from apex.engine.council import c20_9y, c20_9y_st15, c20_9y_tp60, c20_9y_ts
    s = c20_9y_ts.Strategy()
    assert isinstance(s, c20_9y_tp60.Strategy) and isinstance(s, c20_9y_st15._StallMixin) and isinstance(s, c20_9y.Strategy)
    assert config.VARIANTS["ts_c20_9y"]["council"] == "c20_9y_ts" and config.VARIANTS["ts_c20_9y"].get("twin")


# ── 6. the bench, and the worked-out items ──────────────────────────────────────
def _seed(tmp_path, rows, name="seed.json"):
    p = tmp_path / name
    with open(p, "w", encoding="utf-8") as fh:
        json.dump({"books": {"F": rows}}, fh)
    return str(p)


def test_the_bench_reads_a_fillers_own_record_by_kind_of_day(tmp_path):
    none = str(tmp_path / "none.json")
    win = [[f"2026-11-{d:02d}", False, 6.0] for d in range(2, 12)]           # ten normal days, one winner each
    rows = cond.bench_rows("F", _seed(tmp_path, win), none)
    ok, why = cond.bench_verdict("F", "2026-11-17", False, rows)
    assert ok and "last 8 normal sessions, 8 trades, mean +6.0 %" in why     # only the last 8 sessions of that kind
    assert cond.bench_verdict("F", "2026-11-17", True, rows) == (True, "F: 0 trade(s) on its last 0 expiry session(s): too few to bench")
    # a losing run on normal days benches it on normal days only
    lose = [[f"2026-11-{d:02d}", False, -5.0] for d in range(2, 12)] + [["2026-11-03", True, 9.0]] * 6
    rows = cond.bench_rows("F", _seed(tmp_path, lose), none)
    ok, why = cond.bench_verdict("F", "2026-11-17", False, rows)
    assert not ok and "BENCHED on normal days" in why
    assert cond.bench_verdict("F", "2026-11-17", True, rows)[0]              # its expiry-day record is its own
    # one big winner does not keep a losing book in: the record must be positive without its best trade
    one = [[f"2026-11-{d:02d}", False, -2.0] for d in range(2, 9)] + [["2026-11-10", False, 60.0]]
    ok, why = cond.bench_verdict("F", "2026-11-17", False, cond.bench_rows("F", _seed(tmp_path, one), none))
    assert not ok and "without its best" in why
    # only earlier days are read, and under five trades there is no verdict
    assert cond.bench_verdict("F", "2026-11-04", False, cond.bench_rows("F", _seed(tmp_path, lose), none))[0]
    # the live record replaces the seed for the same day
    live = _seed(tmp_path, [["2026-11-11", False, 50.0]], "live.json")
    rows = cond.bench_rows("F", _seed(tmp_path, lose), live)
    assert [r for r in rows if r[0] == "2026-11-11"] == [("2026-11-11", False, 50.0)]
    assert cond.bench_rows("F", none, none) == [] and cond.bench_verdict("F", "2026-11-17", False, [])[0]


def test_the_account_refuses_a_benched_filler_and_never_benches_the_main_family(tmp_path, monkeypatch):
    lose = [[f"2026-11-{d:02d}", False, -5.0] for d in range(2, 12)]
    monkeypatch.setattr(cond, "BENCH_SEED", _seed(tmp_path, lose))
    pool, bs, c = _two_tier(tmp_path / "x")
    o = _opt(25000, "CE")                                                    # an option that does not expire today...
    o = dict(o, key="NIFTY|OPT|2026-11-24|25000|CE", expiry="2026-11-24")    # ... so today is a normal day for it
    paper.request_entry(bs["F"], _ctx(T0, [o]), o, "x")
    assert c.step(bs["conductor"], bs, _ctx(T0, [o])) is None and "owner" not in bs["conductor"].ctl
    rows = [json.loads(x) for x in open(tmp_path / "x" / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert any(x["event"] == "rule_block" and "BENCHED on normal days" in x["why"] for x in rows)
    bs["F"].ctl.pop("pending_entry")
    paper.request_entry(bs["M"], _ctx(T0 + 60, [o]), o, "x")                 # the main family is not on the bench
    assert c.step(bs["conductor"], bs, _ctx(T0 + 60, [o]))[0] == "owner"
    # the offline simulator, with the bench switched on, refuses the same filler trade
    tr = {"t_in": T0, "t_out": T0 + 60, "entry": 100.0, "exit": 110.0, "key": o["key"], "ret_pct": 10.0, "weather_trig": {"delta": 0.55}}
    ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
    assert sim.simulate_day(DAY, {"F": {"trades": [tr]}}, ms, {"M": 0, "F": 1}, bench={})["counts"]["rule_block"] == 1
    assert sim.simulate_day(DAY, {"F": {"trades": [tr]}}, ms, {"M": 0, "F": 1})["n"] == 1      # bench off: research mode


def test_the_evening_writes_the_fillers_record_and_reports_the_bench(tmp_path):
    days = {"lvl_trail_re": {"2026-11-17": [{"key": "NIFTY|OPT|2026-11-17|25000|CE", "ret_pct": 12.0},
                                            {"key": "NIFTY|OPT|2026-11-17|25000|PE", "ret_pct": -7.0}],
                             "2026-11-18": [{"key": "NIFTY|OPT|2026-11-24|25100|CE", "ret_pct": 4.0}]},
            "c20_9y": {"2026-11-17": [{"key": "NIFTY|OPT|2026-11-17|25000|CE", "ret_pct": 1.0}]}}
    p = str(tmp_path / "bench.json")
    books, out = learning.bench_record(days, path=p)
    assert books == sorted(cond.filler_rules()) and "lvl_trail_re" in books and "sq_expand" in books   # + the shadow fillers
    assert out["lvl_trail_re"] == [["2026-11-17", True, 12.0, None], ["2026-11-17", True, -7.0, None], ["2026-11-18", False, 4.0, None]]
    assert json.load(open(p, encoding="utf-8"))["books"]["lvl_trail_re"] == out["lvl_trail_re"]
    assert "c20_9y" not in out                                               # the main family is never on the bench
    lines = "\n".join(learning.bench_lines("2026-11-18", books))
    assert "| lvl_trail_re | normal | in:" in lines and "| lvl_trail_re | expiry | in:" in lines


def test_worked_out_items_put_the_room_in_the_options_own_units():
    w = {"delta": 0.527, "premium": 110.85, "dist_hi": 38.6, "dist_lo": 95.3, "piv_next_ahead": 36.13}   # 16 Nov, 10:03
    d = rules.derived(w)
    assert abs(d["need10_pts"] - 21.034) < 0.01 and d["room_ext_pts"] == 38.6 and abs(d["room_ext_x"] - 1.835) < 0.01
    assert abs(d["room_lvl_x"] - 1.718) < 0.01                               # the pivot is nearer than the day's high
    p = rules.derived({"delta": -0.6, "premium": 100.0, "dist_hi": 5.0, "dist_lo": 40.0})
    assert p["room_ext_pts"] == 40.0 and abs(p["room_ext_x"] - 2.4) < 1e-6 and p["room_lvl_x"] == p["room_ext_x"]   # a put looks down
    assert rules.derived({}) == {} and rules.derived(None) == {} and rules.derived({"delta": 0.5}) == {}
    assert rules.derived({"delta": 0.5, "premium": 100.0}) == {"need10_pts": 20.0}
    rule = {"id": "R-T", "block_any": [[{"factor": "room_ext_x", "op": "<", "line": 0.5}]]}
    near = dict(w, dist_hi=8.0)
    assert rules.generic(rule, dict(near, **rules.derived(near))).startswith("R-T: veto 1 (room_ext_x")
    assert rules.generic(rule, dict(w, **rules.derived(w))) is None


# ── 7. the pool file itself, the shadow accounts beside it, the evening's funnel ─
def test_the_pool_from_17_nov_is_the_main_family_then_the_filler(proposed_pool):
    pool = cond.load_pool()
    assert cond.pool_problems(pool, variants=config.VARIANTS) == [] and config.validate() == []
    order = {b: i for i, b in enumerate(config.VARIANTS)}
    new = sorted(cond.active_entries(pool, "2026-11-17", ""), key=lambda e: cond.priority_key(e, order))
    assert [(m["book"], m.get("rule"), cond.tier_of(m)) for m in new] == [
        ("st15_c20_9y", None, 1), ("c20_9s", "R-021", 1), ("c20_9v", "R-021", 1), ("c20_9x", "R-021", 1), ("c20_9t", "R-021", 1),
        ("lvl_trail_re", "R-022", 2)]
    old = cond.active_entries(pool, "2026-11-16", "")
    assert sorted(m["book"] for m in old) == ["c20_9s", "c20_9t", "c20_9v", "c20_9x", "c20_9y"]
    assert all(m.get("rule") is None for m in old)                           # 16 Nov traded the unrestricted five
    # an old tape run with APEX_POOL_ASOF=2026-11-17 trades the new pool; without it, the pool of its own day
    assert [m["book"] for m in cond.active_entries(pool, "2026-10-22", "2026-11-17")] == [m["book"] for m in cond.active_entries(pool, "2026-11-17", "")]
    assert "st15_c20_9y" not in [m["book"] for m in cond.active_entries(pool, "2026-10-22", "")]
    reg = rules.register_rules()
    for rid in ("R-021", "R-022", "R-023", "R-024", "R-025", "R-026", "R-027", "R-028", "R-029", "R-030", "R-031"):
        assert rules.rule_problems(reg[rid]) == [], rid
    assert all(reg[r].get("shadow") for r in cond.GUARDS.values())           # the guards are shadow rules, not live ones
    assert not reg["R-021"].get("shadow") and not reg["R-022"].get("shadow")
    # the two live rules, on a photograph
    assert rules.generic(reg["R-021"], {"expiry_day": 1.0}).startswith("R-021") and rules.generic(reg["R-021"], {"expiry_day": 0.0}) is None
    assert rules.generic(reg["R-021"], {}) is None                           # a veto: an unknown item never blocks
    assert rules.generic(reg["R-022"], {"vwap_side_with": 1.0}) is None
    assert rules.generic(reg["R-022"], {"vwap_side_with": 0.0}) and rules.generic(reg["R-022"], {})   # a permission: unknown refuses


def test_the_main_family_alone_and_the_five_guards_run_as_shadow_accounts(tmp_path, proposed_pool):
    names = list(config.VARIANTS)
    assert "g5" not in cond.GUARDS and "conductor_g5" not in config.VARIANTS   # R-027 withdrawn: not the same live as in a replay
    assert rules.register_rules()["R-027"].get("withdrawn") and rules.register_rules()["R-024"].get("caution")
    for a in ("conductor_m", "conductor_g1", "conductor_g2", "conductor_g3", "conductor_g4"):
        assert config.VARIANTS[a].get("conductor") and config.VARIANTS[a].get("twin") and a in learning.SHADOW_ACCOUNTS
    m = cond.AdaptiveConductor("2026-11-17", names, "main", "conductor_m", log_dir="")
    assert [x["book"] for x in m.members] == ["st15_c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]   # no filler
    g = cond.AdaptiveConductor("2026-11-17", names, "g2", "conductor_g2", log_dir="")
    assert [x["book"] for x in g.members][-1] == "lvl_trail_re" and len(g.members) == 6                  # the live pool
    main, filler = g.members[0], g.members[-1]
    near = {"delta": 0.55, "premium": 110.0, "dist_hi": 8.0, "dist_lo": 90.0}       # needs 20 points, the high is 8 away
    far = dict(near, dist_hi=40.0)
    ctx = {"now_s": T0, "now_dt": datetime.fromtimestamp(T0, config.IST), "episode": None}
    assert g.admit(main, {"weather_trig": near}, None, {}, ctx).startswith("R-024")
    assert g.admit(main, {"weather_trig": far}, None, {}, ctx) is None
    assert g.admit(main, {"weather_trig": {}}, None, {}, ctx) is None               # unknown never blocks
    assert g.admit(filler, {"weather_trig": near}, None, {}, ctx) is None           # a guard reads the main family only
    off = cond.offline_admit("g2")
    assert off(T0, main, {"weather_trig": near}, [], {}).startswith("R-024") and off(T0, main, {"weather_trig": far}, [], {}) is None
    assert off(T0, filler, {"weather_trig": near}, [], {}) is None
    # each guard refuses the photograph its rule describes and passes a plain one
    plain = {"delta": 0.55, "premium": 110.0, "dist_hi": 80.0, "dist_lo": 80.0, "piv_next_ahead": 70.0, "expiry_day": 0.0,
             "vix_chg5": 0.01, "prem_rv5": 2.0, "hmm_p": 0.95}
    bad = {"g1": dict(plain, piv_next_ahead=6.0), "g2": dict(plain, dist_hi=6.0), "g3": dict(plain, delta=-0.55, vix_chg5=-0.03),
           "g4": dict(plain, prem_rv5=1.2)}
    for pol, rid in cond.GUARDS.items():
        f = cond.offline_admit(pol)
        assert f(T0, main, {"weather_trig": plain}, [], {}) is None, pol
        assert f(T0, main, {"weather_trig": bad[pol]}, [], {}).startswith(rid), pol
    # g1 is a normal-day rule: on an expiry day it passes the same photograph
    assert cond.offline_admit("g1")(T0, main, {"weather_trig": dict(bad["g1"], expiry_day=1.0)}, [], {}) is None


def test_the_evening_funnel_counts_take_overs_and_names_the_refusals(tmp_path):
    from apex.conductor import funnel
    pool, bs, c = _two_tier(tmp_path)
    put, call = _opt(25000, "PE", 100.0), _opt(25000, "CE", 150.0)
    _enter(c, bs, "F", T0, put)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
    now_put = dict(put, ltp=108.0, bid=107.8, ask=108.2, age=0.3)
    paper.request_entry(bs["M"], _ctx(T0 + 300, [now_put, call]), call, "x")
    c.step(bs["conductor"], bs, _ctx(T0 + 300, [now_put, call]))
    paper.try_fill_entry(bs["M"], _ctx(T0 + 301, [now_put, dict(call, age=0.2)]))
    c.step(bs["conductor"], bs, _ctx(T0 + 301, [now_put, call]))
    paper.close_trade(bs["M"], _ctx(T0 + 900, [dict(call, ltp=165.0)]), 165.0, "TRAIL", dict(call, ltp=165.0))
    c.step(bs["conductor"], bs, _ctx(T0 + 900, [dict(call, ltp=165.0)]))
    low = dict(call, key=f"NIFTY|OPT|{DAY}|25100|CE")                        # a trigger the delta line refuses
    paper.request_entry(bs["F"], _ctx(T0 + 1200, [low]), low, "x")
    bs["F"].ctl["pending_entry"]["weather_trig"] = {"delta": 0.40}
    assert c.step(bs["conductor"], bs, _ctx(T0 + 1200, [low])) is None
    text = "\n".join(funnel.lines(DAY, "conductor", paper_dir=str(tmp_path)))
    assert "| Filler trades handed over to the main family (take-over) | 1 |" in text
    assert "| Not taken: refused by a rule, the bench or the delta line | 1 |" in text
    assert "| Trades closed | 2, 2 in profit |" in text and "Refusals by reason: 1 x the delta line." in text


# ── 8. the shadow fillers: more idle-time books, each behind its own rule ───────
def test_each_shadow_filler_is_the_live_pool_plus_one_book_behind_its_rule(tmp_path):
    names = list(config.VARIANTS)
    reg = rules.register_rules()
    live = [m["book"] for m in cond.Conductor("2026-11-17", names, log_dir="").members]
    for pol, (books, rid) in cond.SHADOW_FILLERS.items():
        a = "conductor_" + pol
        assert config.VARIANTS[a].get("shadow_policy") == pol and a in learning.SHADOW_ACCOUNTS
        acc = cond.AdaptiveConductor("2026-11-17", names, pol, a, log_dir="")
        assert [m["book"] for m in acc.members] == live + list(books)        # the live pool first, the extra book last
        extra = acc.members[-1]
        assert extra["rule"] == rid and cond.tier_of(extra) == 2 and (rid is None or rules.rule_problems(reg[rid]) == [])
        assert acc.admit(extra, {}, None, {}, {"now_s": T0}) is None         # its rule is on the pool row, not in admit
        assert cond.offline_admit(pol)(T0, extra, {}, [], {}) is None
    # R-028: a quiet retest, and only in the contract's last two sessions
    q = {"rv_ratio": 0.8, "expiry_day": False, "day_before_expiry": True}
    assert rules.generic(reg["R-028"], q) is None and rules.generic(reg["R-028"], dict(q, expiry_day=True, day_before_expiry=False)) is None
    assert rules.generic(reg["R-028"], dict(q, day_before_expiry=False)).startswith("R-028: veto 1")
    assert rules.generic(reg["R-028"], dict(q, rv_ratio=1.2)).startswith("R-028: needs rv_ratio < 1")
    assert rules.generic(reg["R-028"], {"expiry_day": True}).startswith("R-028: rv_ratio unknown")
    # R-029 reads the account's idle minutes: since its last exit, or since 09:15 when it has not traded
    assert cond.acct_items([], T0, "CE")["acct_idle_min"] == 75.0             # 10:30, nothing traded yet
    assert cond.acct_items([{"pnl_rs": 1.0, "t_out": T0 - 600}], T0, "CE")["acct_idle_min"] == 10.0
    assert rules.generic(reg["R-029"], cond.acct_items([], T0)) is None
    assert rules.generic(reg["R-029"], cond.acct_items([{"pnl_rs": 1.0, "t_out": T0 - 600}], T0)).startswith("R-029: needs acct_idle_min >= 30")


def test_a_shadow_filler_trades_only_when_its_rule_says_and_hands_over_like_the_live_one(tmp_path):
    """The engine account and the offline twin, on one day: the idle rule refuses the extra book 10 minutes after the
    account's last exit and admits it 40 minutes after; a main-family trigger then takes the account over."""
    reg = {"R-I": {"id": "R-I", "allow_all": [{"factor": "acct_idle_min", "op": ">=", "line": 30.0}]}}
    pool = {"entries": [{"book": "M", "rule": None, "standing": "full", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1},
                        {"book": "F", "rule": "R-I", "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 2}]}
    bs = {"M": paper.Book("M", config.VARIANTS["spot_dc12_t12"], DAY), "F": paper.Book("F", config.VARIANTS["spot_dc12_t12"], DAY),
          "conductor": paper.Book("conductor", config.VARIANTS["conductor"], DAY)}
    c = cond.Conductor(DAY, ["M", "F", "conductor"], pool=pool, log_dir=str(tmp_path))
    put, call = _opt(25000, "PE", 100.0), _opt(25000, "CE", 150.0)
    real = rules.register_rules
    rules.register_rules = lambda path=None: reg
    try:
        assert _enter(c, bs, "M", T0, call)[0] == "owner"                    # the main family trades and closes
        c.step(bs["conductor"], bs, _ctx(T0 + 1, [call]))
        paper.close_trade(bs["M"], _ctx(T0 + 60, [dict(call, ltp=160.0)]), 160.0, "TRAIL", dict(call, ltp=160.0))
        assert c.step(bs["conductor"], bs, _ctx(T0 + 60, [dict(call, ltp=160.0)]))[0] == "exit"
        t1 = T0 + 60 + 600                                                   # 10 minutes idle: refused
        paper.request_entry(bs["F"], _ctx(t1, [put]), put, "x")
        assert c.step(bs["conductor"], bs, _ctx(t1, [put])) is None and "owner" not in bs["conductor"].ctl
        assert paper.try_fill_entry(bs["F"], _ctx(t1 + 1, [dict(put, age=0.2)]))[0]
        paper.close_trade(bs["F"], _ctx(t1 + 30, [put]), 100.0, "TIME", put)
        t2 = T0 + 60 + 2400                                                  # 40 minutes idle: taken
        assert _enter(c, bs, "F", t2, put)[0] == "owner"
        assert c.step(bs["conductor"], bs, _ctx(t2 + 1, [put]))[0] == "entry" and bs["conductor"].pos["tier"] == 2
        now_put = dict(put, ltp=104.0, bid=103.8, ask=104.2, age=0.3)        # the main family fires: take-over
        paper.request_entry(bs["M"], _ctx(t2 + 300, [now_put, call]), call, "x")
        r = c.step(bs["conductor"], bs, _ctx(t2 + 300, [now_put, call]))
        assert r[0] == "exit" and r[1]["reason"] == "TAKEOVER by M" and r[1]["exit"] == 103.8
    finally:
        rules.register_rules = real
    rows = [json.loads(x) for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert [x["why"] for x in rows if x["event"] == "rule_block"] == ["R-I: needs acct_idle_min >= 30, it is 10"]
    # the offline twin, from the books' recorded trades, refuses and admits the same two triggers
    paper.close_trade(bs["F"], _ctx(t2 + 600, [put]), 99.0, "STOP", put)
    ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
    off = sim.simulate_day(DAY, {"M": {"trades": bs["M"].trades}, "F": {"trades": bs["F"].trades}}, ms, {"M": 0, "F": 1}, reg=reg)
    assert off["counts"]["rule_block"] == 1 and [t["src"] for t in off["trades"]] == ["M", "F"]


def test_the_bench_judges_a_filler_inside_the_scenario_of_its_own_rule(tmp_path):
    """Owner, 16 Nov: a book "will work only when the past data suggests that they are profitable under a particular
    scenario". The record is the filler's own trades that its rule would have let it take."""
    reg = rules.register_rules()
    assert cond.filler_rules()["lvl_trail_re"] == "R-022" and cond.filler_rules()["p02_top1"] is None
    assert {"lvl_trail_re", "spot_dc12_t12", "orbfade", "t28_fill", "n02_ctl_mr", "p02_top1", "n02_relax", "sq_expand",
            "rev_fbreak"} <= set(cond.filler_rules())
    assert cond.in_scenario("R-022", {"vwap_side_with": True}, reg) == 1 and cond.in_scenario("R-022", {"vwap_side_with": False}, reg) == 0
    assert cond.in_scenario("R-022", {}, reg) is None and cond.in_scenario(None, {}) == 1      # no photograph; no rule
    assert cond.in_scenario("R-029", {"vwap_side_with": True}, reg) is None                    # a rule on the account's state
    # rows marked 0 are not the filler's record: a book that loses outside its scenario and wins inside it stays in
    none = str(tmp_path / "none.json")
    rows = [[f"2026-11-{d:02d}", False, -6.0, 0] for d in range(2, 12)] + [[f"2026-11-{d:02d}", False, 5.0, 1] for d in range(2, 12)]
    got = cond.bench_rows("F", _seed(tmp_path, rows), none)
    assert len(got) == 10 and all(r[2] == 5.0 for r in got)
    assert cond.bench_verdict("F", "2026-11-17", False, got)[0]
    allrows = cond.bench_rows("F", _seed(tmp_path, [r[:3] for r in rows], "plain.json"), none)   # unmarked rows all count
    assert len(allrows) == 20 and not cond.bench_verdict("F", "2026-11-17", False, allrows)[0]
    # the evening marks today's trades from today's paper file and keeps what it wrote for earlier days
    key = "NIFTY|OPT|2026-11-24|25000|CE"
    days = {"lvl_trail_re": {"2026-11-18": [{"key": key, "time_in": "10:01:00", "ret_pct": 9.0},
                                            {"key": key, "time_in": "11:30:00", "ret_pct": -5.0}]}}
    paper_dir = tmp_path / "paper"
    os.makedirs(paper_dir)
    with open(paper_dir / "2026-11-18.json", "w", encoding="utf-8") as fh:
        json.dump({"lvl_trail_re": {"trades": [{"key": key, "time_in": "10:01:00", "weather_trig": {"vwap_side_with": True}},
                                               {"key": key, "time_in": "11:30:00", "weather_trig": {"vwap_side_with": False}}]}}, fh)
    p = str(tmp_path / "bench.json")
    _b, out = learning.bench_record(days, path=p, today="2026-11-18", paper_dir=str(paper_dir))
    assert out["lvl_trail_re"] == [["2026-11-18", False, 9.0, 1], ["2026-11-18", False, -5.0, 0]]
    days["lvl_trail_re"]["2026-11-19"] = [{"key": key, "time_in": "10:05:00", "ret_pct": 3.0}]
    _b, out = learning.bench_record(days, path=p, today="2026-11-19", paper_dir=str(paper_dir))   # no paper file for the 19th
    assert out["lvl_trail_re"] == [["2026-11-18", False, 9.0, 1], ["2026-11-18", False, -5.0, 0], ["2026-11-19", False, 3.0, None]]
    assert [r[2] for r in cond.bench_rows("lvl_trail_re", none, p)] == [9.0, 3.0]
    # days the research seed already covers are not written again (the seed holds their scenario marks)
    days["lvl_trail_re"]["2026-11-10"] = [{"key": key, "time_in": "10:05:00", "ret_pct": -50.0}]
    _b, out = learning.bench_record(days, path=p, today="2026-11-19", paper_dir=str(paper_dir))
    assert all(r[0] > "2026-11-16" for r in out["lvl_trail_re"])


def test_the_seed_file_gives_every_filler_a_starting_record():
    seed = json.load(open(cond.BENCH_SEED, encoding="utf-8"))
    assert seed["through"] == "2026-11-16" and set(cond.filler_rules()) <= set(seed["books"])
    assert all(len(r) == 4 for rows in seed["books"].values() for r in rows)
    ok, why = cond.bench_verdict("lvl_trail_re", "2026-11-17", True)          # tomorrow, an expiry day: the live filler is in
    assert ok and "expiry sessions" in why
    assert cond.bench_verdict("lvl_trail_re", "2026-11-18", False)[0]


def test_one_bench_cache_serves_many_days(tmp_path, monkeypatch):
    """The offline twin is handed one cache for a run of days: a verdict worked out for one day must not serve another."""
    lose = [[f"2026-11-{d:02d}", False, -5.0] for d in range(10, 17)]
    monkeypatch.setattr(cond, "BENCH_SEED", _seed(tmp_path, lose))
    pool = {"entries": [{"book": "F", "rule": None, "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 2}]}
    ms = cond.active_entries(pool, DAY, "")
    tr = {"t_in": T0, "t_out": T0 + 60, "entry": 100.0, "exit": 110.0, "key": "NIFTY|OPT|2026-11-24|25000|CE", "ret_pct": 10.0,
          "weather_trig": {"delta": 0.55}}
    cache = {}
    early = sim.simulate_day("2026-11-12", {"F": {"trades": [tr]}}, ms, {"F": 0}, bench=cache)    # two earlier trades: no verdict
    late = sim.simulate_day("2026-11-17", {"F": {"trades": [tr]}}, ms, {"F": 0}, bench=cache)     # seven losers behind it
    assert early["n"] == 1 and late["n"] == 0 and late["counts"]["rule_block"] == 1
    assert {k[0] for k in cache} == {"2026-11-12", "2026-11-17"}


def test_a_step_with_no_trigger_reads_no_file(tmp_path, monkeypatch):
    """22 accounts step on every tick. A step on which no pool book fires must not read the register (a file stat):
    16 Nov, measured 4 ms a tick when every account read it on every step."""
    pool, bs, c = _two_tier(tmp_path)
    calls = []
    monkeypatch.setattr(rules, "register_rules", lambda path=None: calls.append(1) or {})
    for i in range(50):
        assert c.step(bs["conductor"], bs, _ctx(T0 + i * 0.1)) is None
    assert calls == []
    o = _opt()
    paper.request_entry(bs["M"], _ctx(T0 + 10, [o]), o, "x")                 # a trigger: now the register is read
    assert c.step(bs["conductor"], bs, _ctx(T0 + 10, [o]))[0] == "owner" and len(calls) == 1


def test_the_same_pool_under_the_combined_leader_is_a_shadow_account(proposed_pool):
    names = list(config.VARIANTS)
    live = cond.Conductor("2026-11-17", names, log_dir="").members
    ts = cond.AdaptiveConductor("2026-11-17", names, "ts", "conductor_ts", log_dir="")
    assert [m["book"] for m in ts.members] == ["ts_c20_9y"] + [m["book"] for m in live[1:]] and live[0]["book"] == "st15_c20_9y"
    assert ts.members[0]["standing"] == "full" and cond.tier_of(ts.members[0]) == 1 and ts.members[0].get("rule") is None
    assert ts.admit(ts.members[0], {}, None, {}, {"now_s": T0}) is None and cond.offline_admit("ts")(T0, ts.members[0], {}, [], {}) is None
    assert config.VARIANTS["conductor_ts"]["shadow_policy"] == "ts" and "conductor_ts" in learning.SHADOW_ACCOUNTS


def test_a_live_guard_is_one_dated_row_in_the_pool_file(tmp_path):
    """A guard found by the evening search goes live as a row under "guards": one more rule for every member of a tier.
    The engine's account and the offline twin refuse the same trigger; the account as it traded until 16 Nov has none."""
    assert cond.active_guards(cond.load_pool(), "2026-11-17", "") == cond.active_guards(cond.load_pool(), "2026-11-17", "")
    reg = {"R-G": {"id": "R-G", "block_any": [[{"factor": "room_ext_x", "op": "<", "line": 0.5}]]}}
    pool, bs, c0 = _two_tier(tmp_path / "a")
    assert c0.guards == []
    pool["guards"] = [{"rule": "R-G", "tier": 1, "from": "2026-11-17"}]
    assert cond.active_guards(pool, "2026-11-16", "") == [] and cond.active_guards(pool, "2026-11-17", "") == [("R-G", 1)]
    assert cond.active_guards(pool, "2026-10-22", "2026-11-17") == [("R-G", 1)]              # an old tape, tomorrow's pool
    ended = {"guards": pool["guards"] + [{"rule": "R-G", "tier": 1, "from": "2026-11-20", "to": "2026-11-20"}]}
    assert cond.active_guards(ended, "2026-11-19", "") == [("R-G", 1)] and cond.active_guards(ended, "2026-11-21", "") == []
    assert cond.pool_problems(pool, variants={"M": {}, "F": {}}, reg=reg) == []
    assert any("guard 0" in x for x in cond.pool_problems(dict(pool, guards=[{"rule": "R-none", "from": "2026-11-17"}]), variants={"M": {}, "F": {}}, reg=reg))
    c = cond.Conductor(DAY, ["M", "F", "conductor"], pool=pool, log_dir=str(tmp_path / "a"))
    assert c.guards == [("R-G", 1)]
    near = {"delta": 0.55, "premium": 110.0, "dist_hi": 8.0, "dist_lo": 90.0}                  # no room to the day's high
    o = _opt()
    real = rules.register_rules
    rules.register_rules = lambda path=None: reg
    try:
        paper.request_entry(bs["M"], _ctx(T0, [o]), o, "x")
        bs["M"].ctl["pending_entry"]["weather_trig"] = near
        assert c.step(bs["conductor"], bs, _ctx(T0, [o])) is None and "owner" not in bs["conductor"].ctl
        bs["M"].ctl.pop("pending_entry")
        paper.request_entry(bs["F"], _ctx(T0 + 60, [o]), o, "x")             # the guard is for tier 1: the filler passes
        bs["F"].ctl["pending_entry"]["weather_trig"] = near
        assert c.step(bs["conductor"], bs, _ctx(T0 + 60, [o]))[0] == "owner"
    finally:
        rules.register_rules = real
    rows = [json.loads(x) for x in open(tmp_path / "a" / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert [x["why"][:16] for x in rows if x["event"] == "rule_block"] == ["R-G: veto 1 (roo"]
    tr = {"t_in": T0, "t_out": T0 + 60, "entry": 100.0, "exit": 90.0, "key": o["key"], "ret_pct": -10.0, "weather_trig": near}
    ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
    off = sim.simulate_day(DAY, {"M": {"trades": [tr]}}, ms, {"M": 0, "F": 1}, reg=reg, guards=cond.active_guards(pool, DAY, ""))
    assert off["n"] == 0 and off["counts"]["rule_block"] == 1
    assert sim.simulate_day(DAY, {"M": {"trades": [tr]}}, ms, {"M": 0, "F": 1}, reg=reg)["n"] == 1     # no guard: taken
    names = list(config.VARIANTS)
    assert cond.AdaptiveConductor("2026-12-01", names, "v1", "conductor_v1", log_dir="").guards == []


# ── 9. what the independent review of 16 Nov found (docs/65 section 11) ─────────
def test_the_main_family_gets_the_account_from_a_filler_that_has_not_filled_yet(tmp_path):
    """A filler fires and is promised the account; before its entry fills (or on the very step it fills) the main
    family fires. Nothing was bought, so nothing is sold: the filler's claim is dropped and the main family's trigger
    takes the account. Before the review that trigger was logged "pending" and lost for good."""
    put, call = _opt(25000, "PE", 100.0), _opt(25000, "CE", 150.0)
    for case, dt in (("still waiting", 0.5), ("on the fill step", 1.0)):
        pool, bs, c = _two_tier(tmp_path / case.replace(" ", "_"))
        paper.request_entry(bs["F"], _ctx(T0, [put]), put, "x")
        assert c.step(bs["conductor"], bs, _ctx(T0, [put]))[0] == "owner" and bs["conductor"].ctl["owner"]["book"] == "F"
        if dt >= 1.0:                                                        # the filler's entry fills on this step ...
            assert paper.try_fill_entry(bs["F"], _ctx(T0 + dt, [dict(put, age=0.2)]))[0]
        paper.request_entry(bs["M"], _ctx(T0 + dt, [put, call]), call, "x")  # ... and the main family fires on it
        r = c.step(bs["conductor"], bs, _ctx(T0 + dt, [put, call]))
        assert r[0] == "owner" and r[1]["book"] == "M" and bs["conductor"].ctl["owner"]["book"] == "M", case
        assert bs["conductor"].pos is None                                   # the filler's trade was never the account's
        if dt < 1.0:
            assert paper.try_fill_entry(bs["F"], _ctx(T0 + 1.0, [dict(put, age=0.2)]))[0]
            assert c.step(bs["conductor"], bs, _ctx(T0 + 1.0, [put, call])) is None      # still waiting for M's print
        assert paper.try_fill_entry(bs["M"], _ctx(T0 + dt + 1.0, [put, dict(call, age=0.2)]))[0]
        r = c.step(bs["conductor"], bs, _ctx(T0 + dt + 1.0, [put, call]))
        assert r[0] == "entry" and bs["conductor"].pos["src"] == "M" and bs["conductor"].pos["tier"] == 1, case
        ev = [json.loads(x) for x in open(tmp_path / case.replace(" ", "_") / f"conductor_{DAY}.jsonl", encoding="utf-8")]
        assert [x["event"] for x in ev if x["event"] != "flat"] == ["owner", "handover", "owner", "entry"], case
        assert [x for x in ev if x["event"] == "handover"][0]["to"] == "M"
        # the offline twin, from the two books' saved trades, reaches the same account: one trade, the main family's
        paper.close_trade(bs["F"], _ctx(T0 + 200, [dict(put, ltp=90.0)]), 90.0, "STOP", dict(put, ltp=90.0))
        paper.close_trade(bs["M"], _ctx(T0 + 600, [dict(call, ltp=165.0)]), 165.0, "TRAIL", dict(call, ltp=165.0))
        ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
        off = sim.simulate_day(DAY, {"M": {"trades": bs["M"].trades}, "F": {"trades": bs["F"].trades}}, ms, {"M": 0, "F": 1})
        assert [t["src"] for t in off["trades"]] == ["M"] and off["counts"]["handover"] == 1 and off["counts"]["takeover"] == 0, case
        assert off["capital_end"] == round(config.START_CAPITAL + off["trades"][0]["pnl_rs"], 2)


def test_a_take_over_never_asks_the_same_trigger_twice(tmp_path):
    """The main family's trigger is checked BEFORE the filler's trade is sold. A rule that reads the account's own day
    ("no entry after a loss today") says yes then, and would say no after the sale has booked the filler's loss. The
    account must not end up flat with the filler sold and nothing bought."""
    reg = {"R-D": {"id": "R-D", "block_any": [[{"factor": "acct_losses_today", "op": ">=", "line": 1}]]}}
    pool, bs, c = _two_tier(tmp_path, rule="R-D")
    put, call = _opt(25000, "PE", 100.0), _opt(25000, "CE", 150.0)
    real = rules.register_rules
    rules.register_rules = lambda path=None: reg
    try:
        _enter(c, bs, "F", T0, put)
        c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
        down = dict(put, ltp=94.0, bid=93.8, ask=94.2, age=0.3)              # the filler's put is under water
        paper.request_entry(bs["M"], _ctx(T0 + 300, [down, call]), call, "x")
        r = c.step(bs["conductor"], bs, _ctx(T0 + 300, [down, call]))
    finally:
        rules.register_rules = real
    assert r[0] == "exit" and r[1]["pnl_rs"] < 0 and bs["conductor"].ctl["owner"]["book"] == "M"
    ev = [json.loads(x)["event"] for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert "rule_block" not in ev and ev[-3:] == ["takeover", "exit", "owner"]
    # the twin checks it the same way: with the trades closed BEFORE the take-over
    paper.try_fill_entry(bs["M"], _ctx(T0 + 301, [down, dict(call, age=0.2)]))
    paper.close_trade(bs["F"], _ctx(T0 + 400, [dict(put, ltp=90.0)]), 90.0, "STOP", dict(put, ltp=90.0))
    paper.close_trade(bs["M"], _ctx(T0 + 900, [dict(call, ltp=165.0)]), 165.0, "TRAIL", dict(call, ltp=165.0))
    ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
    off = sim.simulate_day(DAY, {"M": {"trades": bs["M"].trades}, "F": {"trades": bs["F"].trades}}, ms, {"M": 0, "F": 1}, reg=reg,
                           price_at=lambda held, when: 93.8)
    assert [t["src"] for t in off["trades"]] == ["F", "M"] and off["counts"]["takeover"] == 1 and off["counts"]["rule_block"] == 0


def test_the_twin_does_not_take_over_while_the_fillers_own_exit_is_in_flight(tmp_path):
    key = "NIFTY|OPT|2026-11-24|25000|"
    f = {"t_in": T0 + 1, "trigger_t": T0, "t_out": T0 + 100, "entry": 100.0, "exit": 90.0, "key": key + "PE", "ret_pct": -10.0,
         "exit_fill_delay_s": 1.0, "weather_trig": {"delta": -0.55}}
    m = {"t_in": T0 + 100.5, "trigger_t": T0 + 99.5, "t_out": T0 + 700, "entry": 150.0, "exit": 165.0, "key": key + "CE", "ret_pct": 10.0,
         "weather_trig": {"delta": 0.55}}
    pool = {"entries": [{"book": "M", "rule": None, "standing": "full", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1},
                        {"book": "F", "rule": None, "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 2}]}
    ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
    px = lambda held, when: 95.0  # noqa: E731
    off = sim.simulate_day(DAY, {"M": {"trades": [m]}, "F": {"trades": [f]}}, ms, {"M": 0, "F": 1}, price_at=px)
    assert [t["src"] for t in off["trades"]] == ["F"] and off["counts"]["takeover"] == 0 and off["counts"]["occupied"] == 1
    early = dict(m, trigger_t=T0 + 50, t_in=T0 + 51)                         # before the exit was requested: taken over
    off = sim.simulate_day(DAY, {"M": {"trades": [early]}, "F": {"trades": [f]}}, ms, {"M": 0, "F": 1}, price_at=px)
    assert [t["src"] for t in off["trades"]] == ["F", "M"] and off["counts"]["takeover"] == 1 and off["trades"][0]["exit"] == 95.0


def test_older_shadow_accounts_keep_their_meaning_on_the_new_pool(proposed_pool):
    names = list(config.VARIANTS)
    live = [m["book"] for m in cond.Conductor("2026-11-18", names, log_dir="").members]
    for pol, extra in (("fade", ["fade20", "fade60", "orbfade"]), ("prexp", ["thr_sis", "thr_hw"]), ("xswitch", ["fade3x"])):
        a = cond.AdaptiveConductor("2026-11-18", names, pol, "conductor_x", log_dir="")
        assert [m["book"] for m in a.members] == live + extra, pol           # after the pool's own filler, in the list ...
        order = {n: i for i, n in enumerate(names)}
        assert sorted(a.members, key=lambda e: cond.priority_key(e, order)) == a.members   # ... and by the twin's sort
        for m in a.members[len(live):]:
            assert cond.tier_of(m) == 2 and not cond.may_take_over(m), (pol, m["book"])     # fillers: they never take over
            assert not cond.benched_member(m), (pol, m["book"])              # "the pool plus this book": no bench for them
    assert cond.benched_member({"tier": 2}) and not cond.benched_member({"tier": 1}) and not cond.benched_member({})
    f2 = cond.AdaptiveConductor("2026-11-18", names, "f2", "conductor_f2", log_dir="")
    assert cond.benched_member(f2.members[-1]) and cond.benched_member(f2.members[-2])   # the fillers behind a rule are benched
    assert cond.may_take_over({"tier": 1}) and cond.may_take_over({}) and not cond.may_take_over({"tier": 2})
    # "the rent-trail book first on a tie" is still a different account from the live one on the new pool
    rt = cond.AdaptiveConductor("2026-11-18", names, "rtfirst", "conductor_rt", log_dir="")
    assert [m["book"] for m in rt.members][0] == "c20_9t" and [m["book"] for m in rt.members] != live
    assert rt.members[0]["rule"] == "R-021" and rt.members[0]["standing"] == "full"     # its own pool rule stays on its row
    assert sorted(m["book"] for m in rt.members) == sorted(live)
    # the twin gives a same-tick tie to the member that comes first in the list, as the engine does
    t = lambda b: {"t_in": T0 + 1, "trigger_t": T0, "t_out": T0 + 60, "entry": 100.0, "exit": 110.0, "ret_pct": 10.0,  # noqa: E731
                   "key": "NIFTY|OPT|2026-11-24|25000|CE", "weather_trig": {"delta": 0.55, "expiry_day": False}, "book": b}
    books = {"c20_9t": {"trades": [t("c20_9t")]}, "st15_c20_9y": {"trades": [t("st15_c20_9y")]}}
    assert sim.simulate_day("2026-11-18", books, rt.members, order)["trades"][0]["src"] == "c20_9t"
    assert sim.simulate_day("2026-11-18", books, cond.Conductor("2026-11-18", names, log_dir="").members, order)["trades"][0]["src"] == "st15_c20_9y"


def test_a_step_writes_its_log_rows_in_one_append(tmp_path, monkeypatch):
    pool, bs, c = _two_tier(tmp_path)
    opens = []
    real_open = open

    def counting(path, mode="r", *a, **k):
        if str(path).endswith(f"conductor_{DAY}.jsonl") and "a" in mode:
            opens.append(1)
        return real_open(path, mode, *a, **k)
    monkeypatch.setattr("builtins.open", counting)
    o, p = _opt(25000, "CE"), _opt(25000, "PE")
    paper.request_entry(bs["F"], _ctx(T0, [o, p]), p, "x")                   # two books fire on one step: owner + lost_priority
    paper.request_entry(bs["M"], _ctx(T0, [o, p]), o, "x")
    assert c.step(bs["conductor"], bs, _ctx(T0, [o, p]))[0] == "owner"
    assert len(opens) == 1
    monkeypatch.undo()
    rows = [json.loads(x)["event"] for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert rows == ["lost_priority", "owner"]
    c._log(_ctx(T0 + 5), "flat", why="outside a step")                       # a row logged outside a step is written at once
    assert len(open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8").read().splitlines()) == 3


def test_a_broken_register_never_raises_into_the_step(tmp_path):
    p = tmp_path / "reg.json"
    p.write_text(json.dumps({"rules": [{"id": "R-X", "factor": "a", "op": ">=", "line": 1}]}), encoding="utf-8")
    try:
        assert set(rules.register_rules(str(p))) == {"R-X"} and rules._REG["error"] is None
        p.write_text('{"rules": [{"id": "R-X", "fact', encoding="utf-8")       # a half-saved edit during the session
        os.utime(p, (T0 + 5, T0 + 5))
        assert set(rules.register_rules(str(p))) == {"R-X"}                  # the last good copy stays in force
        assert "JSONDecodeError" in rules._REG["error"]
        p.write_text(json.dumps({"rules": [{"id": "R-Y", "factor": "a", "op": "<", "line": 1}]}), encoding="utf-8")
        os.utime(p, (T0 + 9, T0 + 9))
        assert set(rules.register_rules(str(p))) == {"R-Y"} and rules._REG["error"] is None
    finally:
        assert "R-021" in rules.register_rules() and rules.register_error() is None      # back on the shipped register


def test_the_start_up_check_names_a_row_that_would_stop_the_day_or_silence_a_tier():
    reg = {"R-P": {"id": "R-P", "name": "prose only"}, "R-C": {"id": "R-C", "allow_all": [{"factor": "a", "op": ">=", "line": 1}]}}
    row = {"book": "M", "rule": None, "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1}
    ok = lambda pool: cond.pool_problems(pool, variants={"M": {}}, reg=reg)  # noqa: E731
    assert ok({"entries": [row]}) == [] and ok({"entries": [dict(row, rule="R-C")]}) == []
    assert any("must be a number" in x for x in ok({"entries": [dict(row, ret_per_trade="5.0 %")]}))
    assert any("no check a machine can run" in x for x in ok({"entries": [dict(row, rule="R-P")]}))
    assert any("no check a machine can run" in x for x in ok({"entries": [row], "guards": [{"rule": "R-P", "tier": 1, "from": "2026-11-17"}]}))
    assert cond.priority_key(dict(row, ret_per_trade="5.0 %"), {"M": 0})[2] == 0.0       # a sort never stops the day's start
    assert rules.checkable(reg["R-C"]) and not rules.checkable(reg["R-P"]) and not rules.checkable({"id": "x", "allow_all": []})
    assert cond.pool_problems(cond.load_pool()) == []                        # the shipped pool, register and shadow rules


def test_the_account_leaves_a_fillers_trade_when_there_is_no_underlying_price(tmp_path):
    """engine_main._risk_step: no futures and no index price. A main-family book keeps its own stop and clock there; a
    filler is not stepped, so the account leaves its trade at the option's own quote."""
    put, call = _opt(25000, "PE", 100.0), _opt(25000, "CE", 150.0)
    pool, bs, c = _two_tier(tmp_path / "f")
    _enter(c, bs, "F", T0, put)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
    risk = lambda t, opts: dict(_ctx(t, opts), risk_only=True, blackout={"on": True}, fut=None, spot=None)  # noqa: E731
    stale = dict(put, ltp=97.0, bid=96.8, age=config.EXIT_QUOTE_STALE_S + 2.0)
    assert c.step(bs["conductor"], bs, risk(T0 + 60, [stale])) is None and bs["conductor"].pos is not None   # no fresh quote: wait
    r = c.step(bs["conductor"], bs, risk(T0 + 61, [dict(put, ltp=97.0, bid=96.8, age=0.4)]))
    assert r[0] == "exit" and r[1]["reason"].startswith("NO-UNDERLYING") and r[1]["exit"] == 96.8 and bs["conductor"].pos is None
    assert bs["F"].pos is not None                                           # the filler book keeps its own position
    pool, bs, c = _two_tier(tmp_path / "p")                                  # the filler's own exit was already in flight
    _enter(c, bs, "F", T0, put)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
    bs["conductor"].pos["pending"] = {"t": T0 + 59, "reason": "STOP"}        # copied from the filler by _follow
    r = c.step(bs["conductor"], bs, risk(T0 + 61, [dict(put, ltp=85.0, bid=84.8, age=0.4)]))
    assert r[0] == "exit" and r[1]["exit"] == 84.8 and "pending" not in r[1] and bs["conductor"].pos is None
    pool, bs, c = _two_tier(tmp_path / "m")                                  # a trade copied from a COUNCIL book is left to
    bs["M"].p = dict(bs["M"].p, council="c20_9y")                            # that book: it is stepped in this state and
    _enter(c, bs, "M", T0, call)                                             # keeps its own stop and clock
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [call]))
    assert c.step(bs["conductor"], bs, risk(T0 + 61, [dict(call, age=0.4)])) is None and bs["conductor"].pos["src"] == "M"
    pool, bs, c = _two_tier(tmp_path / "cf")                                 # the same for a filler that is a council book
    bs["F"].p = dict(bs["F"].p, council="orbfade")                           # (the shadow fillers' books are)
    _enter(c, bs, "F", T0, put)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
    assert c.step(bs["conductor"], bs, risk(T0 + 61, [dict(put, ltp=97.0, bid=96.8, age=0.4)])) is None
    assert bs["conductor"].pos["src"] == "F"
    pool, bs, c = _two_tier(tmp_path / "n")                                  # and outside that state nothing changes
    _enter(c, bs, "F", T0, put)
    c.step(bs["conductor"], bs, _ctx(T0 + 1, [put]))
    assert c.step(bs["conductor"], bs, _ctx(T0 + 61, [dict(put, age=0.4)])) is None and bs["conductor"].pos["src"] == "F"


def test_the_delta_line_at_its_edges(tmp_path):
    assert cond.delta_block({"delta": float("nan")}) is None                 # not a number: unknown, never refused
    assert cond.delta_block({"delta": 0.519}) == "account rule: |delta| 0.519 is under 0.52 (at or in the money only)"
    assert cond.delta_block({"delta": 0.52}) is None and cond.delta_block({"delta": -0.5199999999}) is None
    # no delta in the photograph: the engine reads the option's own delta from the live chain
    pool, bs, c = _two_tier(tmp_path)
    low = dict(_opt(25100, "CE"), delta=0.41)
    paper.request_entry(bs["M"], _ctx(T0, [low]), low, "x")
    bs["M"].ctl["pending_entry"]["weather_trig"] = None
    assert c.step(bs["conductor"], bs, _ctx(T0, [low])) is None and "owner" not in bs["conductor"].ctl
    rows = [json.loads(x) for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert [x["why"] for x in rows if x["event"] == "rule_block"] == ["account rule: |delta| 0.41 is under 0.52 (at or in the money only)"]


def test_the_evening_names_the_refusals_and_marks_a_back_filled_day(tmp_path, monkeypatch, proposed_pool):
    from apex.conductor import funnel
    rows = [{"t": T0, "event": "rule_block", "why": "lvl_trail_re: last 8 normal sessions, 9 trades, mean -1.0 %: BENCHED on normal days until its record recovers"},
            {"t": T0 + 1, "event": "rule_block", "why": "account rule: |delta| 0.46 is under 0.52 (at or in the money only)"},
            {"t": T0 + 2, "event": "rule_block", "why": "R-021: veto 1 (expiry_day = 1 >= 0.5)"},
            {"t": T0 + 3, "event": "owner", "book": "F"}, {"t": T0 + 3.5, "event": "handover", "book": "F", "to": "M"},
            {"t": T0 + 3.5, "event": "owner", "book": "M"}]
    with open(tmp_path / f"conductor_{DAY}.jsonl", "w", encoding="utf-8") as fh:
        fh.write("\n".join(json.dumps(r) for r in rows) + "\n")
    text = "\n".join(funnel.lines(DAY, "conductor", paper_dir=str(tmp_path)))
    assert "1 x the bench" in text and "1 x the delta line" in text and "1 x R-021" in text
    assert "| Filler entries dropped for the main family before they filled | 1 |" in text
    # a day that was not written on its own evening is still marked from its paper file when it is written later
    key = "NIFTY|OPT|2026-11-24|25000|CE"
    days = {"lvl_trail_re": {"2026-11-18": [{"key": key, "time_in": "10:01:00", "ret_pct": -5.0}],
                             "2026-11-19": [{"key": key, "time_in": "10:05:00", "ret_pct": 3.0}]}}
    pd = tmp_path / "paper"
    os.makedirs(pd)
    with open(pd / "2026-11-18.json", "w", encoding="utf-8") as fh:
        json.dump({"lvl_trail_re": {"trades": [{"key": key, "time_in": "10:01:00", "weather_trig": {"vwap_side_with": False}}]}}, fh)
    _b, out = learning.bench_record(days, path=str(tmp_path / "bench.json"), today="2026-11-19", paper_dir=str(pd))
    assert out["lvl_trail_re"] == [["2026-11-18", False, -5.0, 0], ["2026-11-19", False, 3.0, None]]
    # a missing bench record is said out loud at the day's start
    monkeypatch.setattr(cond, "BENCH_SEED", str(tmp_path / "nowhere.json"))
    c = cond.Conductor("2026-11-17", list(config.VARIANTS), log_dir="")
    assert any("BENCH RECORD MISSING OR UNREADABLE" in x for x in c.describe())


def test_the_other_leader_always_runs_beside_the_live_one():
    """docs/65 section 2c: the stall-exit leader against the plain exits. Whichever of st15_c20_9y and c20_9y leads the
    live pool, conductor_alt is the same pool under the other."""
    names = list(config.VARIANTS)
    live = cond.Conductor("2026-11-17", names, log_dir="").members
    alt = cond.AdaptiveConductor("2026-11-17", names, "alt", "conductor_alt", log_dir="")
    other = cond.ALT_LEADER[live[0]["book"]]
    assert [m["book"] for m in alt.members] == [other] + [m["book"] for m in live[1:]]
    assert alt.members[0]["standing"] == live[0]["standing"] and cond.tier_of(alt.members[0]) == 1
    assert config.VARIANTS["conductor_alt"]["shadow_policy"] == "alt" and "conductor_alt" in learning.SHADOW_ACCOUNTS
    order = {n: i for i, n in enumerate(names)}
    row = lambda b, st: {"book": b, "rule": None, "standing": st, "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1}  # noqa: E731
    # c20_9y leading with st15 nowhere: the stall book takes the leader's row
    ms = cond.shadow_members("alt", [row("c20_9y", "full"), row("c20_9t", "low")], order, "2026-11-18", "x")
    assert [m["book"] for m in ms] == ["st15_c20_9y", "c20_9t"]
    # a leader that is neither: nothing to exchange, the pool is returned as it is
    ms = cond.shadow_members("alt", [row("c20_9t", "full")], order, "2026-11-18", "x")
    assert [m["book"] for m in ms] == ["c20_9t"]
    # the replacement is never in two rows
    ms = cond.shadow_members("alt", [row("st15_c20_9y", "full"), row("c20_9y", "low")], order, "2026-11-18", "x")
    assert [m["book"] for m in ms] == ["c20_9y"]
    ts = cond.shadow_members("ts", [row("c20_9y", "full"), row("c20_9t", "low")], order, "2026-11-18", "x")
    assert [m["book"] for m in ts] == ["ts_c20_9y", "c20_9t"]                 # the combined leader replaces whoever leads


def test_the_forward_brake_counts_ten_sessions_against_the_old_pool(proposed_pool):
    mk = lambda r: [{"ret_pct": r, "key": "NIFTY|OPT|2026-11-24|25000|CE"}]  # noqa: E731
    days = {"conductor": {}, "conductor_v1": {}, "c20_9y": {}}
    assert "No session since 2026-11-17 yet" in "\n".join(learning.brake_lines(days))
    for i, d in enumerate(["2026-11-17", "2026-11-18", "2026-11-19"]):
        days["conductor"][d] = mk(5.0)
        days["conductor_v1"][d] = mk(2.0 if i else 9.0)
    text = "\n".join(learning.brake_lines(days))
    assert "After 3 of 10 sessions: live +15.0 %, old pool +13.0 %; the live account is better on 2 day(s) and worse on 1." in text
    assert "No verdict before the tenth session" in text
    for k in range(20, 27):                                                  # seven more sessions: the old pool wins each
        d = f"2026-11-{k}"
        days["conductor"][d] = mk(-1.0)
        days["conductor_v1"][d] = mk(3.0)
    text = "\n".join(learning.brake_lines(days))
    assert "After 10 of 10 sessions" in text and "The brake applies: the pool goes back to the old one" in text
    days["c20_9y"]["2026-11-27"] = mk(1.0)                                   # an eleventh session does not move the verdict
    assert "After 10 of 10 sessions" in "\n".join(learning.brake_lines(days))
    good = {"conductor": {f"2026-11-{k}": mk(4.0) for k in range(17, 27)}, "conductor_v1": {f"2026-11-{k}": mk(1.0) for k in range(17, 27)}}
    assert "The new pool stays" in "\n".join(learning.brake_lines(good))


def test_the_new_entry_styles_run_as_shadow_books_with_a_filler_account_each():
    """docs/65 section 3.3: entries the engine did not have, ported from the agents' research classes."""
    import importlib
    names = list(config.VARIANTS)
    for book, pol in (("sq_expand", "f7"), ("rev_fbreak", "f8")):
        v = config.VARIANTS[book]
        assert v.get("council") == book and v.get("twin") and book in learning.SHADOW_BOOKS
        mod = importlib.import_module(f"apex.engine.council.{book}")
        assert hasattr(mod, "Strategy") and callable(getattr(mod.Strategy, "on_second", None))
        acc = cond.AdaptiveConductor("2026-11-18", names, pol, "conductor_" + pol, log_dir="")
        assert acc.members[-1]["book"] == book and cond.tier_of(acc.members[-1]) == 2 and acc.members[-1]["rule"] is None
        assert f"conductor_{pol}" in learning.SHADOW_ACCOUNTS
    live = [m["book"] for m in cond.Conductor("2026-11-18", names, log_dir="").members]
    assert "sq_expand" not in live and "rev_fbreak" not in live              # shadows: not in the live pool


def test_the_evening_counts_a_take_over_whose_entry_never_opened(tmp_path):
    from apex.conductor import funnel
    rows = [{"t": T0, "event": "owner", "book": "F"}, {"t": T0 + 1, "event": "entry", "book": "F"},
            {"t": T0 + 300, "event": "takeover", "book": "F", "to": "M"}, {"t": T0 + 300, "event": "exit", "book": "F", "ret_pct": 2.0},
            {"t": T0 + 300, "event": "owner", "book": "M"},
            {"t": T0 + 304, "event": "release", "book": "M", "why": "entry lapsed: no print within 3 s"}]
    with open(tmp_path / f"conductor_{DAY}.jsonl", "w", encoding="utf-8") as fh:
        fh.write("\n".join(json.dumps(r) for r in rows) + "\n")
    text = "\n".join(funnel.lines(DAY, "conductor", paper_dir=str(tmp_path)))
    assert "| ... sold, and the main family's entry then did not open (account left flat) | 1 |" in text
    assert funnel.funnel(funnel.read_log(DAY, "conductor", str(tmp_path)), DAY)["takeover_unfilled"][0]["book"] == "M"


# ── 10. what the second review found in the fixes ───────────────────────────────
def test_a_rule_that_cannot_be_evaluated_refuses_its_member_and_never_stops_the_step(tmp_path):
    """A register rule compares a number; the photograph item is a word. Before: TypeError out of the step, and after a
    take-over's sale the account was left flat with no owner."""
    reg = {"R-W": {"id": "R-W", "allow_all": [{"factor": "regime", "op": ">=", "line": 1}]}}
    pool, bs, c = _two_tier(tmp_path, rule="R-W")
    o = _opt()
    real, real_check = rules.register_rules, rules.check_rule

    def broken(rid, w, ctx, pattern, reg=None):                              # whatever makes a rule's own code raise
        raise TypeError("'>=' not supported between instances of 'str' and 'float'")
    rules.register_rules = lambda path=None: reg
    rules.check_rule = broken
    try:
        paper.request_entry(bs["M"], _ctx(T0, [o]), o, "x")
        bs["M"].ctl["pending_entry"]["weather_trig"] = {"delta": 0.55, "regime": "TREND"}
        assert c.step(bs["conductor"], bs, _ctx(T0, [o])) is None and "owner" not in bs["conductor"].ctl
        bs["M"].ctl.pop("pending_entry")
        paper.request_entry(bs["F"], _ctx(T0 + 60, [o]), o, "x")             # the other member is untouched by it
        assert c.step(bs["conductor"], bs, _ctx(T0 + 60, [o]))[0] == "owner"
    finally:
        rules.register_rules, rules.check_rule = real, real_check
    rows = [json.loads(x) for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    why = [x["why"] for x in rows if x["event"] == "rule_block"]
    assert len(why) == 1 and why[0].startswith("R-W: the check could not be run (TypeError)")


def test_the_log_rows_wait_when_the_file_is_locked_and_a_junk_bid_is_not_a_sale_price(tmp_path, monkeypatch):
    pool, bs, c = _two_tier(tmp_path)
    real_open = open

    def locked(path, mode="r", *a, **k):
        if str(path).endswith(f"conductor_{DAY}.jsonl") and "a" in mode:
            raise PermissionError("locked")
        return real_open(path, mode, *a, **k)
    monkeypatch.setattr("builtins.open", locked)
    o = _opt()
    paper.request_entry(bs["M"], _ctx(T0, [o]), o, "x")
    assert c.step(bs["conductor"], bs, _ctx(T0, [o]))[0] == "owner" and len(c._rows) == 1     # kept, not lost
    monkeypatch.undo()
    c.step(bs["conductor"], bs, _ctx(T0 + 0.5, [o]))                         # the next step's append carries it
    assert [json.loads(x)["event"] for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")] == ["owner"]
    pos = {"key": o["key"]}
    px = lambda **q: c._sale_price(_ctx(T0, [dict(o, **q)]), pos)[0]         # noqa: E731
    assert px(ltp=100.0, bid=99.5, age=0.3) == 99.5                          # the bid: what an immediate sale gets
    assert px(ltp=100.0, bid=0.05, age=0.3) == 100.0                         # a resting junk bid is not a price
    assert px(ltp=100.0, bid=0.0, age=0.3) == 100.0 and px(ltp=100.0, bid=None, age=0.3) == 100.0
    assert px(ltp=100.0, bid=99.5, age=config.EXIT_QUOTE_STALE_S + 1) is None                 # no fresh quote: no sale


def test_the_register_is_tried_again_after_a_failed_read_and_survives_a_missing_file(tmp_path):
    p = tmp_path / "reg.json"
    good = json.dumps({"rules": [{"id": "R-X", "factor": "a", "op": ">=", "line": 1}]})
    p.write_text(good, encoding="utf-8")
    try:
        assert set(rules.register_rules(str(p))) == {"R-X"}
        mt = os.path.getmtime(p)
        p.write_text("{", encoding="utf-8")
        os.utime(p, (mt + 5, mt + 5))
        assert set(rules.register_rules(str(p))) == {"R-X"} and rules._REG["error"]
        p.write_text(good.replace("R-X", "R-Z"), encoding="utf-8")           # whole again, but with the SAME file time
        os.utime(p, (mt + 5, mt + 5))
        assert set(rules.register_rules(str(p))) == {"R-Z"} and rules._REG["error"] is None   # the failed read was not remembered
        os.remove(p)
        assert set(rules.register_rules(str(p))) == {"R-Z"} and "FileNotFoundError" in rules._REG["error"]
    finally:
        assert "R-021" in rules.register_rules() and rules.register_error() is None
    assert cond.in_scenario("R-NOWHERE", {"vwap_side_with": True}, {}) is None     # an unreadable register: cannot be told


def test_the_start_up_check_names_a_withdrawn_rule_and_the_evening_reads_no_file_for_an_empty_day(tmp_path, monkeypatch, proposed_pool):
    reg = {"R-OLD": {"id": "R-OLD", "allow_all": [{"factor": "a", "op": ">=", "line": 1}], "withdrawn": "2026-11-16: not the same live"}}
    row = {"book": "M", "rule": "R-OLD", "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1}
    assert any("was withdrawn" in x for x in cond.pool_problems({"entries": [row]}, variants={"M": {}}, reg=reg))
    assert cond.pool_problems({"entries": [dict(row, to="2026-11-10")]}, variants={"M": {}}, reg=reg) == []   # an ended row may name it
    assert any("was withdrawn" in x for x in cond.pool_problems({"entries": [], "guards": [{"rule": "R-OLD", "from": "2026-11-17"}]},
                                                                variants={"M": {}}, reg=reg))
    # the evening: a day on which the filler did not trade is an empty list in the register; no paper file is read for it
    read = []
    monkeypatch.setattr(learning, "_photos", lambda d, books, paper_dir=None: read.append(d) or {})
    days = {"lvl_trail_re": {"2026-11-17": [], "2026-11-18": [{"key": "NIFTY|OPT|2026-11-24|25000|CE", "time_in": "10:00:00", "ret_pct": 2.0}],
                             "2026-11-19": []}}
    _b, out = learning.bench_record(days, path=str(tmp_path / "bench.json"), today="2026-11-19")
    assert read == ["2026-11-18"] and out["lvl_trail_re"] == [["2026-11-18", False, 2.0, None]]
    # the brake's table shows the sessions its verdict counts
    mk = lambda r: [{"ret_pct": r, "key": "NIFTY|OPT|2026-11-24|25000|CE"}]  # noqa: E731
    d12 = [f"2026-11-{k}" for k in range(17, 29)]
    big = {"conductor": {d: mk(1.0) for d in d12}, "conductor_v1": {d: mk(0.5) for d in d12}}
    text = "\n".join(learning.brake_lines(big))
    assert "| 2026-11-17 |" in text and "| 2026-11-26 |" in text and "| 2026-11-27 |" not in text and "After 10 of 10 sessions" in text


# ── 11. what the randomized engine-against-twin comparison found (the twin only) ─
def test_the_twin_follows_the_engine_on_the_exit_request_step_and_on_a_re_fire(tmp_path):
    key = "NIFTY|OPT|2026-11-24|25000|"
    pool = {"entries": [{"book": "M", "rule": None, "standing": "full", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 1},
                        {"book": "F", "rule": None, "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01", "tier": 2}]}
    ms = sorted(cond.active_entries(pool, DAY, ""), key=lambda e: cond.priority_key(e, {"M": 0, "F": 1}))
    # 1. live time stamps: the filler's exit is requested at T0+100.004, fills at +101.238 (delay saved as 1.23); the
    #    main family fires on the request step. The engine does not take over there; nor does the twin.
    f = {"t_in": T0 + 1, "trigger_t": T0, "t_out": T0 + 101.238, "entry": 100.0, "exit": 95.0, "key": key + "PE", "ret_pct": -5.0,
         "exit_fill_delay_s": 1.23, "weather_trig": {"delta": -0.55}}
    m = {"t_in": T0 + 101.1, "trigger_t": T0 + 100.004, "t_out": T0 + 700, "entry": 150.0, "exit": 165.0, "key": key + "CE", "ret_pct": 10.0,
         "weather_trig": {"delta": 0.55}}
    off = sim.simulate_day(DAY, {"M": {"trades": [m]}, "F": {"trades": [f]}}, ms, {"M": 0, "F": 1}, price_at=lambda held, when: 96.0)
    assert [t["src"] for t in off["trades"]] == ["F"] and off["counts"]["takeover"] == 0
    # 2. pool [A behind a rule that refuses, B]: B's trade closes, B fires again on that second, and A fires there too.
    #    The engine drops B's re-fire on its own exit step; the twin took it when A's refused trigger came first.
    reg = {"R-N": {"id": "R-N", "allow_all": [{"factor": "never", "op": ">=", "line": 1}]}}
    pool2 = {"entries": [{"book": "A", "rule": "R-N", "standing": "low", "ret_per_trade": 2.0, "from": "2026-11-01"},
                         {"book": "B", "rule": None, "standing": "low", "ret_per_trade": 1.0, "from": "2026-11-01"}]}
    ms2 = sorted(cond.active_entries(pool2, DAY, ""), key=lambda e: cond.priority_key(e, {"A": 0, "B": 1}))
    tr = lambda trig, out, a, b: {"t_in": trig + 1, "trigger_t": trig, "t_out": out, "entry": a, "exit": b, "key": key + "CE",  # noqa: E731
                                  "ret_pct": 100.0 * (b / a - 1.0), "weather_trig": {"delta": 0.55}}
    books = {"A": {"trades": [tr(T0 + 600, T0 + 900, 100.0, 90.0)]},
             "B": {"trades": [tr(T0, T0 + 600, 100.0, 103.25), tr(T0 + 600, T0 + 900, 100.0, 90.0)]}}
    off = sim.simulate_day(DAY, books, ms2, {"A": 0, "B": 1}, reg=reg)
    assert [t["src"] for t in off["trades"]] == ["B"] and off["n"] == 1 and off["counts"]["rule_block"] == 1
    assert off["counts"]["occupied"] == 1                                    # the re-fire, as the engine counts it


def test_the_evening_counts_a_hand_over_whose_entry_never_opened(tmp_path):
    from apex.conductor import funnel
    rows = [{"t": T0, "event": "owner", "book": "F"}, {"t": T0 + 1, "event": "handover", "book": "F", "to": "M"},
            {"t": T0 + 1, "event": "owner", "book": "M"},
            {"t": T0 + 5, "event": "release", "book": "M", "why": "entry lapsed: no print within 3 s"}]
    with open(tmp_path / f"conductor_{DAY}.jsonl", "w", encoding="utf-8") as fh:
        fh.write("\n".join(json.dumps(r) for r in rows) + "\n")
    text = "\n".join(funnel.lines(DAY, "conductor", paper_dir=str(tmp_path)))
    assert "| ... dropped, and the main family's entry then did not open (account left flat) | 1 |" in text
    assert "| ... sold, and the main family's entry then did not open (account left flat) | 0 |" in text
