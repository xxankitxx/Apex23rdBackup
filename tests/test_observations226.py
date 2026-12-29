"""Observe saved score and bid facts only. No engine, trading model or market tape."""
from datetime import datetime
import json
from pathlib import Path

import pytest

from apex.conductor import evolution_observations as obs


DAY = "2026-12-28"
OPEN = datetime.fromisoformat(f"{DAY}T09:15:00+05:30").timestamp()


def record(sec, *, side="CE", strike=25400, qty=65, bid=None, level=30, grade=True, **extra):
    at = OPEN + sec
    detail = [[n, 1, score, n * score / 100, None]
              for n, score in zip((15, 20, 30, 12, 15, 8), (50, -10, 30, 20, level, 0))]
    net = sum(d[3] for d in detail)
    obj = dict(at=at, received=at + .2, day=DAY, evidenceSchema=185, gradeVersion=2,
               sequence=int(sec * 100), worker="one", w0="2026-12-29",
               quoteClock=dict(guard=False, feed="LIVE"), halted=False,
               contract=[strike, side, qty], detail=detail, trade=None,
               reading=[net, 100, net if grade else None, "Mixed", grade, False],
               prices=[[f"{strike}|{side}", qty, 9999, bid, -100]])
    obj.update(extra)
    return obj


def records():
    # One opening sized bid, continuity records with no price, two fresh later marks.
    # Both endpoints use the publication clock.
    rows = [record(1, bid=100)]
    rows += [record(s) for s in range(6, 301, 5)]
    rows += [record(301.5, bid=110)]
    rows += [record(s) for s in range(306, 901, 5)]
    rows += [record(901.5, bid=90)]
    return rows


def test_direction_size_and_timing_of_links():
    data = obs._audit(records(), DAY)
    h5, h15 = (data["horizons"][k] for k in ("5m", "15m"))
    assert h5["matched"] == h15["matched"] == 1
    assert h5["scores"]["flat"]["combined"]["for"] == dict(n=1, higher=1, mean_pct=10)
    assert h15["scores"]["flat"]["stocks"]["against"] == dict(n=1, higher=0, mean_pct=-10)
    assert h15["scores"]["spaced"]["sellers"]["neutral"]["n"] == 1
    assert h5["scores"]["held"]["sellers"]["neutral"]["n"] == 0
    assert h5["scores"]["flat"]["flow"]["for"]["higher"] == 1
    pair = next(p for p in data["overlap"] if (p["first"], p["second"]) == ("anchor", "stocks"))
    assert pair == dict(first="anchor", second="stocks", same=0, signed=len(records()))
    assert data["sr"]["high"]["raw"][0]["bid_change_pct"] == {"5m":10,"15m":-10}
    for horizon in (h5, h15):
        assert horizon["matched"] + sum(horizon["missing"].values()) == data["counts"]["priced"]


@pytest.mark.parametrize("case", ["expiry", "side", "strike", "stale", "size", "missing", "restart", "pause", "gap", "guard"])
def test_unsupported_pairs_are_unknown_and_never_skip_to_a_more_favourable_bid(case):
    rows = records()
    # Add a second, attractive quote one tenth of a second later. The first
    # eligible publication and its missing price are the only allowed evidence.
    i = next(i for i, x in enumerate(rows) if x["at"] == OPEN + 301.5)
    rows.insert(i+1, record(301.6, bid=140))
    if case == "expiry":
        rows[i]["w0"] = "2027-01-05"
    if case == "strike":
        rows[i] = record(301.5, strike=25350, bid=111)
    if case == "side":
        rows[i] = record(301.5, side="PE", bid=111)
    if case == "size":
        rows[i] = record(301.5, qty=130, bid=110)
    if case == "missing":
        rows[i]["prices"][0][3] = None
    if case == "restart":
        rows[6]["worker"] = "other"
    if case == "pause":
        rows[6]["halted"] = True
    if case == "guard":
        rows[6]["quoteClock"]["guard"] = True
    if case == "stale":
        rows[6]["received"] += 10
    if case == "gap":
        del rows[6]
    h = obs._audit(rows, DAY)["horizons"]["5m"]
    if case in {"expiry","side","strike","missing"}:
        assert h["matched"] == 0
    else:
        assert h["matched"] == 1 and h["scores"]["flat"]["combined"]["for"]["mean_pct"] == 10
        assert h["size_changed"] == int(case=="size")
        assert h["across_break"] == 1


def test_size_change_and_first_endpoint_only():
    a = record(1,bid=100,qty=130,srMarket=[25103,25129])
    b = record(301,bid=120,qty=65)
    d = obs._audit([a,b], DAY)
    h = d["horizons"]["5m"]
    assert h["size_changed"] == 1 and h["scores"]["flat"]["combined"]["for"]["mean_pct"] == 20
    point = d["sr"]["high"]["weighted"][0]
    assert (point["spot"],point["fut"],point["points"],point["followup"]["5m"]) == (25103,25129,4.5,"size_changed")
    for bad in (dict(b,halted=True),dict(b,received=OPEN+306),dict(b,prices=[])):
        assert obs._audit([a,bad,record(302,bid=160)], DAY)["horizons"]["5m"]["matched"] == 0


def test_flat_and_held_populations_and_missing_grades_are_distinct():
    rows = records()
    rows[0] = record(1, bid=100, grade=False, trade=["NIFTY|OPT|2026-12-29|25400|CE"])
    first = obs._audit(rows, DAY)["horizons"]["5m"]
    assert first["held"] == 1 and not first["flat"]
    assert first["scores"]["held"]["structure"]["for"]["n"] == 1
    assert first["scores"]["held"]["combined"]["for"]["n"] == 0
    assert first["scores"]["held"]["combined"]["neutral"]["n"] == 0
    rows[0] = record(1, bid=100)
    rows[0]["other"] = record(1, side="PE", bid=105)
    rows[0]["prices"].extend(rows[0]["other"]["prices"])
    later = next(x for x in rows if x["at"] == OPEN + 301.5)
    later["prices"].extend(record(301.5, side="PE", bid=115)["prices"])
    first = obs._audit(rows, DAY)["horizons"]["5m"]
    assert first["flat"] == 2 and not first["held"]


def test_spaced_samples_lock_time_even_when_first_mark_later_missing():
    rows = records()
    rows.insert(1, record(2, bid=90))
    i = next(i for i, x in enumerate(rows) if x["at"] == OPEN + 301.5)
    rows[i]["prices"][0][3] = None
    rows.insert(i+1, record(302.5, bid=110))
    h5 = obs._audit(rows, DAY)["horizons"]["5m"]
    assert h5["matched"] == 1 and h5["spaced"] == 0


def test_held_price_clock_and_identity_are_checked_when_available():
    x = record(10, bid=114, trade=["NIFTY|OPT|2026-12-29|25400|CE", OPEN+8])
    x["heldExit"] = dict(contract="25400|CE", units=65, bidSweep=114,
                         quoteAt=OPEN+9, depthAt=OPEN+9, validUntil=OPEN+12)
    assert obs._quotes(x) == {"25400|CE":(65,114)}
    for invalid in (dict(contract="25400|PE"), dict(depthAt=OPEN+11),
                    dict(quoteAt=OPEN+7), dict(validUntil=OPEN+9), dict(units=130)):
        assert not obs._quotes(dict(x, heldExit=dict(x["heldExit"], **invalid)))


def test_sr_keeps_owner_raw_five_and_a_separately_spaced_set():
    rows = [record(0,level=99)] + [record(i,level=80-i) for i in range(1,7)]
    rows += [record(302,level=25), record(320,level=55,side="PE"),
             record(321,level=98,side="PE"),record(20700,level=100)]
    # The high before the clock boundary, the low-quality point and the
    # post-15:00 reading never enter either ranking.
    rows[9]["detail"][4] = [15, .10, 98, 1.47, None]
    rows[9]["reading"][0] -= 14.7 - 1.47
    rows[9]["reading"][1] -= 13.5
    rows[9]["reading"][2] = rows[9]["reading"][0]
    sr = obs._audit(rows, DAY)["sr"]
    assert [z["score"] for z in sr["high"]["raw"]] == [79,78,77,76,75]
    assert [z["score"] for z in sr["high"]["spaced"]] == [79,25]
    assert [z["score"] for z in sr["low"]["spaced"]] == [-55]
    assert not sr["high"]["raw"][0]["bid_change_pct"]


def test_fail_closed_on_duplicate_quote_unknown_version_or_corruption(tmp_path):
    assert not obs.analyze(tmp_path, DAY)["metrics"]
    folder = tmp_path / "evidence"
    folder.mkdir()
    path = folder / (DAY + ".jsonl")
    for bad in [record(6, day="2026-12-29"),record(6,gradeVersion=3),
                record(6, prices=record(6)["prices"] * 2),record(6, reading=[]),record(1)]:
        path.write_text(json.dumps(record(1,bid=123)) + "\n" + json.dumps(bad), encoding="utf-8")
        result = obs.analyze(tmp_path, DAY)
        assert result["issues"] and not result["detail"] and not result["metrics"]
    path.write_bytes(b'{"broken":')
    assert not obs.analyze(tmp_path,DAY)["detail"]


def test_only_within_side_comparisons_enter_history():
    assert obs.compact({}) == obs.compact(None) == {}
    d = obs._audit(records(), DAY)
    assert not obs.compact(d)
    d["version"] = "legacy-example"
    # CE has 'for', PE has 'against'. They cannot supply each other's missing sign.
    scores = d["horizons"]["5m"]["scores"]
    scores["flat_PE"]["combined"]["against"] = dict(n=1500,mean_pct=-4)
    assert "combined" not in obs.compact(d)["delta_pp"]["5m"]
    scores["flat_PE"]["combined"]["for"] = dict(n=60, mean_pct=-2)
    scores["flat_CE"]["combined"]["against"] = dict(n=5, mean_pct=4)
    assert obs.compact(d)["delta_pp"]["5m"]["combined"] == 4


def test_history_weights_days_equally_and_honours_version_cutoff_and_limit():
    def review(day, change, version="a"):
        return dict(day=day, observations=dict(schema=1, version=version,
                    delta_pp={"5m":{"flow":change}}))
    days = [review("2026-12-21", 1), review("2026-12-22", 3, "b"),
            review("2026-12-21", 4), review("2026-12-28", -2)]
    h = obs.history(days)
    assert len(h) == 2 and "· 2" in h[0]["value"] and "-0.50 pp · 1/2" in h[1]["value"]
    assert len(obs.history([days[0]] + [days[1]]*99 + [days[-1]])) == 1
    assert not obs.history([{}]) and not obs.history([])


@pytest.mark.parametrize("day,publications,priced,matched,spaced", [
    ("2026-12-24", 22457, 11158, [5659,4132], [33,11]),
    ("2026-12-28", 21928, 22810, [12263,10617], [75,24]),
])
def test_local_observer_archive_if_present(day, publications, priced, matched, spaced):
    # Only the dated observer evidence is read. Never load a market tape or publish a file.
    base = Path(__file__).resolve().parents[1] / "data"
    if not (base / "evidence" / (day + ".jsonl")).is_file():
        pytest.skip("Local closed observation file unavailable")
    result = obs.analyze(base, day)
    d = result["detail"]
    assert d["counts"]["publications"] == publications and d["counts"]["priced"] == priced
    assert bool(result["issues"]) == (day == "2026-12-24")
    assert len(d["overlap"]) == 21
    for i, key in enumerate(("5m", "15m")):
        horizon = d["horizons"][key]
        assert horizon["matched"] == matched[i] and horizon["spaced"] == spaced[i]
        assert horizon["held"] + horizon["flat"] == horizon["matched"]
        assert horizon["matched"] + sum(horizon["missing"].values()) == priced
        assert set(horizon["scores"]["all"]) == set(obs.FACTORS)
    assert len(json.dumps(result, allow_nan=False)) < 32000
