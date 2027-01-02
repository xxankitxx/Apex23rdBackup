"""Generated observer events only. No historical market data or engine calls."""
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from apex import config
from apex.conductor import challenge254 as audit


@pytest.fixture(scope="module")
def fixture():
    if not shutil.which("node"):
        pytest.skip("Generated observer fixture requires Node")
    body = subprocess.check_output(["node", "accounts254.cjs", "--json"],
                                   cwd=Path(__file__).parent, timeout=10)
    return json.loads(body)


def dates(n):
    current, out = date.fromisoformat(audit.FIRST), []
    while len(out) < n:
        if config.is_trading_day(current):
            out.append(current.isoformat())
        current += timedelta(days=1)
    return out


def sample(fixture, day=audit.FIRST):
    # Date-shift a generated case, including every source and quote clock.
    offset = audit._time(day, "09:15") - audit._time(fixture["day"], "09:15")

    def shift(v):
        if type(v) is dict:
            return {k: shift(val) for k, val in v.items()}
        if type(v) is list:
            return [shift(val) for val in v]
        if type(v) is str:
            return v.replace(fixture["day"], day).replace(str(fixture["lead"][0]["t_in"]),
                                                         str(int(fixture["lead"][0]["t_in"]+offset)))
        if type(v) in (int, float) and v > 1e9:
            return v + offset
        return v

    data = shift(fixture)
    lead = data["lead"][0]
    return dict(day=day, rows=data["rows"], x=data["x"], lead=data["lead"], settings=data["settings"],
                prior=[], version="a"*64, decisions=data["ideas"],
                pairDecisions=[dict(sourceAt=lead["t_in"], key=lead["key"], allow=True)])


def empty(fixture, day=audit.FIRST):
    v = sample(fixture, day)
    v.update(rows=[], lead=[], decisions=[], pairDecisions=[])
    for k, s in v["x"]["books"].items():
        for field in ("net", "trades", "won", "lost", "runners", "fees", "drawdown"):
            s[field] = 0
        s["cash"] = s["start"]
    return v


def test_actual_observer_balances_and_sealing(fixture):
    s = sample(fixture)
    x = audit.evaluate(**s)
    assert x["comparable"] and x["clean"] == x["days"] == 1
    detail = x["today"]["values"]
    assert detail["A"]["net"] == s["lead"][0]["net_rs"]
    for k, book in s["x"]["books"].items():
        for field in ("net", "fees", "trades", "won", "lost", "drawdown"):
            assert detail[k][field] == book[field]
        assert detail[k]["peakRunners"] == book["runners"]
    assert detail["A0"]["drift"] < 0 and detail["B"]["runners"] == 0
    assert detail["B"]["peakRunners"] == 1
    assert detail["D"]["net"] > detail["C"]["net"]
    for name in ("B","C","D"):
        for ref, parts in detail[name]["changes"].items():
            assert sum(parts[k] for k in ("protected","extra","other","omitted")) == pytest.approx(
                detail[name]["net"]-detail[ref]["net"])
    assert detail["B"]["changes"]["A0"]["protectedSales"] == 1
    assert detail["B"]["changes"]["A0"]["protected"] > 0
    assert detail["C"]["changes"]["A0"]["extra"] != 0
    x["books"]["C"]["totals"] = {"net": 987654.32}  # never leak even on accidental additions
    public = audit.public(x)
    assert set(public["books"]) == {"A", "A0", "B", "C", "D"}
    assert not public["released"] and not public["recommendation"]
    assert all(k not in json.dumps(public) for k in ('"totals"', '"mirror"', '"today"', '"net"', '"delta"'))


@pytest.mark.parametrize("kind,field,bad", [
    ("signal", "sourceAt", 0), ("signal", "strike", 20000), ("signal", "instrument", -1),
    ("signal", "day", "1999-01-01"), ("buy", "fee", .01), ("buy", "cash", 99999),
    ("buy", "qty", 910), ("buy", "quoteAt", 1), ("buy", "depthAt", 1),
    ("buy", "price", 99), ("buy", "levels", [[100.25, 500], [100.50, 474]]),
    ("buy", "debit", 100), ("buy", "friction", 12),
    ("trigger", "trigger", 0), ("trigger", "reason", "Target"),
    ("sell", "runner", False), ("sell", "peakNet", 1e5), ("sell", "entryFee", 0),
    ("sell", "peakMark", {}), ("sell", "cashAfter", 100000), ("sell", "net", 1235),
    ("sell", "qty", 650), ("sell", "depthAt", 0), ("sell", "quoteAt", 0),
])
def test_corrupt_fill_is_never_counted(fixture, kind, field, bad):
    s = sample(fixture)
    row = next(r for r in s["rows"] if r["kind"] == "account_"+kind and r["book"] == "B")
    row[field] = bad
    result = audit.evaluate(**s)
    assert not result["comparable"] and result["today"]["faults"].keys() == {"B"}
    assert result["books"]["B"]["days"] == 0 and result["books"]["D"]["days"] == 1
    assert result["recommendation"] is None


@pytest.mark.parametrize("field", ["pressure", "retrace", "floor", "peak", "net", "retain"])
def test_adaptive_threshold_is_reconstructed(fixture, field):
    s = sample(fixture)
    trigger = next(r for r in s["rows"] if r["kind"] == "account_trigger" and r["book"] == "D")
    trigger["evidence"][field] += 1
    assert audit.evaluate(**s)["today"]["faults"].keys() == {"D"}


def test_late_mark_is_valid_but_a_late_fill_is_not(fixture):
    s = sample(fixture)
    buy = next(r for r in s["rows"] if r["kind"] == "account_buy")
    sell = next(r for r in s["rows"] if r["kind"] == "account_sell")
    t = buy["at"] + 300
    mark = dict(sell["peakMark"], quoteAt=t-.5, depthAt=t-.5)
    assert audit._marked(buy, mark, t) == audit._paise(sell["peakNet"])
    with pytest.raises(ValueError, match="Expired decision"):
        audit._fill(dict(sell, **mark, at=t), buy["at"], False, 0)


def test_all_in_rejects_even_an_internally_consistent_smaller_buy(fixture):
    b = next(r for r in sample(fixture)["rows"] if r["kind"] == "account_buy")
    b["qty"] -= b["lot"]
    b["price"] = audit._sweep(b["levels"], b["qty"], True)
    b["fee"] = audit._booked(audit._fees(b["qty"], b["price"], True, b["slice"]))/100
    with pytest.raises(ValueError, match="not all-in"):
        audit._fill(b, b["signal"], True, 10000000)
    b["levels"][1][1] = b["qty"] - b["levels"][0][1]
    with pytest.raises(ValueError, match="Insufficient visible depth"):
        audit._fill(b, b["signal"], True, 10000000)


def test_pair_signal_must_match_account_and_conditional_decline(fixture):
    s = sample(fixture)
    s["pairDecisions"][0]["allow"] = False
    assert audit.evaluate(**s)["today"]["faults"].keys() == {"C", "D"}
    s["pairDecisions"].clear()
    assert audit.evaluate(**s)["clean"] == 0
    s = sample(fixture)
    s["decisions"].clear()
    assert audit.evaluate(**s)["today"]["faults"].keys() == {"C", "D"}
    s = sample(fixture)
    s["lead"][0]["net_rs"] -= 1
    assert audit.evaluate(**s)["clean"] == 0


@pytest.mark.parametrize("field,bad", [
    ("partial", True), ("missingSource", 1), ("ended", False), ("gaps", 1),
    ("day", "1999-12-31"), ("version", True), ("books", {}),
])
def test_unsafe_session_is_descriptive_only(fixture, field, bad):
    s = sample(fixture)
    s["x"][field] = bad
    result = audit.evaluate(**s)
    assert not result["comparable"] and not result["clean"] and result["issues"]


def test_idle_pair_and_standalone_branch(fixture):
    s = empty(fixture)
    assert audit.evaluate(**s)["comparable"]
    # One observer-generated extra signal while the pair is idle.
    source = sample(fixture)
    s["decisions"] = source["decisions"]
    signal = next(r for r in source["rows"] if r["kind"] == "account_signal" and r["origin"] == "extra")
    s["x"]["at"] = signal["at"]+6
    for k in ("C", "D"):
        row = dict(signal, book=k, cash=100000)
        s["rows"].extend([row, dict(row, kind="account_miss", reason="No full ask", at=row["at"]+5)])
        s["x"]["books"][k]["missed"] = 1
    out = audit.evaluate(**s)
    assert out["comparable"] and out["today"]["values"]["C"]["missed"] == 1
    x = dict(s["x"], books={"one_test":s["x"]["books"]["D"]})
    rows = [dict(row, book="one_test") for row in s["rows"] if row["book"] == "D"]
    assert audit.validate_branch(rows, x, s["settings"], s["decisions"])["valid"]
    assert not audit.validate_branch(rows, x, s["settings"], [])["valid"]


def test_custom_protection_is_explicit_and_open_positions_never_settle(fixture):
    s = sample(fixture)
    name = "expansion_test"
    rows = [dict(r, book=name, origin="extra", family="expansion", id="extra:trial")
            for r in s["rows"] if r["book"] == "B"]
    decision = dict(s["decisions"][0], signal=rows[0]["signal"], id="trial")
    x = dict(s["x"], books={name:s["x"]["books"]["B"]})
    settings = dict(s["settings"], target=40)
    def validate(batch, protected):
        return audit.validate_branch(batch, x, settings, [decision], protected=protected)["valid"]
    assert validate(rows, True) and not validate(rows, False)
    assert not validate(rows[:-1], True)
    assert not validate(rows[:1], True)
    x["books"][name]["holding"] = True
    assert not validate(rows, True)
    x["books"][name].update(holding=False, pending=True)
    assert not validate(rows, True)
    x["books"][name].update(pending=False, invalid=True)
    assert not validate(rows, True)


def test_real_idle_entry_can_add_a_trade_to_an_empty_official_day(fixture):
    source, s = sample(fixture), empty(fixture)
    # A previous generated buy swept at 100.37179. The generated next bid
    # rose to 131 at the peak. An independent sale at 131 a second later
    # tests an idle trade with a real two-leg sweep and no official position.
    base = [r for r in source["rows"] if r["book"] == "A0"]
    t = base[0]["at"]
    d = dict(source["decisions"][0], signal=t)
    s["decisions"] = [d]
    mark = base[-1]["peakMark"]
    debit, fee = base[1]["debit"], base[1]["fee"]
    net = audit._booked(mark["qty"]*mark["price"]-mark["fee"]-debit)/100
    for k in ("C", "D"):
        row = dict(base[0], book=k, origin="extra", id="extra:"+d["id"], family=d["family"])
        buy = dict(base[1], **row)
        buy.update(kind="account_buy", at=t+1)
        trigger = dict(row, kind="account_trigger", reason="Target", trigger=t+2, at=t+2,
                       evidence=dict(mark=mark, net=net))
        sale = dict(row, kind="account_sell", at=t+3, trigger=t+2, reason="Target",
                    net=net, cashAfter=round(100000+net, 2), entry=buy["price"], fill=t+1, entryFee=fee,
                    peakMark=mark, peakAt=t+2, peakNet=net, runner=True,
                    **dict(mark, quoteAt=t+2.9, depthAt=t+2.9))
        s["rows"].extend([row, buy, trigger, sale])
        s["x"]["books"][k].update(trades=1, won=1, cash=sale["cashAfter"], net=net,
                                  runners=1, fees=round(fee+mark["fee"], 2))
    result = audit.evaluate(**s)
    assert result["comparable"], result["issues"]
    assert result["today"]["values"]["A"]["trades"] == result["today"]["values"]["A0"]["trades"] == 0
    assert result["today"]["values"]["C"]["trades"] == result["today"]["values"]["D"]["trades"] == 1
    assert result["today"]["values"]["C"]["net"] == net > 0
    assert audit.validate_branch([dict(r, book="one_base") for r in s["rows"][-4:]],
                                 dict(s["x"], books={"one_base":s["x"]["books"]["D"]}),
                                 s["settings"], s["decisions"])["valid"]


def test_row_cannot_change_contract_terms_or_claim_an_unearned_exit(fixture):
    for field, value in (("id", "bogus"), ("instrument", 8), ("slice", 999999), ("lot", 13)):
        s = sample(fixture)
        for r in s["rows"]:
            if r["book"] == "B":
                r[field] = value
        assert audit.evaluate(**s)["today"]["faults"].keys() == {"B"}
    s = sample(fixture)
    s["lead"][0]["exit_trigger_t"] += .5
    assert audit.evaluate(**s)["today"]["faults"].keys() == {"A0", "C"}


def blocks(fixture, n, change=None):
    out = []
    for i, d in enumerate(dates(n)):
        data = sample(fixture, d)
        if change:
            change(i, data)
        out.append(audit.evaluate(**dict(data, prior=out)))
    return out


def test_discovery_requires_an_independent_frozen_confirmation(fixture):
    out = blocks(fixture, 40)
    assert all(x["recommendation"] is None for x in out[:-1])
    assert out[19]["nomination"] == "D" and out[19]["days"] == 20
    assert out[20]["testing"] == "D" and out[20]["days"] == 1
    end = out[-1]
    assert end["recommendation"] == "D" and end["clean"] == 20 and end["released"]
    assert set(end["dates"]).isdisjoint(out[19]["dates"])
    assert end["books"]["B"]["status"] == "Not registered"
    assert end["books"]["D"]["totals"]["adjustedP"] == pytest.approx(3/(2**20))
    assert end["books"]["D"]["mirror"]["delta"] > end["books"]["D"]["totals"]["delta"]
    assert audit.public(end)["books"]["D"]["totals"]["different"] == 20
    assert end["watch"] == []


def test_failed_confirmation_cannot_switch_to_another_candidate(fixture):
    def damage(i, d):
        if i == 26:
            d["x"]["books"]["D"]["cash"] = 99999
    end = blocks(fixture, 40, damage)[-1]
    assert end["testing"] == "D" and not end["recommendation"] and not end["nomination"]
    assert end["books"]["D"]["days"] == 19 and end["books"]["B"]["status"] == "Not registered"


def test_a_new_version_breaks_confirmation(fixture):
    end = blocks(fixture, 40, lambda i, d: d.update(version="b"*64) if i >= 20 else None)[-1]
    assert not end["recommendation"] and len(end["changed"]) == 20


def test_missing_dates_and_version_drift_cannot_slide_the_window(fixture):
    out = blocks(fixture, 19)
    d = sample(fixture, dates(20)[-1])
    d["prior"] = out[6:]
    end = audit.evaluate(**d)
    assert end["clean"] == 14 and end["days"] == 20 and not end["nomination"]
    d["prior"] = out[5:]
    assert audit.evaluate(**d)["nomination"] == "D"
    d["prior"] = out+[out[0]]
    assert audit.evaluate(**d)["clean"] == 19
    d["prior"][2] = dict(out[2], version="b"*64)
    assert not audit.evaluate(**d)["nomination"]


def test_adopted_change_uses_deployed_ledger_and_never_trades(fixture):
    out = blocks(fixture, 40)
    day = dates(41)[-1]
    d = sample(fixture, day)
    adoption = dict(book="D", approved=out[-1]["day"], since=day, version="b"*64)
    d.update(prior=out, version="b"*64, adoptions=[adoption])
    assert audit.evaluate(**d)["watch"][0]["status"] == "Watching"
    d["lead"][0].update(fill_exit=87, net_rs=-13174.75, capital_after=86825.25)
    followup = audit.evaluate(**d)
    assert followup["watch"][0]["status"] == "Review rollback"
    assert not followup["recommendation"]
    d["adoptions"][0]["book"] = "C"
    assert audit.evaluate(**d)["watch"][0]["status"] == "Unverified"


def test_external_watch_is_append_only_and_has_no_authority(tmp_path, fixture):
    assert audit.adoptions(tmp_path, []) == []
    ledger = audit.cycle.folder(tmp_path) / "adoptions254.json"
    ledger.parent.mkdir(parents=True)
    row = dict(book="B", approved="2027-03-01", since="2027-03-02", version="b"*64)
    ledger.write_text(json.dumps({"adoptions": [row]}), encoding="utf8")
    approved = audit.adoptions(tmp_path, [])
    assert approved == [row]
    reported = audit.evaluate(**sample(fixture, row["since"]), adoptions=approved)
    assert not reported["recommendation"]
    assert reported["watch"][0]["status"] == "Unverified"
    old = [{"accounts":reported}]
    for bad in ("{", "[]", '{"adoptions":[]}', json.dumps({"adoptions":[dict(row, book="D")]})):
        ledger.write_text(bad, encoding="utf8")
        registrations = audit.adoptions(tmp_path, old)
        reviewed = audit.evaluate(**sample(fixture), adoptions=registrations)
        assert reviewed["adoptions"] == [row] and "damaged" in reviewed["issues"][0]
        assert not reviewed["recommendation"]
    ledger.unlink()
    assert audit.adoptions(tmp_path, old) == [row]


def test_approval_cannot_be_reconstructed_by_dropping_a_closed_block(fixture):
    out = blocks(fixture, 39)
    d = sample(fixture, dates(40)[-1])
    end = audit.evaluate(**dict(d, prior=out[:19]+out[20:]))
    assert not end["nomination"] and not end["recommendation"]
    assert any("registration" in note for note in end["issues"])


def test_no_promising_headline_can_override_risk_or_execution(fixture):
    v = audit.evaluate(**sample(fixture))["today"]["values"]
    cases = [deepcopy(v) for _ in range(20)]
    assert audit._totals(cases, "D")[1] == []
    cases[0]["D"]["harm"]["A"]["cut"] = 1
    cases[1]["D"]["harm"]["A"]["newLoss"] = 1
    cases[2]["D"]["drawdown"] = 50000
    cases[3]["D"]["net"] = -40000
    for row in cases:
        row["A"]["estimated"] = 1
    totals, issues = audit._totals(cases, "D")
    assert totals["delta"] > 0 and totals["adjustedP"] < .05
    assert any("runner" in x for x in issues)
    assert any("drawdown" in x for x in issues)
    assert any("worst day" in x for x in issues)
    assert any("became a loss" in x for x in issues)
    assert any("full-depth" in x for x in issues)


@pytest.mark.parametrize("mode",["gap","delayed"])
def test_one_interruption_keeps_the_next_full_depth_trade(fixture, mode):
    raw = subprocess.check_output(["node","accounts254.cjs","--json","--"+mode],
                                  cwd=Path(__file__).parent,timeout=10)
    case = sample(json.loads(raw))
    if mode=="gap":
        first = case["lead"][0]["t_in"]
        case["interruptions"] = [(first+2,first+3)]
    out = audit.evaluate(**case)
    assert out["comparable"] and out["clean"]==1, out["issues"]
    d = out["today"]["values"]["D"]
    assert d["measuredTrades"] == d["excludedTrades"] == 1
    assert d["net"] == case["x"]["books"]["D"]["net"] and d["trades"] == 2
    assert out["interruptions"]==int(mode=="gap")
    for ref in ("A","A0"):
        e = d["evidence"][ref]
        assert e["excludedTrades"] == e["depthTrades"] == 1
        assert e["depthDelta"] == d["changes"][ref]["extra"] == d["measuredNet"]
        assert e["depthDelta"]+e["excludedDelta"] == pytest.approx(d["net"]-out["today"]["values"][ref]["net"])
    if mode=="delayed":
        assert d["lost"]==1 and d["exclusions"]["Delayed sale"]==1
        for r in case["rows"]:
            if r["book"]=="D" and r.get("delayed"):r["delayed"]=False
        assert "D" in audit.evaluate(**case)["today"]["faults"]


def test_idle_gap_is_local_and_bad_clocks_are_rejected(fixture):
    case = sample(fixture)
    day = case["day"]
    start = audit._time(day,"09:15")
    case["x"]["gaps"] = 1
    case["interruptions"] = [(start+1,start+2)]
    report = audit.evaluate(**case)
    assert report["counted"] and report["excludedSources"]==0
    assert report["today"]["values"]["D"]["measuredTrades"]==2
    first = case["lead"][0]["t_in"]
    resumed = audit.evaluate(**dict(case,interruptions=[(first-1,first)]))
    assert resumed["excludedSources"]==0 and resumed["today"]["values"]["D"]["measuredTrades"]==2
    for bad in ([],[(start+3,start+2)],[(start, start+50000)]):
        assert not audit.evaluate(**dict(case,interruptions=bad))["counted"]


def test_a_missing_mirror_purchase_is_local(fixture):
    case = sample(fixture)
    initial = next(r for r in case["rows"] if r["book"]=="A0")
    missed = dict(initial,kind="account_miss",at=initial["at"]+5,reason="No full ask")
    case["rows"] = [initial,missed]+[r for r in case["rows"] if r["book"]!="A0"]
    case["x"]["books"]["A0"] = dict(empty(fixture)["x"]["books"]["A0"],missed=1)
    result = audit.evaluate(**case)
    assert result["counted"] and result["excludedSources"]==1
    values = result["today"]["values"]
    assert values["A0"]["missing"]==1 and values["A0"]["trades"]==0
    for ref in ("A","A0"):
        e = values["D"]["evidence"][ref]
        assert e["depthTrades"] == 1 and e["exclusionReasons"]=={"Mirror missing":1}
        assert e["depthDelta"]==values["D"]["changes"][ref]["extra"]
        assert e["excludedDelta"]+e["depthDelta"] == pytest.approx(values["D"]["net"]-values[ref]["net"])


def test_omitted_official_source_requires_localized_coverage_failure(fixture):
    case = empty(fixture)
    case["lead"] = sample(fixture)["lead"]
    case["x"]["missingSource"] = case["x"]["gaps"] = 1
    t = case["lead"][0]["t_in"]
    out = case["lead"][0]["t_out"]
    case["x"]["unseenSales"] = [dict(key=case["lead"][0]["key"],sourceAt=t,sale=out,previous=t-1,at=out)]
    assert not audit.evaluate(**dict(case,interruptions=[(t-4,t-3)]))["counted"]
    report = audit.evaluate(**dict(case,interruptions=[(t-1,t+7)]))
    assert report["counted"] and report["excludedSources"] == 1
    assert report["today"]["values"]["D"]["evidence"]["A"]["depthDelta"]==0
    assert report["today"]["values"]["D"]["evidence"]["A"]["excludedDelta"]==-case["lead"][0]["net_rs"]


def test_short_unseen_sale_must_be_proven_between_adjacent_publications(fixture):
    case = empty(fixture)
    t = sample(fixture)["lead"][0]
    start = t["t_in"]
    t.update(t_out=start+2, exit_trigger_t=start+1)
    case["lead"]=[t]
    receipt = dict(key=t["key"],sourceAt=start,sale=t["t_out"],previous=start-.2,at=start+2.3)
    case["x"].update(missingSource=1,unseenSales=[receipt])
    result = audit.evaluate(**case)
    assert result["counted"] and result["excludedSources"]==1, result["issues"]
    assert result["today"]["values"]["D"]["evidence"]["A"]["depthTrades"]==0
    for bad in ([], [dict(receipt,sale=start+1)], [dict(receipt,previous=start+.1)],
                [dict(receipt,key="other")], [dict(receipt,at=start+5)]):
        case["x"]["unseenSales"]=bad
        assert not audit.evaluate(**case)["counted"]


def test_touch_fill_affects_only_its_component_and_never_creates_evidence(fixture):
    case = sample(fixture)
    case["lead"][0]["fill_in"]="touch"
    report = audit.evaluate(**case)
    assert report["clean"] == 1
    values = report["today"]["values"]
    b, failures = audit._totals([values]*20,"B")
    assert b["depthDifferent"]==0 and "Insufficient full-depth evidence" in failures
    assert b["touchDelta"]==b["delta"]
    for ref in ("A","A0"):
        d, failures = audit._totals([values]*20,"D",ref)
        assert not failures
        assert d["depthDifferent"]==d["depthTrades"]==d["estimatedTrades"]==20
        assert d["depthDelta"]==d["changes"]["extra"] and d["touchDelta"]==d["changes"]["protected"]
        assert d["depthAdjustedP"]==d["adjustedP"]


def test_displacement_cost_sign_and_undeployed_missing_runner():
    lead = dict(key="leg", t_in=120, qty=1000, fill_entry=100, fill_in="sweep", fill_out="sweep",net_rs=25000)
    displaced = dict(key="leg", origin="pair", sourceAt=120, kind="account_displaced",reason="Already occupied")
    assert audit._harm([lead],[])["cut"]==1
    assert audit._harm([lead],[dict(lead,origin="pair",net_rs=24999)])["cut"]==0
    assert audit._harm([lead],[dict(lead,origin="pair",net_rs=23749)])["cut"]==1
    for net in (-10000,25000):
        e = audit._evidence([dict(lead,net_rs=net)],{},[],[displaced],{},"A")
        assert e["displacedCost"]==net and e["displacedWinners"]==int(net>0)
        assert e["displacedProfit"]==max(0,net) and e["displacedLoss"]==max(0,-net)
        assert e["depthDelta"]==-net
    # A pre-registered skip is not an occupancy loss.
    assert audit._evidence([lead],{},[],[dict(displaced,reason="Entry declined")],{},"A")["displacedCost"]==0


def test_learner_veto_cannot_be_relabelled_an_occupancy_cost(fixture):
    case = empty(fixture)
    source = next(r for r in sample(fixture)["rows"] if r["book"]=="D")
    decision = {(source["key"],source["sourceAt"]):dict(allow=False)}
    case["x"]["books"]["D"]["displaced"]=1
    def receipt(why):
        row = dict(source,kind="account_displaced",reason=why)
        return audit._audit("D",[row],case["x"],case["settings"],[],decision)
    assert receipt("Prior sessions · avoid")[0]["displaced"]==1
    for label in ("Already occupied","Order pending"):
        with pytest.raises(ValueError, match="Displacement reason"):
            receipt(label)


def test_runner_money_has_an_aggregate_cap_independent_of_small_cuts(fixture):
    v = audit.evaluate(**sample(fixture))["today"]["values"]
    for retained, allowed in ((24999,True),(24750,True),(24749,False)):
        v["D"]["harm"]["A"].update(runnerBaseline=25000,runnerRetained=retained)
        totals, failures = audit._totals([v]*20,"D")
        assert totals["runnerBaseline"]==500000
        assert totals["runnerRetained"]==retained*20
        assert ("Less than 99% of matched runner money retained" not in failures)==allowed
    v["D"]["lossMoney"]=30000
    assert "Higher losing rupees" in audit._totals([v]*20,"D")[1]


def test_missing_last_day_releases_without_inventing_a_zero_or_changing_version(fixture):
    previous = blocks(fixture,19)
    def calculate(prior):
        return audit.evaluate(dates(20)[-1],[],{},[],{},prior,clean=False,version=None,missingReason="Laptop stopped")
    out = calculate(previous)
    assert out["released"] and out["days"]==20 and out["clean"]==19 and out["nomination"]=="D"
    assert out["version"]==previous[0]["version"] and not out["leadClean"] and not out["counted"]
    assert out["today"]["values"]=={} and out["today"]["faults"]=={"session":"Laptop stopped"}
    assert out["books"]["D"]["totals"]["net"]==round(previous[-1]["today"]["values"]["D"]["net"]*19,2)
    assert not calculate(previous[5:])["nomination"] and not calculate([])["canPass"]
    broken = previous[:-1]+[dict(previous[-1],version="f"*64)]
    assert not calculate(broken)["nomination"] and not calculate(broken)["canPass"]
    next_day = sample(fixture,dates(21)[-1])
    assert audit.evaluate(**dict(next_day,prior=previous+[out]))["testing"]=="D"


def test_coverage_warning_when_too_few_dates_remain_for_depth(fixture):
    previous = []
    for day in dates(13):
        previous.append(audit.evaluate(**dict(empty(fixture,day), prior=previous)))
    assert previous[-2]["canPass"]
    latest = audit.public(previous[-1])
    assert latest["counted"] and latest["clean"]==13 and not latest["canPass"]
    assert any("eight fully evidenced" in note for note in latest["issues"])
    assert '"delta"' not in json.dumps(latest)


@pytest.mark.parametrize("opening", ["bad_lead", "bad_mirror"])
def test_funded_discovery_first_covered_pair_sets_baseline(fixture, opening):
    def change(i, case):
        if not i:
            case["version"] = "b"*64
            if opening == "bad_lead":
                case["clean"] = False
            else:
                case["x"]["books"]["A0"]["cash"] -= 1
    out = blocks(fixture, 20, change)
    assert not out[0]["counted"] and out[0]["baseline"] is None
    assert out[-1]["baseline"] == "a"*64 and not out[-1]["changed"]
    assert out[-1]["clean"] == 19 and out[-1]["nomination"] == "D"
    # A missing last day can carry the established identity but not the
    # version from the rejected opening day.
    last = audit.evaluate(dates(20)[-1], [], {}, [], {}, out[:-1], clean=False,
                          version=None, missingReason="Interrupted")
    assert last["version"] == "a"*64 and last["clean"] == 18 and last["nomination"] == "D"
    # Drift after the first verified pair still blocks the whole block.
    out[5] = dict(out[5], version="c"*64, leadClean=False)
    last = audit.evaluate(**dict(sample(fixture,dates(20)[-1]), prior=out[:-1]))
    assert last["changed"] == dates(20)[5:6] and not last["nomination"]


def test_funded_depth_progress_tracks_each_reference_without_return_leak(fixture):
    first, second, third = dates(3)
    one = audit.evaluate(**sample(fixture, first))
    # Treat an earlier day as a full-depth difference only against A.
    one["today"]["values"]["D"]["evidence"]["A0"]["depthDelta"] = 0
    two = audit.evaluate(**dict(empty(fixture, second), prior=[one], clean=False))
    result = audit.evaluate(**dict(empty(fixture, third), prior=[one,two]))
    # A future private field must not expose return direction in the public file.
    result["books"]["D"]["depthProgress"]["A"]["delta"] = 42
    result["books"]["D"]["depthProgress"]["net"] = 123
    view = audit.public(result)
    progress = view["books"]["D"]["depthProgress"]
    assert progress == {"required":8, "A":{"dates":1,"projected":6.7}, "A0":{"dates":0,"projected":0.0}}
    assert "depthProgress" not in view["books"]["A"] and not view["released"]
    assert all(k not in json.dumps(view) for k in ('"totals"', '"mirror"', '"today"', '"net"', '"delta"', '"depthDelta"'))
    # No matched day is an unavailable projection, not a projection of zero.
    bad = audit.evaluate(**dict(empty(fixture, first),clean=False))
    assert audit.public(bad)["books"]["B"]["depthProgress"]["A"]["projected"] is None
