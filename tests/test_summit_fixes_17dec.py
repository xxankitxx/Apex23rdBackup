"""17 Dec 2026: faults an independent review found in the live account (conductor_summit) after its first live day."""
import json
from datetime import datetime

import pytest

from apex import config
from apex.engine import conductor as cond
from apex.engine import summit as S
from tests.test_summit_16dec import DAY, EXP, NOW, ORDER, Env, no, tape, ts


@pytest.fixture(autouse=True)
def _all_rules_on(monkeypatch):
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {})


def test_the_high_call_rule_still_works_after_a_restart():
    """It asked for a tape with no outage at all. Each restart of 16 Dec left one (97 s and 32 s), so from 12:18 the
    Leader could buy a call at the day's high and nothing on the screen said the rule was off."""
    t = tape(lambda i: 25000.0 + i * 0.01, upto=ts(10, 40))            # rising all morning
    t._resumed = True                                                  # as after reading the saved tape back
    t.add(ts(10, 41, 37), 25052.0)                                     # 97 seconds were not seen
    for sec in range(int(ts(10, 41, 38)), int(NOW) + 1):
        t.add(sec, 25052.0 + (sec - ts(10, 41, 37)) * 0.01)
    assert not t.whole() and 90 <= t.hole_s() <= 100
    f = {}
    assert "top" in (no(S.LEAD, "CE", env=Env(t), facts=f) or "") and "high_call" not in f.get("missing", [])
    long = tape(lambda i: 25000.0 + i * 0.01, upto=ts(10, 30))
    long._resumed = True
    long.add(ts(10, 40), 25050.0)                                      # ten minutes unseen: the day's range is not known
    for sec in range(int(ts(10, 40)) + 1, int(NOW) + 1):
        long.add(sec, 25050.0 + (sec - ts(10, 40)) * 0.01)
    f = {}
    assert no(S.LEAD, "CE", env=Env(long), facts=f) is None and "high_call" in f["missing"]


def test_a_tape_that_began_late_has_no_look_back_before_its_first_price():
    late = tape(lambda i: 25000.0, start=ts(10, 30), upto=ts(10, 50))
    assert not late.known(ts(10, 35), 900) and not late.known(ts(10, 44), 900) and late.known(ts(10, 46), 900)
    f = {}
    assert no(S.BRK, "CE", env=Env(late), now=ts(10, 35), facts=f) is None and "jump" in f["missing"]
    ok = tape(lambda i: 25000.0, start=ts(9, 16), upto=ts(9, 40))      # began with the session: as before
    assert ok.known(ts(9, 20), 900)


def test_the_rule_switch_warns_on_a_wrong_name_and_reaches_the_exit_rule(monkeypatch):
    assert config.SUMMIT_RULES_OFF == {}                               # (the fixture) ...
    monkeypatch.undo()
    assert config.SUMMIT_RULES_OFF == {"iv_line": "2026-12-17"} and S.unknown_off() == []
    assert "iv_line" in S.rules_for("summit", "2026-12-16") and "iv_line" not in S.rules_for("summit", "2026-12-17")
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {"hi_call": "2026-12-17", "late_take": "2026-12-17"})
    assert S.unknown_off() == ["hi_call"] and S.rules_for("summit", "2026-12-17") == S.SUMMIT_RULES
    d = S.describe("summit", "2026-12-17")
    assert any("WARNING" in x and "hi_call" in x for x in d) and any("switched OFF" in x and "late_take" in x for x in d)
    assert "14:00 exit" not in d[0] and "14:00 exit" in S.describe("summit", "2026-12-16")[0]
    assert S.exit_rules_for("summit", "2026-12-17") == () and S.exit_rules_for("summit", "2026-12-16") == ("late_take",)
    assert S.exit_rules_for("alpha", "2026-12-17") == ()
    a = cond.live_conductor("2026-12-17", ORDER, log_dir="")
    assert a._own_exit(None, {}, {}, None) is None                     # switched off: it never looks at the position


def test_signals_missed_while_holding_are_listed_and_two_strikes_are_two_lines(tmp_path):
    """16 Dec 12:21: the Opening range put came while the account held the Breakout's trade; the screen showed nothing.
    12:54 and 12:55: the filler's puts on two strikes with the same reason were one line."""
    d = str(tmp_path)
    a = cond.live_conductor(DAY, ORDER, log_dir=d)
    ctx = {"now_s": NOW, "now_dt": datetime.fromtimestamp(NOW, config.IST)}
    why = "summit: the filler trades only within 60 min after a losing Leader trade"
    a._log(ctx, "rule_block", book=S.FILL, rule=None, key=f"NIFTY|OPT|{EXP}|25800|PE", why=why)
    a._log(dict(ctx, now_s=NOW + 30), "rule_block", book=S.FILL, rule=None, key=f"NIFTY|OPT|{EXP}|25750|PE", why=why)
    a._log(dict(ctx, now_s=NOW + 31), "rule_block", book=S.FILL, rule=None, key=f"NIFTY|OPT|{EXP}|25750|PE", why=why)
    a._log(dict(ctx, now_s=NOW + 40), "occupied", book=S.ORB, rule=None, key=f"NIFTY|OPT|{EXP}|25800|PE", by=S.BRK, since="12:13:00")
    a._log(dict(ctx, now_s=NOW + 41), "occupied", book=S.ORB, rule=None, key=f"NIFTY|OPT|{EXP}|25800|PE", by=S.BRK, since="12:13:00")
    a._log(dict(ctx, now_s=NOW + 50), "pending", book=S.PULL, rule=None, key=f"NIFTY|OPT|{EXP}|25800|CE", by=S.LEAD)
    got = [(r["book"], r["strike"], r["why"]) for r in a.refused]
    assert got == [(S.FILL, "25800", why), (S.FILL, "25750", why),
                   (S.ORB, "25800", f"account already in a trade (via {S.BRK})"),
                   (S.PULL, "25800", f"account was buying another signal (of {S.LEAD})")]
    a._flush()
    rows = [json.loads(x) for x in open(tmp_path / f"conductor_{DAY}.jsonl", encoding="utf-8")]
    assert all("why" not in r for r in rows if r["event"] in ("occupied", "pending"))      # the log rows are as they were
    b = cond.live_conductor(DAY, ORDER, log_dir=d)                     # a restart reads the same four back
    assert [(r["book"], r["strike"], r["why"]) for r in b.refused] == got


def test_earlier_days_ranges_are_read_once_a_day(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(S, "prev_ranges", lambda folder, day: calls.append(1) or ([] if len(calls) == 1 else [100.0, 120.0]))
    env = S.LiveEnv.__new__(S.LiveEnv)
    env.folder, env.day = str(tmp_path), DAY
    assert env.prev_ranges() == [] and env.prev_ranges() == [100.0, 120.0]            # an empty read is tried again
    assert env.prev_ranges() == [100.0, 120.0] and len(calls) == 2                    # then kept for the day
