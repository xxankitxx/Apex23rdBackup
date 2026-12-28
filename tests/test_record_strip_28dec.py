"""28 Dec evening: /api/record, the newest scorecard cut to the live account's three lines. Made-up files only."""
import json
import os

from apex import gateway


def _card(folder, day, net, call="too early"):
    card = {"day": day, "basis": "order-book prices less charges",
            "today": [{"account": "other", "net_rs": 1.0}, {"account": "conductor", "trades": 4, "lost": 2, "won": 2, "net_rs": net}],
            "record": {"since": "2026-12-24",
                       "rows": [{"account": "x", "net_rs": 9}, {"account": "conductor", "days": 2, "losing_days": 0, "winning_days": 2,
                                                                "trades": 8, "lost": 4, "won": 4, "net_rs": 32501.26}],
                       "enough_to_tell": {"trades": 8, "days": 2, "mean": 4.81, "call": call}}}
    with open(os.path.join(folder, f"scorecard_{day}.json"), "w", encoding="utf-8") as f:
        json.dump(card, f)


def test_newest_scorecard_and_only_the_live_account(tmp_path):
    folder = str(tmp_path)
    assert gateway.record_summary(folder) is None                      # no scorecard yet: nothing, not an error
    _card(folder, "2026-12-24", 18631.0)
    _card(folder, "2026-12-28", 13870.18)
    (tmp_path / "read_days.json").write_text("{}")                     # another file of that folder is never taken for a scorecard
    out = gateway.record_summary(folder)
    assert out["day"] == "2026-12-28" and out["last"] == {"trades": 4, "lost": 2, "won": 2, "net_rs": 13870.18}
    assert out["record"]["net_rs"] == 32501.26 and out["record"]["since"] == "2026-12-24" and out["record"]["losing_days"] == 0
    assert out["enough"] == {"trades": 8, "days": 2, "mean": 4.81, "call": "too early"}


def test_a_damaged_scorecard_gives_nothing(tmp_path):
    (tmp_path / "scorecard_2026-12-29.json").write_text("{half")
    assert gateway.record_summary(str(tmp_path)) is None
    assert gateway.record_summary(str(tmp_path / "missing")) is None
