"""1 Dec 2026 (docs/123): the checked record shown with each trade (apex/engine/track.py)."""
import json
import os

from apex.engine import track


def _trade(ret, pT=None, p20=None, score=None, peak=None, entry=100.0):
    t = {"entry": entry, "exit": entry * (1 + ret / 100.0), "ret_pct": ret}
    if pT is not None:
        t["fc"] = {"pT": pT, "pA": 0.4}
    if p20 is not None or score is not None:
        t["conviction"] = {"p_20": p20, "score": score}
    if peak is not None:
        t["peak_bid"] = entry * (1 + peak / 100.0)
    return t


def _paper(tmp_path, day, books):
    with open(os.path.join(tmp_path, f"{day}.json"), "w", encoding="utf-8") as fh:
        json.dump({k: {"trades": v} for k, v in books.items()}, fh)


def test_the_record_is_counted_by_book_and_reading_and_said_in_one_sentence(tmp_path):
    hi = [_trade(10.0, pT=0.50, peak=25.0)] * 4 + [_trade(-5.0, pT=0.47, peak=3.0)] * 2
    lo = [_trade(-8.0, pT=0.30, peak=2.0)] * 5 + [_trade(6.0, pT=0.44, peak=9.0)]
    _paper(tmp_path, "2026-11-30", {"lead": hi, "conductor": hi, "RAW": hi, "orb": [_trade(5.0, p20=55.0, score=80.0)] * 6})
    _paper(tmp_path, "2026-12-01", {"lead": lo, "few": [_trade(1.0, pT=0.5)] * 2,
                                    "open": [{"entry": 100.0, "exit": None, "ret_pct": None}]})
    out = os.path.join(tmp_path, "rec", "prob_record.json")
    rec = track.build(str(tmp_path), out)
    assert rec["days"] == ["2026-11-30", "2026-12-01"] and "conductor" not in rec["books"] and "RAW" not in rec["books"]
    assert "open" not in rec["books"]                                   # an open trade is not a result
    B = rec["books"]["lead"]
    assert (B["all"]["n"], B["all"]["won"]) == (12, 5)
    assert (B["fc:hi"]["n"], B["fc:hi"]["won"], B["fc:hi"]["r20"]) == (6, 4, 4)
    assert (B["fc:lo"]["n"], B["fc:lo"]["won"]) == (6, 1)
    assert track.load(out) == json.load(open(out, encoding="utf-8"))
    s = track.line({"fc": {"pT": 0.52}, "src": "lead"}, rec=rec)
    assert "live trades of lead to 2026-12-01: 12 trades, 42 % won" in s
    assert "target first 52 %: with 45 % or more, 6 trades, 67 % won, average +5.0 %" in s
    assert "the other side: 6 trades, 17 % won" in s and s.endswith("No reading has always won.")
    s = track.line({"fc": {"pT": 0.31}}, "lead", rec=rec)
    assert "with under 45 %, 6 trades, 17 % won, average -5.7 %" in s
    s = track.line({"conviction": {"p_20": 61.0, "score": 80.0}}, "orb", rec=rec)
    assert "Reach card says 61 % for +20 %: with 50 % or more stated, 6 trades, 100 % won" in s
    # a band with too few trades says so; a book with too few trades says nothing; nothing known says nothing
    s = track.line({"conviction": {"p_20": 10.0}}, "orb", rec=rec)
    assert "too few trades with under 30 % stated to say (0)" in s
    assert track.line({"fc": {"pT": 0.5}}, "few", rec=rec) is None
    assert track.line({"fc": {"pT": 0.5}}, "nobody", rec=rec) is None
    assert track.line({}, "lead", rec=rec).startswith("Checked record, live trades of lead")
    assert track.line(None, "lead", rec=rec) is None                    # never an error at an entry
    assert track.build(str(tmp_path), out, before="2026-12-01")["books"]["lead"]["all"]["n"] == 6


def test_a_missing_or_broken_record_says_nothing(tmp_path):
    assert track.load(os.path.join(tmp_path, "none.json")) is None
    p = os.path.join(tmp_path, "bad.json")
    open(p, "w").write("{not json")
    assert track.load(p) is None


def test_the_skew_and_agreement_records_are_counted_and_said(tmp_path):
    """1 Dec late night (owner: "Yes, show both"): the put-call skew and "all seven readings agree"."""
    yes = {"hw_n_with": 9, "breadth900_dir": 0.5, "bn300": 0.2, "bn_minus_nifty300": 0.1, "regime_with": True,
           "vwap_side_with": True, "day_move": 30.0}
    def tr(ret, rr, agree):
        return dict(_trade(ret), weather_trig=dict(yes if agree else dict(yes, day_move=-5.0), rr100=rr))
    _paper(tmp_path, "2026-12-01", {"lead": [tr(12.0, 0.5, False)] * 4 + [tr(-6.0, 0.5, False)] * 2 + [tr(-9.0, -1.0, True)] * 5
                                    + [tr(4.0, -1.0, True)]})
    rec = track.build(str(tmp_path), os.path.join(tmp_path, "r.json"))
    B = rec["books"]["lead"]
    assert (B["skew:puts"]["n"], B["skew:puts"]["won"], B["skew:calls"]["n"], B["skew:calls"]["won"]) == (6, 4, 6, 1)
    assert (B["agree:all"]["n"], B["agree:all"]["won"], B["agree:some"]["n"]) == (6, 1, 6)
    s = track.line({"weather_trig": dict(yes, rr100=-0.4)}, "lead", rec=rec)
    assert "Skew, calls dearer than puts: 6 trades, 17 % won, average -6.8 % (puts dearer: 6 trades, 67 % won, average +6.0 %)." in s
    assert "All 7 trend readings agree: 6 trades, 17 % won" in s and "(not all: 6 trades, 67 % won" in s
    s = track.line({"weather_trig": dict(yes, rr100=0.9, bn300=-0.1)}, "lead", rec=rec)
    assert "Skew, puts dearer than calls: 6 trades, 67 % won" in s and "Not all 7 trend readings agree: 6 trades" in s
    assert "Skew" not in track.line({"weather_trig": {"v": 5}}, "lead", rec=rec)      # a trigger without the items says nothing of them
    assert track.bands({"weather_trig": "x"}) == {}
