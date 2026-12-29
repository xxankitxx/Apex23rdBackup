"""Close-only accounting checks. No market, engine or recorded tape access."""
from datetime import datetime

import pytest

from apex.conductor import evolution_accounts as ea, evolution_shadow as shadow


def _trade():
    return dict(key="k", src="pool", t_in=100., t_out=122., time_in="10:00:00", time_out="10:00:22",
                fill_in="touch", fill_out="touch", fill_entry=103., fill_exit=120., qty=650,
                entry=100., entry_bid=102., entry_ask=103., exit=120.5, exit_bid=120., exit_ask=121.,
                fees_rs=50., net_rs=11000., trade_age_in=.875, trade_age_out=.125,
                live_sell=dict(kind="sell", book="lead", key="k", tin=100., t=122., age=.04,
                               depth_age=1.67, ask=121., bid=120., top_qty=130, levels=[[120, 2000]]))


def test_no_buy_size_guess_and_sale_size_at_its_own_time():
    t = _trade()
    buy, sale = ea._entry_quote(t, "lead"), ea._sale_quote(t, "lead")
    assert buy["bid"] == 102 and buy["print_location"] == "below_bid"
    assert buy["short"] is buy["top_qty"] is None and buy["print_at"] == 99.125
    assert sale["short"] and sale["top_qty"] == 130 and sale["gap_rs"] == 325
    assert sale["print_at"] == 121.875 and sale["depth_age_s"] == 1.67 and sale["quote_age_s"] == .04
    assert ea._sale_quote(dict(t, late_source_exit=True), "lead")["print_at"] is None
    for change in (dict(t=121), dict(tin=101), dict(book="other"), dict(ask=122), dict(bid=119)):
        bad = ea._sale_quote(dict(t, live_sell=dict(t["live_sell"], **change)), "lead")
        assert bad["short"] is None and bad["print_location"] == "unknown"


def test_print_outside_either_side_does_not_become_avoidable_cost():
    t = _trade()
    bridge = ea._price_bridge([t])
    assert bridge["rule_gross_rs"] - bridge["entry_rs"] - bridge["exit_rs"] - bridge["charges_rs"] == 11000
    assert bridge["net_rs"] == 11000 and bridge["rounding_rs"] == 0
    for change, where in (({}, "below_bid"), (dict(entry=104), "above_ask"),
                          (dict(entry_bid=104), "unknown"), (dict(entry_bid=None), "unknown")):
        item = dict(t, **change)
        buy = ea._entry_quote(item, "lead")
        assert buy["print_location"] == where
        result = ea._leaks([item], [buy], [ea._sale_quote(item, "lead")])
        assert result == dict(entry_rs=None, exit_rs=325, charges_rs=50, far_buys=0)
    inside = dict(t, entry_bid=99)
    assert ea._leaks([inside], [ea._entry_quote(inside, "lead")], [])["entry_rs"] == 1950


def test_coverage_keeps_missing_sides_in_denominator():
    complete = dict(_trade(), true_fill=True)
    partial = dict(complete)
    partial.pop("t_out")
    c = ea._coverage({"lead": dict(day="d", trades=[complete, partial, dict(_trade())])}, "d")
    assert c["buy"]["below_bid"] == 2
    assert c["sale"]["legs"] == 2 and c["sale"]["short"] == c["sale"]["unknown"] == 1


def test_idle_signal_ignores_repeated_copies_and_requires_disjoint_trigger_to_sale():
    names = list("abcdef")
    accounts = {n: dict(valid=True, coverage_issues=[]) for n in names}
    t = dict(src="s", key="k", journal_trigger=99, t_in=100, t_out=122, net_rs=1000, capital_after=101000)
    paths = {n: [t] for n in names}
    paths["a"] = [dict(t_in=60, t_out=90)]
    paths["d"] = [dict(t, journal_trigger=90)]  # simultaneous with lead sale
    paths["e"] = [dict(t, journal_trigger=None)]
    paths["f"] = [dict(t, net_rs=-3000, capital_after=97000)]
    evidence = []
    score, by_account = ea._idle_measure(paths, accounts, names, evidence)
    assert score == -1  # distinct outcomes of this one signal are +1% and -3%
    assert evidence == [dict(source="s", contract="k", trigger=99, median_pct=-1, outcomes=2)]
    assert by_account["d"]["included"] == by_account["e"]["included"] == 0


def test_veto_links_only_to_exact_original_then_same_source_inside_hold():
    action = {("s", "k", 10): ("RANGE", "veto")}
    original = [dict(src="s", key="k", trigger_t=10, t_in=11)]
    native = {("s", "k", 11): dict(t_out=30, net_rs=-100)}
    links = []
    trial = {("other", "k", 15): dict(net_rs=4), ("s", "k", 31): dict(net_rs=-6)}
    state = shadow.states("book", action, original, native, trial, links)["RANGE"]
    assert state["blocked_lost"] == 1 and state["delayed"] == 0
    assert links[0]["outcome"] == "no re-entry during hold"
    trial[("s", "k", 21)] = dict(net_rs=-50)
    links = []
    state = shadow.states("book", action, original, native, trial, links)["RANGE"]
    assert state["blocked_lost"] == 0 and state["delayed"] == 1
    assert (links[0]["delay_s"], links[0]["fill_shift_s"], links[0]["revised_rs"]) == (11,10,-50)


def test_conflicting_check_is_one_check_and_execution_is_not_a_plug():
    checks = {n: {("s", "k", 10): ("RANGE", outcome)}
              for n, outcome in [("conductor_f2", "allow"), ("conductor_f6", "veto"), ("fade60", "allow")]}
    assert shadow.distinct_checks(checks) == dict(rows=3, triggers=1, distinct=2, mixed=1)
    with pytest.raises(ValueError, match="Unexplained"):
        shadow.attribution({1: _trade()}, {1: _trade()}, 40)


def test_gate_requires_one_setting_difference_and_same_history():
    day = "2026-12-28"
    ts = datetime.fromisoformat(day+"T12:25:00").replace(tzinfo=ea._IST).timestamp()
    trade = dict(key="k", trigger_t=ts-1, t_in=ts, t_out=ts+60, entry=103, exit=119, gap=True,
                 pb=dict(d=-1), signal_trig=dict(regime="RANGE"))
    saved = dict(spot_dual=dict(day=day, p=dict(x=1), pos=None, trades=[trade]),
                 spot_dual_rg=dict(day=day, p=dict(x=1, range_gate=True), pos=None, trades=[]))
    gate = ea._range_gate_evidence(saved, day)
    assert gate["time"] == "12:25:00" and gate["hold_gap"]
    saved["spot_dual_rg"]["p"]["x"] = 2
    assert ea._range_gate_evidence(saved, day) is None
    saved["spot_dual_rg"]["p"]["x"] = 1
    saved["spot_dual_rg"]["trades"] = [trade]
    assert ea._range_gate_evidence(saved, day) is None


def test_missing_journal_never_reads_as_zero_seconds_of_blackout(tmp_path):
    day = "2026-12-28"
    for missing in (True, False):
        if not missing:
            (tmp_path/f"lead_{day}.jsonl").write_bytes(b"broken\n")
        row, _ = ea._account(tmp_path, day, "lead", {})
        assert row["blackout_s"] is row["max_blackout_s"] is None
        assert not row["valid"]
