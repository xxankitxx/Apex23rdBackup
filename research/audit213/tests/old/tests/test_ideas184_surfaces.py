"""docs/184 second pass (183 C-02): the four smaller surfaces that still showed the rule-price result for an account
trade: the voice card's day line, the commentary review, the agreement panel's closed line and the Lab what-if note.
Engine-built rows from the docs/183 worked example (975 units, rule price +5,850, account -1,576.25); the page code is
run by tests/ideas184_surfaces.cjs on the same rows. Display only: legacy keys must be untouched."""
import json
import subprocess
from pathlib import Path

import pytest

from apex.engine import agree, commentary, voice

from tests.test_ideas184_accounts import _round_trip
from tests.test_truefill_23dec import BEFORE

ROOT = Path(__file__).resolve().parents[1]


def test_voice_day_keeps_rule_figures_and_adds_the_account_result():
    cb, _, _, t = _round_trip()
    d = voice.Voice._day(cb) if hasattr(voice, "Voice") else None
    assert d is not None
    assert (d["trades"], d["won"], d["pnl_rs"]) == (1, 1, 5850)             # legacy keys exactly as before
    assert (d["net_trades"], d["won_net"], d["lost_net"]) == (1, 0, 1)
    assert d["net_rs"] == pytest.approx(-1576.25, abs=.005) and d["estimated"] is False
    json.dumps(d, allow_nan=False)


def test_voice_day_on_an_older_session_is_unchanged():
    cb, _, _, t = _round_trip(day=BEFORE)
    assert not t.get("true_fill")
    d = voice.Voice._day(cb)
    assert set(d) == {"trades", "won", "pnl_rs"}


def test_review_sentence_names_the_account_loss_beside_the_rule_gain():
    _, _, _, t = _round_trip()
    s = commentary.review_of(t, None)
    assert "closed +6 %" in s and "at rule prices" in s and "the account lost" in s and "1,576" in s
    old = commentary.review_of(_round_trip(day=BEFORE)[3], None)
    assert "rule prices" not in old and "account" not in old
    gone = dict(t, net_rs=None)
    assert "not known" in commentary.review_of(gone, None)


def test_agreement_row_and_review_card_carry_net_fields():
    src = Path(agree.__file__).read_text(encoding="utf-8")
    assert 'net_rs=closed.get("net_rs"), true_fill=bool(closed.get("true_fill"))' in src
    src = Path(commentary.__file__).read_text(encoding="utf-8")
    assert 'net_rs=t.get("net_rs"), true_fill=bool(t.get("true_fill"))' in src


def test_page_code_on_engine_rows():
    cb, _, held, t = _round_trip()
    old = _round_trip(day=BEFORE)
    rows = {"new": {"day": voice.Voice._day(cb), "trade": t, "held": held},
            "old": {"day": voice.Voice._day(old[0]), "trade": old[3], "held": old[2]}}
    r = subprocess.run(["node", str(ROOT / "tests" / "ideas184_surfaces.cjs"), "--stdin"], input=json.dumps(rows, default=float),
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "PASS" in r.stdout


# ── every way an account trade can end, and a restart, through the publisher and the real page ─────────────────────
def _ended(reason, prep=None, exit_px=103., after=None, reload=False):
    """One account trade closed by the engine's own close_trade under `reason`; `prep(pos)` marks the open position
    the way that exit path does before it closes, `after(closed)` the way it does afterwards. reload=True puts the
    book through its saved form (to_json -> JSON -> from_json), which is what a restart reads back."""
    import copy
    from apex.engine import conductor, paper, summit
    from tests.test_ideas184_accounts import _published
    from tests.test_truefill_23dec import DAY, KEY, _account, _market
    ctx, q, pos = _market(DAY)
    policy, _ = _account(DAY)
    cb = paper.Book(conductor.BOOK, {}, DAY)
    policy._open(cb, pos, ctx, dict(book=summit.FILL, t=100., key=KEY))
    ctx["by_key"] = {KEY: q}
    ctx["now_s"] = 160.
    q.update(ltp=exit_px)
    ctx["entry_snap"].update(depth_ns=[159900000000], recv_ns=[159900000000])
    if prep:
        prep(cb.pos)
    t = paper.close_trade(cb, ctx, exit_px, reason, q)
    if after:
        after(t)
    if reload:
        saved = json.loads(json.dumps(cb.to_json()))
        cb = paper.Book.from_json(saved)
        t = cb.trades[-1]
    out = _published(cb, policy)
    return cb, t, out


PATHS = [
    ("the source book's own exit, copied", "FWD_TRAIL · copied from spot_pb45", None, None, 103.),
    ("premium plan exit", "PLAN take-profit", lambda p: p.update(exit_plan="premium", exit_trigger_t=158.), None, 103.),
    ("structure plan exit", "PLAN structure stop", lambda p: p.update(exit_plan="structure", exit_trigger_t=158.), None, 96.),
    ("Pressure exit, already priced through the bids", "PRESSURE", lambda p: p.update(exit_basis="visible_bid_vwap", exit_trigger_t=159.),
     None, 98.83),
    ("late take, already priced through the bids", "LATE TAKE", lambda p: p.update(exit_basis="visible_bid_vwap"), None, 98.83),
    ("take-over by another book", "TAKEOVER by spot_orb45", None, lambda t: t.update(takeover="spot_orb45"), 103.),
    ("end-of-day flatten", "EOD flatten", None, None, 101.),
]


@pytest.mark.parametrize("name,reason,prep,after,px", PATHS, ids=[p[0] for p in PATHS])
@pytest.mark.parametrize("reload", [False, True], ids=["running", "after a restart"])
def test_every_exit_path_and_a_restart_tell_one_story(name, reason, prep, after, px, reload, tmp_path, monkeypatch):
    import os
    from apex import config
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)          # as the live launcher runs: four accounts
    import shutil
    import subprocess
    cb, t, out = _ended(reason, prep, px, after, reload)
    a = out["book"]["acct"]
    assert t["true_fill"] is True and t["net_rs"] is not None
    # the cash: one true-fill close, counted by the sign of what moved the capital, and it reconciles
    assert (a["trades"], a["wins"], a["losses"]) == (1, int(t["net_rs"] > 0), int(t["net_rs"] < 0))
    assert a["net_rs"] == pytest.approx(t["net_rs"], abs=.005) and a["reconciled"] is True
    assert cb.capital == pytest.approx(100000. + t["net_rs"], abs=.005)
    assert out["row"]["acct"] == a and out["trades"][0]["net_rs"] == t["net_rs"]
    assert out["trades"][0]["reason"] == reason
    # the page: colour and count follow the account, whatever the rule points say
    lost = t["net_rs"] < 0
    won = "1 won" if not lost else "0 won \u00b7 1 lost"
    out.update(name=name, expect={"receipt": ['<b class="rs %s" title="' % ("down" if lost else "up")],     # 25 Dec: the exact figure is the tooltip
                                  "summary": ["1 trade \u00b7 " + won],
                                  # 23 Dec: the account card puts the losing count first (owner's rule for every count)
                                  "card": ["1 closed \u00b7 " + ("1 lost \u00b7 0 won" if lost else "0 lost \u00b7 1 won")]})
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    path = tmp_path / "cases.json"
    path.write_text(json.dumps([out]), encoding="utf-8")
    run = subprocess.run([node, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ideas184_accounts.cjs"),
                          "--cases", str(path)], capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-4000:]


def test_exit_paths_cover_a_charge_made_loss_and_a_real_gain(monkeypatch):
    """Guard on the table above: it must contain a trade the rule prices call a win and the account a loss, and
    at least one the account really wins or loses on both, or the colour assertions prove nothing."""
    from apex import config
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    seen = set()
    for name, reason, prep, after, px in PATHS:
        _, t, _ = _ended(reason, prep, px, after)
        seen.add((t["pnl_rs"] > 0, t["net_rs"] > 0))
    assert (True, False) in seen and len(seen) >= 2, seen
