"""23 Dec: the held card's chance comes from the pair's own trades once the pair is the live account."""
from datetime import date

from apex.engine import summit_odds as O

POS = {"src": "apex_edge", "t_in": 1000.0, "key": "K", "entry_ask": 100.0, "expiry": "2026-12-29"}
Q = {"key": "K", "bid": 116.0, "ask": 116.3, "age": 0.0}


def test_the_pair_day_shows_its_own_counted_share_and_the_day_before_does_not():
    old = O.chance(date(2026, 12, 23), POS, Q, 1400.0)
    new = O.chance(date(2026, 12, 24), POS, Q, 1400.0)
    own = O.load_pair()
    assert "basis" not in old and old["p"] > 95
    assert new["basis"] == "pair" and new["model_p"] == old["p"] and new["p"] == own["bands"][4]["happened"] < 85
    assert new["band"]["won"] / new["band"]["n"] * 100 - new["p"] < 0.06 and new["trades"] == 98
    assert "validated" not in new and new["gain_pct"] == old["gain_pct"] and new["bid"] == 116.0


def test_first_minute_missing_quote_and_other_books():
    first = O.chance("2026-12-24", POS, Q, 1010.0)
    assert first["source"] == "entry reference" and first["p"] == first["book_p"] == round(100 * first["book_won"] / first["book_n"], 1)
    assert O.chance("2026-12-24", POS, None, 1400.0)["p"] is None
    assert O.chance("2026-12-24", dict(POS, src="noise_brk"), Q, 1400.0)["p"] is None


def test_an_unusable_file_never_brings_the_old_number_back(monkeypatch):
    monkeypatch.setattr(O, "load_pair", lambda: None)
    r = O.chance("2026-12-24", POS, Q, 1400.0)
    assert r["p"] is None and r["source"] == "unavailable" and r["basis"] == "pair"


def test_shares_rise_with_the_band():
    h = [b["happened"] for b in O.load_pair()["bands"]]
    assert h == sorted(h)


def test_each_book_carries_its_two_earlier_years():
    """23 Dec: the live weeks alone flatter both books; the card also shows the 471 sessions before they were picked."""
    import json
    from pathlib import Path
    own = json.loads(Path(O.__file__).with_name("summit_odds_pair.json").read_text("utf8"))
    for b in ("apex_edge", "spot_orb45"):
        e = own["books"][b]["earlier"]
        assert e["last"] < own["first"] and 0 < e["won"] < e["n"] and e["n"] > 500
