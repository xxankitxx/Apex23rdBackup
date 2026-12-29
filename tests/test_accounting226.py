"""Doc 225 close-only accounting tests. Read original completed records or small isolated fixtures."""
import ast
from collections import Counter
from datetime import datetime
import json
from pathlib import Path

import pytest

from apex.conductor import evolution_accounts as ea, evolution_shadow as shadow

ROOT = Path(__file__).resolve().parents[1]
PARTICIPANTS = ("conductor", "conductor_pp", "conductor_p4", "conductor_pl", "conductor_pf", "conductor_fd")


def test_reviewed_roster_still_matches_live_profile_declaration():
    # Keep the archive independent of the module that selects the change.
    path = ROOT / "research/audits/doc210/rules.py"
    declarations = [node.value.args[0] for node in ast.parse(path.read_bytes()).body
                    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "PROFILES"]
    assert len(declarations) == 1 and ast.literal_eval(declarations[0]) == shadow.PROFILES
    assert len(shadow.PROFILES) == 24


def test_short_blackout_lines_are_not_minutes_or_proof_of_a_long_outage(tmp_path):
    day = "2026-12-28"
    base = datetime.fromisoformat(day).replace(tzinfo=ea._IST).timestamp()
    events = []
    for minute in range(565, 941):
        events.append((minute*60, "flat: no eligible trigger"))
        if minute in (580, 610, 640, 660, 680):
            events.append((minute*60+55, "flat: data blackout"))
    journal = tmp_path/"account.jsonl"
    journal.write_text("".join(json.dumps(dict(
        t=base+t, event="flat", time=datetime.fromtimestamp(base+t,ea._IST).strftime("%H:%M:%S"), why=why
    ))+"\n" for t,why in events), encoding="utf8")
    row = ea._empty()
    _, reasons = ea._journal(journal, day, row)
    assert not reasons and row["blackout_rows"] == 5
    assert row["blackout_s"] == 25 and row["max_blackout_s"] == 5
    assert not row["coverage_issues"]


def test_unusable_bids_or_messages_cannot_mask_gaps_and_an_empty_pool_is_not_idle(tmp_path):
    day = "2026-12-28"
    base = datetime.fromisoformat(day).replace(tzinfo=ea._IST).timestamp()
    events = []
    for minute in range(565, 941):
        at = base + minute * 60
        row = dict(t=at, time=datetime.fromtimestamp(at,ea._IST).strftime("%H:%M:%S"),
                   event="flat", why="flat: no eligible trigger")
        if 600 <= minute < 605:
            row.update(event="path", age=7, bid=95)
        if 605 <= minute < 610:
            row.update(event="management")
        if minute == 675:
            row.update(why="pool empty")
        events.append(row)
    journal = tmp_path/"account.jsonl"
    journal.write_text("".join(json.dumps(e)+"\n" for e in events), encoding="utf8")
    row = ea._empty()
    _, reasons = ea._journal(journal, day, row)
    assert "No active source books" in reasons
    assert row["max_gap_s"] == 660 and row["stale_path_rows"] == 5 and row["coverage_issues"]


def test_buy_fee_must_fit_and_unreported_charge_does_not_invent_a_fee():
    trade = dict(qty=100,fill_entry=10,fill_exit=12,fees_rs=5,net_rs=195,
                 t_in=1,t_out=2,capital_after=1195)
    assert ea._priced(trade, 1000)
    assert not ea._priced(dict(trade, buy_fee=2), 1000)
    assert not ea._priced(dict(trade, buy_fee=-1), 1000)
    assert ea._priced(dict(trade, buy_fee=1, capital_after=1196), 1001)


def test_runner_crossing_cost_is_only_matched_difference():
    trade = dict(src="a", key="k", t_in=1, qty=100, fill_entry=100, net_rs=2000)
    result = {}
    ea._compare([trade], [dict(trade, net_rs=1999.99)], result)
    assert result["lost_runners"] == 1 and result["lost_runner_net_rs"] == .01


def test_ask_requires_matching_observation_and_does_not_infer_top_qty_from_stale_depth():
    t = dict(time_in="10:30:00", key="k", src="s", entry=100, fill_in="touch", t_in=1.5,
             fill_entry=103, qty=650, live_buy=dict(kind="buy", book="a", key="k", tin=1.5, t=1.5,
             age=0.1, ask=103, top_qty=130, depth_age=5, levels=[[103, 2000]]))
    row = ea._entry_quote(t, "a")
    assert row["gap_pct"] == 3 and row["gap_rs"] == 1950 and row["far"]
    assert row["top_qty"] == 130 and row["short"] and row["quote_age_s"] == 0.1
    for bad in (dict(t=1.6),dict(key="x"),dict(ask=102),dict(book="b"),dict(error="missing")):
        row = ea._entry_quote(dict(t, live_buy=dict(t["live_buy"], **bad)), "a")
        assert row["top_qty"] is None and row["short"] is None and row["far"] is None


def test_idle_must_fit_between_positions_and_use_actual_starting_cash():
    accounts = {n:dict(valid=True,coverage_issues=[]) for n in PARTICIPANTS}
    paths = {n:[] for n in PARTICIPANTS}
    assert ea._idle_measure(paths,accounts,PARTICIPANTS)[0] is None
    paths["conductor"] = [dict(t_in=50,t_out=60)]
    for name in PARTICIPANTS[1:4]:
        paths[name] = [
            dict(t_in=10,t_out=20,net_rs=10000,capital_after=110000),
            dict(t_in=30,t_out=50,net_rs=-10000,capital_after=100000),  # shared edge
            dict(t_in=50,t_out=70,net_rs=-20000,capital_after=80000),  # overlaps
            dict(t_in=80,t_out=90,net_rs=8000,capital_after=88000)]
        for t in paths[name]:
            t.update(src="test",key="k",journal_trigger=t["t_in"]-1)
    result, details = ea._idle_measure(paths,accounts,PARTICIPANTS)
    assert result == 10 and details["conductor_pp"] == dict(included=2, pct=20)
    accounts["conductor_pl"]["coverage_issues"] = ["gap"]
    assert ea._idle_measure(paths,accounts,PARTICIPANTS) == (None,{})
    assert ea._idle_measure(paths,accounts,PARTICIPANTS[:-1]) == (None,{})


def test_source_copies_cannot_flip_opportunity_sign():
    trade = dict(journal_trigger=600, key="key|CE", qty=100, fill_entry=10, fill_exit=12,
                 src="a", net_rs=200, t_in=601, t_out=700, time_in="10:00:01", fill_in="touch", fill_out="sweep")
    paths = {str(i):[trade] for i in range(33)}
    paths["b"] = [dict(trade, src="b",net_rs=-100)]
    paths["c"] = [dict(trade, src="c",net_rs=-300)]
    cases = []
    result = ea._opportunities(paths, [], cases)
    assert result["rows"] == 35 and result["distinct"] == 3
    assert result["negative"] == 2 and result["median_pct"] == -10
    assert sorted(c["impact_rs"] for c in cases) == [-300, -100, 200]
    assert all(c["peer_sensitive"] for c in cases)


def test_refused_source_is_gross_and_distinct_from_peer_net():
    trades = [dict(trigger_t=1, key="k", t_in=2, t_out=3, entry=100, exit=101)]
    records = {"s": dict(day="d",trades=trades)}
    def checks():
        accounts = {k:dict(valid=True,coverage_issues=[]) for k in ("a","b")}
        accounts["a"]["_blocks"] = [("s","k",1,"Holding x","occupied")]
        paths = {"a":[], "b":[dict(src="s", key="k",journal_trigger=1,t_in=2,net_rs=-1)]}
        return ea._refusal_evidence(accounts, paths, list(accounts), ea._source_returns(records,"d"))[0]
    assert checks()["kind"] == "occupied" and checks()["source_gross"]["won"] == checks()["lost"] == 1
    trades.append(dict(trades[0]))
    assert checks()["source_gross"]["unknown"] == 1


def test_same_net_different_exit_does_not_mean_same_ledger():
    original = {1:dict(t_out=3,qty=100,fill_entry=10,fill_exit=12,fees_rs=10,net_rs=190)}
    later = {1:dict(original[1],t_out=4)}
    assert shadow.ledger(original) != shadow.ledger(later)
    changed = {1:dict(original[1],qty=200,fill_exit=11,fees_rs=15,net_rs=185)}
    result = shadow.attribution(original,changed,-5)
    assert result["sizing_rs"] == 200 and result["shared_fees_rs"] == -5
    assert result["execution_timing_rs"] == -200


def test_trigger_must_match_decision_exactly_and_not_double_count():
    name = "conductor_fd"
    action = dict(book=name, source="s", key="k", trigger=1, rule=shadow.PROFILES[name],
                  decision="veto", regime="RANGE")
    books = {k:dict(veto=int(k==name),unknown=0) for k in shadow.PROFILES}
    result = shadow.decisions([action], books, 0)
    original = [dict(src="s",key="k",trigger_t=1.001,t_in=2)]
    state = shadow.states(name,result[name],original,{("s","k",2):dict(net_rs=1)})["RANGE"]
    assert state["veto"] == 1 and state["blocked_won"] == 0
    with pytest.raises(ValueError):
        shadow.decisions([action,action],books,0)
    with pytest.raises(ValueError):
        shadow.decisions([dict(action,rule="bad")],books,0)


def _archive(day):
    folder = ROOT/"data"
    if not (folder/"paper"/f"{day}.json").exists():
        pytest.skip("Closed paper snapshot absent from this installation")
    result = ea.analyze(folder, day, PARTICIPANTS)
    json.dumps(result, allow_nan=False)
    return result


def test_saved_24_december_accounts_only():
    result = _archive("2026-12-24")
    account = result["accounts"]["conductor"]
    assert account["net_rs"] == 18631.08 and account["max_drawdown_rs"] == 15517.66
    assert account["max_gap_s"] > 1052 and account["coverage_issues"]
    assert result["details"]["idle_pct"] is None
    assert result["details"]["price_bridge"]["entry_rs"] == -1199.25
    assert result["details"]["price_bridge"]["exit_rs"] == -123.50
    assert result["details"]["leaks"]["entry_rs"] == 9.75
    assert result["details"]["leaks"]["exit_rs"] == 286
    outside = result["details"]["outside_holds"]
    assert (outside["rows"], outside["distinct"], outside["median_pct"]) == (104,25,-1.46)


def test_saved_28_december_accounts_only():
    result = _archive("2026-12-28")
    d, accounts = result["details"], result["accounts"]
    assert accounts["conductor"]["net_rs"] == 13870.18 and accounts["conductor"]["max_drawdown_rs"] == 25160.99
    assert accounts["conductor_pp"]["lost_runner_net_rs"] == 5164.07
    assert accounts["conductor"]["max_blackout_s"] == 34.958 and not accounts["conductor"]["coverage_issues"]
    assert d["idle_pct"] == .22198 and d["idle_accounts"]["conductor_p4"]["pct"] == .22198
    assert d["idle_all_accounts_median_pct"] == 0
    assert d["price_bridge"]["entry_rs"] == 5772 and d["leaks"]["entry_rs"] is None
    assert d["quote_coverage"]["buy"]["below_bid"] == 148 and d["quote_coverage"]["buy"]["legs"] == 216
    assert d["sale_quotes"][-1]["top_qty"] == 130 and d["sale_quotes"][-1]["qty"] == 650
    assert accounts["conductor_fd"]["quote_coverage"]["buy"]["sizes"] == 0
    assert d["range_gate"]["time"] == "12:25:00" and d["range_gate"]["prior_matches"] == 2
    assert d["range_gate"]["hold_gap"]
    assert any("Adds fades has size for 0/5 buys" in m["note"] for m in result["metrics"])
    assert len(d["idle_signals"]) == 1 and d["idle_signals"][0]["outcomes"] == 1
    assert [(q["top_qty"],q["qty"]) for q in d["entry_quotes"]] == [(260,780),(585,780),(780,910),(130,650)]
    assert sum(q["gap_rs"] for q in d["entry_quotes"] if q["far"]) == 5356
    assert any(g["account"]=="conductor_p4" and g["kind"]=="occupied" and g["source_gross"]["lost"]==2
               for g in d["refusals"])
    assert d["outside_holds"]["rows"] == 134 and d["outside_holds"]["distinct"] == 65
    assert (d["outside_holds"]["positive"], d["outside_holds"]["negative"]) == (36,29)


def test_saved_28_december_shadow_ledger_and_decisions_only():
    if not (ROOT/"data/shadow24/2026-12-28").is_dir():
        pytest.skip("Closed comparison archive absent from this installation")
    result = _archive("2026-12-28")
    rows = result["shadow"]
    assert Counter(s["status"] for s in rows) == {"No effect":17,"Better":1,"Worse":5,"Excluded":1}
    assert sum(s["status"]!="Excluded" and "same_as" not in s for s in rows) == 11
    for s in rows:
        if s["status"]!="Excluded":
            assert round(sum(s[k] for k in ("omitted_rs","added_rs","sizing_rs","shared_fees_rs",
                                            "execution_timing_rs","rounding_rs")), 2) == s["delta_rs"]
            assert round(s["revised_rs"] - s["original_rs"], 2) == s["delta_rs"]
    groups = result["details"]["shadow_regimes"]
    assert sum(v["unknown"] for g in groups.values() for v in g.values()) == 27
    assert sum(v["blocked_lost"] for v in groups["n06_ctl_breadth"].values()) == 0
    assert sum(v["delayed"] for v in groups["n06_ctl_breadth"].values()) == 2
    assert [v["delay_s"] for v in result["details"]["shadow_links"]["n06_ctl_breadth"]] == [11.437,19.952]
    assert result["details"]["shadow_checks"] == dict(rows=420, distinct=340, triggers=332, mixed=0)
    assert sum(v["blocked_won"] for v in groups["n06_ctl_breadth"].values()) == 0
    assert result["details"]["guard_interruptions"] == 12
