"""Detached observer fixtures and independent Python ledger checks. No tapes."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from apex.conductor.evolution_evidence import analyze
from apex.conductor.premium_review import review, present, history, compact, exit_pairs

DAY = "2026-12-23"
SCRIPT = Path(__file__).with_name("premium232.cjs")
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="Node required for the actual evidence worker")


def run(*args):
    subprocess.run([NODE, str(SCRIPT), *map(str, args)], check=True, timeout=60,
                   capture_output=True, encoding="utf-8")


@pytest.fixture(scope="module")
def sample(tmp_path_factory):
    root = tmp_path_factory.mktemp("observer232")
    run(root, "complete")
    return root


def test_microstructure_unit_cases():
    run()


def test_published_observer_to_nightly_review(sample):
    result = review(sample, DAY, {})
    assert len(result["books"]) == 3
    x = result["books"]["expansion"]
    assert x["fees_rs"] == 326.16 and x["observed_sold_rs"] == 21855.09
    assert not x["settled"] and x["reported_net"] is None  # deliberately late start and early close
    assert x["signals"] == x["closes"] == 1 and not x["overlaps"]
    assert not result["step_delta_rs"]
    assert result["books"]["continuation"]["skipped"] == 1
    assert result["books"]["protection"]["skipped"] == 1
    d = result["opportunities"]
    assert d["complete"] and d["breaks"] == 1 and not d["missing_marks"]
    g = d["groups"]["confirmation failed"]
    assert g["60s_positive"] == g["180s_negative"] == 1
    out = analyze(sample, DAY)
    assert out["detail"]["premium_lab"]["opportunities"] == d
    assert any(m["label"] == "Range breaks" for m in out["metrics"])
    assert "provisional" in str(list(present(result))).lower()
    trade = x["trades"][0]
    live = {1: dict(filled_at=trade["t_in"]+.1, exit=trade["t_out"]+.2)}
    assert review(sample, DAY, live)["books"]["expansion"]["overlaps"] == 1


def test_restart_keeps_sales_excludes_unknown_diagnostics(tmp_path):
    run(tmp_path)
    out = review(tmp_path, DAY)
    assert not out["opportunities"]["complete"]
    assert out["opportunities"]["missing_marks"] == 2
    assert out["books"]["expansion"]["closes"] == 1
    assert out["books"]["expansion"]["overlaps"] is None
    assert not out["step_delta_rs"]


def test_missing_data_is_not_break_even(tmp_path):
    r = review(tmp_path, DAY)
    assert r["books"] == {} and r["opportunities"] is None and r["issues"]
    assert not r["step_delta_rs"]
    assert compact(r) == {"paired": False}


def test_matched_multi_day_history(sample):
    r = review(sample, DAY, {})
    assert not compact(r)["paired"]  # the early test close cannot enter a multi-day comparison
    for b in r["books"].values():
        b.update(ended=True)
    from copy import deepcopy
    one = compact(r)
    assert one["paired"] and not one["clean"]
    other = dict(one, build="changed")
    latest = deepcopy(one)
    latest["daily"]["expansion"].update(observed_sold_rs=-100, losses=1, peak_to_loss=1)
    days = [dict(day=d, premium_forward=record) for d,record in
            zip(["2026-12-30","2026-12-31","2027-01-01","2027-01-04"], [one,other,{},latest])]
    rows = history(days)
    assert rows[0]["value"] == "2/4" and "0 clean" in rows[0]["note"]
    assert rows[1]["value"] == "1 losses / 2 closes"
    assert "21,755.09" in rows[1]["note"] and "1 positive to loss" in rows[1]["note"]
    assert "0.00" in rows[2]["note"]
    assert len(history(days+[dict(day="2027-01-05", premium_forward={"paired":False})])) == 1


def test_identical_entry_comparison_counts_both_directions(sample):
    b = review(sample, DAY, {})["books"]["expansion"]
    t = b["trades"][0]
    def book(nets, qty):
        return dict(b, trades=[dict(t, trigger=t["trigger"]+i, net=net, qty=units)
                               for i,(net,units) in enumerate(zip(nets, qty))])
    a = book([50, -10, 100, 90], [65]*4)
    c = book([-10, 25, 80, 660], [65,65,65,130])
    r = exit_pairs(a, c)
    assert r["matched"] == 3 and r["before_only"] == r["after_only"] == 1
    assert (r["hurt"],r["helped"],r["lost_winners"],r["avoided_losses"]) == (2,1,1,1)
    assert (r["gain_rs"],r["cost_rs"],r["delta_rs"]) == (35,80,-45)
    assert r["provisional"]
    assert exit_pairs(a, dict(c,build="other")) is None


@pytest.mark.parametrize("fault", ["fee", "fill", "time", "confirmation", "cash", "net", "policy", "truncated",
                                   "mark", "early", "wrong_contract", "duplicate", "partial"])
def test_damaged_files_fail_locally(fault, sample, tmp_path):
    shutil.copytree(sample/"evidence", tmp_path/"evidence")
    decision = fault in ("mark", "early", "wrong_contract", "duplicate", "partial")
    path = tmp_path/"evidence"/("premium-"+("decisions" if decision else "expansion")+"-"+DAY+".jsonl")
    rows = [json.loads(v) for v in path.read_bytes().splitlines()]
    if decision:
        mark = next(r for r in rows if r["kind"] == "mark")
        if fault == "mark":
            mark["net"] += .01
        elif fault == "early":
            mark["at"] = mark["signal"] + 59
        elif fault == "wrong_contract":
            mark["key"] += "X"
        elif fault == "duplicate":
            rows.insert(rows.index(mark), mark)
    else:
        events = {e["kind"]: e for r in rows for e in r["events"]}
        buy = events["bought"]["position"]
        if fault == "fee":
            buy["buyFee"] += .01
        elif fault == "fill":
            buy["test"]["econ"]["qty"] -= 65
        elif fault == "time":
            buy["buyDepth"] = buy["confirmation"]
        elif fault == "confirmation":
            events["confirmed"]["confirmBid"] = events["confirmed"]["ask"]
        elif fault == "cash":
            rows[-1]["account"]["cash"] += .01
        elif fault == "net":
            events["sold"]["trade"]["net"] += .01
        elif fault == "policy":
            for row in rows:
                row["account"]["policy"] = row["account"]["policy"].replace("expansion", "continuation")
    data = b"".join(json.dumps(row).encode()+b"\n" for row in rows)
    path.write_bytes(data[:-1] if fault in ("truncated", "partial") else data)
    out = review(tmp_path, DAY)
    assert "protection" in out["books"] and "continuation" in out["books"]
    if decision:
        assert out["opportunities"] is None
        assert out["books"]["expansion"]["reported_net"] is None
    else:
        assert "expansion" not in out["books"]
    assert not out["step_delta_rs"]
