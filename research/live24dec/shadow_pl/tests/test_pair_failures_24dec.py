"""24 Dec (docs/187): attempts to break the pair account and its shadows on the WHOLE engine, with the launcher's settings.

Every scenario runs in one private child process (run_apex.child_env("live"), its own data folder and port), each on a
fresh engine and a fresh paper folder. The child prints one line per scenario; each is its own test here. The signals
go through the engine's own path: the entry decision of a book is scripted (Desk.signal), everything after it
(request, first print, fill, account, journal, saved books) is the shipped code.
"""
import json
import os
import re
import subprocess
import sys
import traceback
from datetime import datetime
from pathlib import Path

import pytest

import run_apex
from tests.test174_host import launcher  # noqa: F401  (the launcher's loop with everything outside it replaced)

ROOT = Path(__file__).resolve().parents[1]
DAY, EXP = "2026-12-24", "2026-12-29"
FIVE = ("conductor", "conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")
PAIRS = ("conductor", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")
PULL, ORB = "apex_edge", "spot_orb45"
F0 = 25240.0
SCENARIOS = {}


def scenario(fn):
    SCENARIOS[fn.__name__] = fn
    return fn


# ── the desk: a whole engine on a private table, with a feed that can be broken ──────────────────────────────────────
class Desk:
    n = 0

    def __init__(self, day=DAY, at="10:00:00", exp=EXP, warm=True):
        from apex import config, engine_main
        from tests import test_wp2
        Desk.n += 1
        self.day, self.exp = day, exp
        config.PAPER_DIR = os.path.join(config.DATA_DIR, f"paper{Desk.n}")
        os.makedirs(config.PAPER_DIR)
        test_wp2.EXP = exp
        self.lines = []
        engine_main.log = lambda x, *a, **k: self.lines.append(str(x))
        self.depth, self.silent, self.gone, self.lift = "good", False, set(), 1.0
        self.entries, self.exits = {}, {}
        self.rig = r = test_wp2.Rig(f"brk{Desk.n}", day)
        r.now = datetime.fromisoformat(f"{day}T{at}").replace(tzinfo=config.IST).timestamp()
        write = r.write

        def feed(F):
            if self.silent:                                   # the clock runs, no quote arrives
                r.t.set("now_ns", int(r.now * 1e9))
                return
            write(F)
            rows = r.t.rows
            for i in r.opt.values():
                if self.lift != 1.0:                          # the option alone moves (volatility), not the index
                    px = float(rows["ltp"][i]) * self.lift
                    rows["ltp"][i], rows["bid"][i], rows["ask"][i] = px, px - .05, px + .05
                rows["ltt"][i] = r.now
                rows["recv_ns"][i] -= 5_000_000               # received 5 ms before the step, never on the step itself
                q = 0 if self.depth == "none" else 5000
                rows["bqty"][i] = rows["aqty"][i] = q
                rows["depth_ns"][i] = int((r.now - (60 if self.depth == "stale" else 0)) * 1e9)
                if self.depth == "zero_bid":
                    rows["bid"][i] = 0.0
                rows["apx"][i, 0], rows["bpx"][i, 0] = rows["ask"][i], rows["bid"][i]
                rows["aq"][i, 0] = q
                rows["bq"][i, 0] = 0 if self.depth == "zero_bid" else q
        r.write = feed
        self.wire(r.eng)
        if warm:
            r.step(F0, 40)                                    # over RESUME_S (2 s in the child): the start-up pause lifts
            assert not r.eng.guard.on and r.eng.atm is not None, r.eng.guard.reason

    @property
    def eng(self):
        return self.rig.eng

    def wire(self, eng):
        """scripted entry decisions and scripted source exits; a contract can be taken out of the chain."""
        rows = eng.option_rows
        eng.option_rows = lambda snap: [o for o in rows(snap) if o["key"] not in self.gone]

        def choice(b, ctx, gates):
            key = self.entries.pop(b.name, None)
            return (True, ctx["by_key"][key], "SCRIPTED " + b.name, "") if key else (False, None, "", "")
        eng._entry_choice = choice

    def key(self, rr="CE", strike=25200):
        return f"NIFTY|OPT|{self.exp}|{strike}|{rr}"

    def step(self, n=1, F=F0):
        self.rig.step(F, n)
        bad = {k: v for k, v in self.eng._err_t.items()}
        assert not bad, (bad, [x for x in self.lines if "faulted" in x])

    def signal(self, book, rr="CE"):
        self.entries[book] = self.key(rr)

    def leave(self, book, why="SCRIPTED exit"):
        self.exits[book] = why

    def buy(self, book=PULL, who=PAIRS):
        self.signal(book)
        self.step(12)
        for k in who:
            assert self.pos(k) and self.pos(k)["src"] == book, (k, self.eng.books[k].blocked, self.log(k)[-3:])

    def pos(self, k):
        return self.eng.books[k].pos

    def trades(self, k):
        return self.eng.books[k].trades

    def log(self, k, event=None):
        path = os.path.join(__import__("apex.config", fromlist=["x"]).PAPER_DIR, f"{k}_{self.day}.jsonl")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as fh:
            rows = [json.loads(x) for x in fh if x.strip()]
        return [r for r in rows if event is None or r["event"] == event]

    def kill(self, start=True):
        """the process dies: nothing more is saved. What the disk has is what the new engine gets."""
        from apex import engine_main
        from apex.engine import paper
        assert paper.save_flush()
        old = self.eng
        for obj in ("eplog", "watch", "ideas", "ledger", "missed"):
            close = getattr(getattr(old, obj, None), "close", None)
            if close:
                close()
        old._account_logs(False)
        self.entries, self.exits = {}, {}
        new = self.rig.eng = engine_main.Engine(self.rig.t, self.rig.blob, "sim")
        new.load_registry()
        self.wire(new)
        if start:
            self.step()
            assert new.guard.on
        return old

    def close(self):
        from apex.engine import paper
        paper.save_flush()
        try:
            self.eng._account_logs(False)
        finally:
            self.rig.close()


DESK = []


def desk(**kw):
    DESK.append(Desk(**kw))
    return DESK[-1]


KEEP = ("key", "t_in", "entry", "fill_entry", "fill_in", "qty", "lots", "buy_fee", "src", "exit_plan", "best_prem",
        "depth_buy", "live_buy", "funded", "trigger_t")


# ── killed and restarted ─────────────────────────────────────────────────────────────────────────────────────────────
@scenario
def killed_mid_trade_every_account_comes_back():
    d = desk()
    d.buy(who=FIVE)
    d.step(230, F0 + 1)                                     # past the 20-second save of a moved best price
    d.step(30, F0 + 1)
    old = d.kill()
    for k in FIVE:
        a, b = d.eng.books[k], old.books[k]
        assert a is not b and a.capital == b.capital and a.trades == [] and a.pos, k
        for f in KEEP:
            assert a.pos.get(f) == b.pos.get(f), (k, f, a.pos.get(f), b.pos.get(f))
    d.step(40, F0 + 1)
    assert not d.eng.guard.on and all(d.pos(k) for k in FIVE)
    d.leave(PULL)
    d.step(2, F0 + 1)
    for k in PAIRS:
        t = d.trades(k)
        assert d.pos(k) is None and len(t) == 1 and t[0]["reason"] == "SCRIPTED exit", (k, t)
        assert d.eng.books[k].capital == round(100000 + t[0]["net_rs"], 2) and t[0]["fill_out"] == "sweep"
        assert len(d.log(k, "entry")) == 1 and len(d.log(k, "exit")) == 1


@scenario
def killed_with_losses_p4_keeps_its_count():
    d = desk()
    for _ in range(2):
        d.buy()
        d.lift *= .97
        d.step(2)
        d.leave(PULL)
        d.step(2)
    assert [t["pnl_rs"] < 0 for t in d.trades("conductor_p4")] == [True, True]
    money = {k: d.eng.books[k].capital for k in FIVE}
    d.kill()
    assert {k: d.eng.books[k].capital for k in FIVE} == money and len(d.trades("conductor_p4")) == 2
    d.step(40)
    d.signal(PULL)
    d.step(12)
    assert d.pos("conductor") and d.pos("conductor_p4") is None
    assert "has lost 2" in d.log("conductor_p4", "rule_block")[-1]["why"]


@scenario
def killed_seconds_after_the_floor_armed():
    """the best price that armed conductor_pf's floor must be on disk at once, not at the next 20-second save."""
    d = desk()
    d.buy()
    d.lift = 1.12
    d.step(10)
    best = d.pos("conductor_pf")["best_prem"]
    assert best >= 1.10 * d.pos("conductor_pf")["entry"]
    d.lift = 1.05
    d.step(5)
    d.kill()
    assert d.pos("conductor_pf")["best_prem"] == best, (d.pos("conductor_pf")["best_prem"], best)
    d.step(40)
    d.lift = 1.02
    d.step(3)
    assert d.pos("conductor_pf") is None and d.trades("conductor_pf")[0]["reason"].startswith("FLOOR")
    assert d.pos("conductor") is not None


@scenario
def killed_between_signal_and_fill():
    d = desk()
    d.signal(PULL)
    d.step(1)
    assert all(d.eng.books[k].ctl.get("owner") for k in PAIRS) and not any(d.pos(k) for k in FIVE)
    d.kill()
    d.step(1)
    for k in PAIRS:
        assert d.pos(k) is None and not d.eng.books[k].ctl.get("owner"), k
        assert "restarted without" in d.log(k, "release")[-1]["why"]
        assert d.eng.books[k].capital == 100000
    d.step(40)
    d.buy()                                                  # the next signal is taken as normal


# ── the source book and the account out of step ──────────────────────────────────────────────────────────────────────
@scenario
def source_entry_lapses_while_the_account_waits():
    d = desk()
    d.signal(PULL)
    d.step(1)
    d.gone.add(d.key())                                      # the contract is never seen again
    d.step(40)
    for k in PAIRS:
        assert d.pos(k) is None and not d.eng.books[k].ctl.get("owner")
        assert "entry lapsed" in d.log(k, "release")[-1]["why"]
    d.gone.clear()
    d.buy(ORB)


@scenario
def source_filled_and_left_before_the_account_looked():
    """the account's step is lost for a few steps; its source fills and leaves meanwhile. No phantom position."""
    d = desk()
    d.signal(PULL)
    d.step(1)
    steps = {k: (d.eng.conductor if k == "conductor" else d.eng.shadow_conductors[k]) for k in PAIRS}
    for c in steps.values():
        c.step = lambda *a: None
    d.step(10)
    d.leave(PULL)
    d.step(2)
    assert d.trades(PULL) and d.pos(PULL) is None
    for c in steps.values():
        del c.step
    d.step(2)
    for k in PAIRS:
        assert d.pos(k) is None and not d.trades(k) and not d.eng.books[k].ctl.get("owner")
        assert d.log(k, "release")
    d.buy(ORB)


@scenario
def the_other_book_signals_on_the_step_of_an_exit():
    d = desk()
    d.buy()
    d.leave(PULL)
    d.signal(ORB, "PE")
    d.step(1)
    for k in PAIRS:
        assert d.pos(k) is None and len(d.trades(k)) == 1 and d.eng.books[k].ctl["owner"]["book"] == ORB, k
    d.step(12)
    for k in PAIRS:
        p = d.pos(k)
        assert p["src"] == ORB and p["rr"] == "PE", k
        assert p["qty"] * p["fill_entry"] + p["buy_fee"] <= d.eng.books[k].capital + 1e-6


@scenario
def both_books_on_one_step_and_on_the_next():
    d = desk()
    d.signal(PULL)
    d.signal(ORB, "PE")
    d.step(12)
    for k in PAIRS:
        assert d.pos(k)["src"] == PULL and d.log(k, "lost_priority")[-1]["book"] == ORB, k
    d.leave(PULL)
    d.leave(ORB)
    d.step(5)
    d.signal(ORB, "PE")                                      # one step apart: the first one keeps the account
    d.step(1)
    d.signal(PULL)
    d.step(12)
    for k in PAIRS:
        assert d.pos(k)["src"] == ORB and (d.log(k, "occupied") + d.log(k, "pending"))[-1]["book"] == PULL, k
        assert len(d.trades(k)) == 1


# ── damaged files at the start ───────────────────────────────────────────────────────────────────────────────────────
@scenario
def half_written_books_file():
    from apex import config, engine_main
    from apex.engine import paper
    d = desk()
    d.buy()
    assert paper.save_flush()
    path = os.path.join(config.PAPER_DIR, f"{DAY}.json")
    whole = Path(path).read_bytes()
    d.kill(start=False)
    Path(path).write_bytes(whole[:len(whole) // 2])
    d.rig.now += .1
    d.rig.write(F0)
    assert d.eng.tick_nopublish() is False                   # said, and nothing trades
    assert any("ENGINE NOT RUNNING" in x or "Cannot read" in x for x in d.lines)
    assert d.eng.books == {} and Path(path).read_bytes() == whole[:len(whole) // 2]      # the evidence stays
    Path(path).write_bytes(whole)                            # the owner restores the file: the next retry starts
    engine_main.START_RETRY_S, d.eng._start_fail = 0.0, None
    d.step(2)
    assert all(d.pos(k) and d.pos(k)["key"] == d.key() for k in PAIRS)


@scenario
def torn_journal_line_then_a_restart():
    from apex import config
    d = desk()
    d.buy()
    d.kill(start=False)
    for k in FIVE:
        with open(os.path.join(config.PAPER_DIR, f"{k}_{DAY}.jsonl"), "a", encoding="utf-8") as fh:
            fh.write('{"t": 1.0, "time": "10:00:')
    d.step(40)
    d.leave(PULL)
    d.step(2)
    for k in PAIRS:
        raw = Path(config.PAPER_DIR, f"{k}_{DAY}.jsonl").read_text("utf8").splitlines()
        bad = [x for x in raw if x.strip() and not x.endswith("}")]
        assert bad == ['{"t": 1.0, "time": "10:00:'], (k, bad)            # only the torn line itself is lost
        assert sum('"event": "exit"' in x and _loads(x) for x in raw) == 1


def _loads(x):
    try:
        return bool(json.loads(x))
    except ValueError:
        return False


@scenario
def killed_before_the_first_save_with_a_torn_journal():
    """08:16: nothing traded, no books file yet, the last journal line cut. The engine must start."""
    from apex import config
    from apex.engine import summit_readiness as ready
    d = desk(warm=False)
    path = Path(config.PAPER_DIR, f"conductor_{DAY}.jsonl")
    flat = '{"t": 1.0, "time": "08:16:00", "event": "flat", "why": "flat: data blackout"}\n'
    path.write_text(flat + flat[:60], "utf8")
    ready.check_restored(DAY, None)
    path.write_text(flat[:60] + "\n" + flat, "utf8")         # the first restart ended the cut line; the second one starts too
    ready.check_restored(DAY, None)
    entry = '{"t": 1.0, "time": "10:00:00", "event": "entry", "book": "apex_edge"}\n'
    # refused: cut before the event is named, a trade glued to a cut line, a trade cut inside its own name, a cut trade
    for text in (flat + flat[:20], flat[:60] + entry, flat + entry[:45], flat + '{"t": 1.0, "time": "10:00:00", "event": "entry", "bo'):
        path.write_text(text, "utf8")
        try:
            ready.check_restored(DAY, None)
        except ValueError:
            continue
        raise AssertionError("passed: " + text[-60:])


@scenario
def damaged_learning_state():
    from apex import config
    from apex.engine import learning
    state = Path(learning.STATE)
    good = state.read_bytes()
    config.PAPER_DIR = os.path.join(config.DATA_DIR, "paper_none")       # a first start: nothing saved
    try:
        for text in ('{"champion": "cond', "", None):
            for f in state.parent.glob("state.json*"):
                f.unlink()
            if text is not None:
                state.write_text(text, "utf8")
            run_apex.summit_preflight(DAY)                   # the launcher's own check does not stop the start
            assert (state.read_text("utf8") if state.exists() else None) == text      # and touches nothing
            d = desk(warm=False)
            d.step(2)
            assert d.eng.champion == "conductor" and d.eng.conductor.policy == "pair"
            assert config.CHAMPION_OWNER[0] == "conductor"
            DESK.pop().close()
    finally:
        state.write_bytes(good)


# ── the feed ─────────────────────────────────────────────────────────────────────────────────────────────────────────
@scenario
def feed_gap_while_holding():
    d = desk()
    d.buy()
    held = {k: (d.pos(k)["t_in"], d.pos(k)["qty"]) for k in PAIRS}
    d.silent = True
    d.step(120)
    assert d.eng.guard.on and all(d.pos(k) for k in PAIRS)
    d.signal(ORB)
    d.silent = False
    d.step(5)
    d.step(40)
    assert not d.eng.guard.on and {k: (d.pos(k)["t_in"], d.pos(k)["qty"]) for k in PAIRS} == held
    d.leave(PULL)
    d.step(2)
    assert all(d.pos(k) is None and d.trades(k)[0]["fill_out"] == "sweep" for k in PAIRS)


@scenario
def signal_waiting_when_the_feed_stops():
    d = desk()
    d.signal(PULL)
    d.step(1)
    d.silent = True
    d.step(60)
    assert all(d.pos(k) is None and not d.eng.books[k].ctl.get("owner") for k in PAIRS)
    d.silent = False
    d.step(45)
    d.buy()


@scenario
def no_or_old_depth_at_entry_and_exit():
    for depth in ("none", "stale"):
        d = desk()
        d.depth = depth
        d.buy()
        for k in PAIRS:
            p = d.pos(k)
            assert p["fill_in"] == "touch" and p["fill_in_why"] and p["fill_entry"] > p["entry"], (k, p["fill_in"])
            assert p["qty"] * p["fill_entry"] + p["buy_fee"] <= 100000 + 1e-6
        d.leave(PULL)
        d.step(2)
        for k in PAIRS:
            t = d.trades(k)[0]
            assert t["fill_out"] == "touch" and t["fill_exit"] < t["exit"] and not t["unpriced"], (k, t["fill_out"])
            assert d.eng.books[k].capital == round(100000 + t["net_rs"], 2)
        DESK.pop().close()


@scenario
def zero_bid_at_the_exit():
    d = desk()
    d.buy()
    d.depth = "zero_bid"
    d.step(3)
    d.leave(PULL)
    d.step(2)
    for k in PAIRS:
        t = d.trades(k)[0]
        assert d.pos(k) is None and t["fill_out"] == "ltp" and t["unpriced"] and t["fill_out_why"], (k, t["fill_out"])
        assert d.eng.books[k].capital > 0


@scenario
def contract_missing_from_the_chain():
    d = desk()
    d.buy()
    d.gone.add(d.key())
    d.rig.now += 65                                          # over a minute: the path line has no quote either
    d.step(60)
    assert all(d.pos(k) for k in PAIRS)
    d.leave(PULL)
    d.step(2)
    for k in PAIRS:
        t = d.trades(k)[0]
        assert d.pos(k) is None and t["unpriced"] and t["fill_out_why"], k
        assert abs(t["fill_exit"] - t["entry"]) < 1.0


# ── the clock ────────────────────────────────────────────────────────────────────────────────────────────────────────
@scenario
def the_15_00_flatten():
    d = desk(at="14:59:30")
    d.buy(ORB)
    d.step(400)
    for k in PAIRS:
        t = d.trades(k)
        assert d.pos(k) is None and len(t) == 1 and t[0]["reason"] == "TIME (15:00 book flatten)", (k, t)
        assert d.log(k, "exit")[0]["best_prem"] == round(t[0]["best_prem"], 2) > 0, k
        assert t[0]["time_out"].startswith("15:00:0"), t[0]["time_out"]


@scenario
def restart_after_15_00_with_a_trade_still_open():
    """dead from before 15:00 to 15:20: the restored trade leaves at the first live quotes, on every account."""
    d = desk(at="14:58:00")
    d.buy()
    d.kill(start=False)
    d.rig.now += 1320
    d.step(3)
    assert all(d.pos(k) is None and d.trades(k)[0]["reason"].startswith("TIME") for k in PAIRS)


@scenario
def the_15_25_rule_on_an_expiry_day():
    d = desk(day="2026-12-29", exp="2026-12-29", at="15:24:45")
    d.signal(PULL)
    d.eng.books[PULL].p.update(pb_flatten=None)              # a book with no clock of its own: the market's rule is left
    from apex import config
    config.ZERO_DTE_FLATTEN, was = (15, 59), config.ZERO_DTE_FLATTEN
    try:
        d.step(12)
        assert all(d.pos(k) for k in ("conductor", "conductor_pf", "conductor_pp"))
        d.step(160)
    finally:
        config.ZERO_DTE_FLATTEN = was
    for k in ("conductor", "conductor_pf", "conductor_pp"):
        t = d.trades(k)[0]
        assert d.pos(k) is None and t["reason"] == "TIME (15:25 flatten)" and t["time_out"].startswith("15:25:0")


@scenario
def the_15_40_flatten():
    d = desk(at="15:29:00")
    d.eng.books[PULL].p.update(pb_flatten=None, max_hold_s=0)
    d.buy()
    d.kill(start=False)                                      # the saved parameters are the shipped ones: patched again
    d.step(1)
    d.eng.books[PULL].p.update(pb_flatten=None, max_hold_s=0)
    d.rig.now += 645
    d.step(200)
    for k in PAIRS:
        t = d.trades(k)[0]
        assert d.pos(k) is None and t["reason"] == "TIME (15:40 flatten)" and t["time_out"].startswith("15:40:0"), t["reason"]


# ── money and disk ───────────────────────────────────────────────────────────────────────────────────────────────────
@scenario
def too_poor_for_one_lot():
    d = desk()
    for k in PAIRS:
        d.eng.books[k].capital = 900.0
    d.signal(PULL)
    d.step(12)
    assert d.pos(PULL)
    for k in PAIRS:
        assert d.pos(k) is None and not d.eng.books[k].ctl.get("owner") and d.eng.books[k].capital == 900.0
        assert "unaffordable" in d.log(k, "unaffordable")[-1]["why"]
    d.leave(PULL)
    d.step(5)
    assert not any(d.trades(k) for k in PAIRS)


@scenario
def journal_cannot_be_written():
    from apex import config
    from apex.engine import conductor
    import builtins
    d = desk()
    refuse = {"on": True}

    def broken(path, mode="r", *a, **k):
        if refuse["on"] and "a" in mode and os.path.basename(str(path)).startswith("conductor"):
            raise PermissionError(13, "locked", str(path))
        return builtins.open(path, mode, *a, **k)
    conductor.open = broken
    try:
        d.buy()
        d.leave(PULL)
        d.step(2)
        assert all(len(d.trades(k)) == 1 for k in PAIRS) and not d.log("conductor", "exit")
        refuse["on"] = False
        d.step(2)
        for k in PAIRS:
            assert [len(d.log(k, e)) for e in ("owner", "entry", "exit")] == [1, 1, 1], k
    finally:
        del conductor.open
    # the live engine keeps the file open: a write that fails half-way is taken back and written once
    c = d.eng.conductor
    c.keep_log_open(True)
    c._log({"now_s": 1.0}, "probe", n=1)
    real = c._log_handle

    class Bad:
        closed, name = False, real.name

        def fileno(self):
            return real.fileno()

        def write(self, text):
            real.write(text)

        def flush(self):
            raise OSError(28, "No space left on device")

        def close(self):
            real.close()
    c._log_handle = Bad()
    c._log({"now_s": 2.0}, "probe", n=2)
    c._log({"now_s": 3.0}, "probe", n=3)
    c.keep_log_open(False)
    assert [r["n"] for r in d.log("conductor", "probe")] == [1, 2, 3], d.log("conductor", "probe")
    assert config.PAPER_DIR


@scenario
def books_file_cannot_be_written():
    from apex.engine import paper
    d = desk()
    real = paper._replace_retry

    def locked(*a, **k):
        raise PermissionError(13, "locked")
    paper._replace_retry = locked
    try:
        d.buy()
        d.step(20)
    finally:
        paper._replace_retry = real
    assert all(d.pos(k) for k in PAIRS)
    d.leave(PULL)
    d.step(3)
    d.kill()
    assert all(len(d.trades(k)) == 1 and d.pos(k) is None for k in PAIRS)


# ── the parent: one child, one line a scenario ───────────────────────────────────────────────────────────────────────
def child(names):
    from tests import test_pair_engine_24dec as T
    T._live_setup()
    from apex import config
    from apex.engine import learning, paper
    # the shipped learning loader (the other suite pins it): these scenarios damage the file it reads
    import importlib
    learning = importlib.reload(learning)
    config.CHAMPION_OWNER = ("conductor", "2026-11-09") if config.CHAMPION_OWNER[0] != "conductor" else config.CHAMPION_OWNER
    check = paper.check_exit
    from apex.engine import guard
    guard.RESUME_S = 2.0                                     # the pause after a gap, shortened: 20 s of steps a time is slow

    def scripted(b, ctx):
        why = DESK[-1].exits.pop(b.name, None) if DESK and b.pos else None
        if why:
            o = ctx["by_key"].get(b.pos["key"])
            return paper.close_trade(b, ctx, float(o["ltp"]) if o else b.pos.get("last", b.pos["entry"]), why, o)
        return check(b, ctx)
    paper.check_exit = scripted
    for name in names or SCENARIOS:
        try:
            SCENARIOS[name]()
            print(f"@@{name}@@OK")
        except Exception:
            print(f"@@{name}@@{traceback.format_exc()}")
        finally:
            while DESK:
                try:
                    DESK.pop().close()
                except Exception:
                    traceback.print_exc()
            sys.stdout.flush()


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("pairbreak")
    saved = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("APEX_")}
    try:
        env = run_apex.child_env("live", str(tmp))
    finally:
        os.environ.update(saved)
    env.update(APEX_RESEARCH=str(tmp / "research"), APEX_PORT="32983", PYTHONUTF8="1")
    run = subprocess.run([sys.executable, "-B", "-m", "tests.test_pair_failures_24dec"], cwd=ROOT, env=env,
                         capture_output=True, text=True, encoding="utf-8", timeout=1800)
    out = dict(re.findall(r"^@@(\w+)@@(.*?)(?=^@@|\Z)", run.stdout, re.S | re.M))
    return out, run.stderr[-3000:]


@pytest.mark.parametrize("name", list(SCENARIOS))
def test_scenario(results, name):
    out, err = results
    assert out.get(name, "").split("\n")[0].strip() == "OK", out.get(name, "did not run") + err


# ── the calendar and the offline twin ────────────────────────────────────────────────────────────────────────────────
def test_24_dec_before_the_holiday():
    from datetime import date, timedelta
    from apex import config
    now = datetime(2026, 12, 24, 8, 15, tzinfo=config.IST)
    assert config.is_trading_day(now.date()) and not config.is_trading_day(date(2026, 12, 25))
    nxt = now.date() + timedelta(days=1)
    while not config.is_trading_day(nxt):
        nxt += timedelta(days=1)
    assert nxt == date(2026, 12, 28)
    assert config.weekly_expiries(now, 2) == [date(2026, 12, 29), date(2027, 1, 5)]
    assert config.monthly_expiry(now) == date(2026, 12, 29)
    assert config.flatten_at(now) == (15, 40) and config.flatten_at(now, expiring=True) == (15, 25)
    assert config.last_entry(now) == (15, 30) and not config.validate()
    assert run_apex.calendar_warning(config, now) == ""              # 2027 is covered since NSE's list of 22 Dec


def test_a_torn_line_and_a_locked_file_together_lose_no_row(tmp_path, monkeypatch):
    import builtins
    from apex.engine import conductor
    path = tmp_path / f"conductor_{DAY}.jsonl"
    path.write_bytes(b'{"event": "flat"}\n{"event": "fl')
    c = conductor.live_conductor(DAY, list(__import__("apex.config", fromlist=["x"]).VARIANTS), log_dir=str(tmp_path))
    locked = [True]

    def opened(name, mode="r", *a, **k):
        if locked[0] and mode == "a":
            raise PermissionError(13, "locked", str(name))
        return builtins.open(name, mode, *a, **k)
    monkeypatch.setattr(conductor, "open", opened, raising=False)
    c._log({"now_s": 1.0}, "probe", n=1)
    locked[0] = False
    c._log({"now_s": 2.0}, "probe", n=2)
    lines = path.read_text("utf8").splitlines()
    assert lines[1] == '{"event": "fl' and [json.loads(x)["n"] for x in lines[2:]] == [1, 2]


def test_2027_calendar_and_its_expiry_shifts():
    from datetime import date, timedelta
    from apex import config
    shut = sorted(h for h in config.NSE_HOLIDAYS if h.startswith("2027"))
    assert shut == ["2027-01-26", "2027-03-10", "2027-03-22", "2027-03-26", "2027-04-14", "2027-04-15", "2027-04-19",
                    "2027-05-17", "2027-06-16", "2027-10-29"]
    assert all(date.fromisoformat(h).weekday() < 5 for h in shut)
    seen, d = [], date(2026, 12, 31)
    while d < date(2027, 12, 20):
        now = datetime(d.year, d.month, d.day, 8, 0, tzinfo=config.IST)
        a, b = config.weekly_expiries(now, 2)
        assert d <= a < b and config.is_trading_day(a) and config.is_trading_day(b)
        assert config.holiday_coverage_gaps(now) == []
        seen.append(a)
        d += timedelta(days=1)
    # every weekly expiry of the year is a Tuesday but one: 26 Jan is shut, that week's contract ends on Monday 25 Jan
    assert {e for e in seen if e.weekday() != 1} == {date(2027, 1, 25)}
    assert config.monthly_expiry(datetime(2027, 1, 4, 10, tzinfo=config.IST)) == date(2027, 1, 25)
    assert config.weekly_expiries(datetime(2027, 1, 25, 15, 31, tzinfo=config.IST), 1) == [date(2027, 2, 2)]
    late = datetime(2027, 12, 29, 10, tzinfo=config.IST)             # next year's list is asked for again in time
    assert config.holiday_coverage_gaps(late) == [2028] and "2028" in run_apex.calendar_warning(config, late)


def test_offline_twin_follows_the_live_account_by_day():
    from apex.conductor import account_sim
    from apex.engine import conductor
    assert account_sim.live_policy("2026-12-23") is None and account_sim.live_policy(DAY) == "pair"
    t0 = datetime(2026, 12, 24, 10, tzinfo=__import__("apex.config", fromlist=["x"]).IST).timestamp()

    def books(shift):
        def trade(t, px):
            return dict(key=f"NIFTY|OPT|{EXP}|25200|CE", strike=25200, rr="CE", expiry=EXP, trigger_t=t0 + t + shift,
                        t_in=t0 + t + shift, t_out=t0 + t + 60 + shift, entry=100.0, exit=px, ret_pct=px - 100.0,
                        signal_trig={"z": -2.0}, weather_trig={"delta": .5}, why="x", reason="y")
        return {PULL: {"trades": [trade(0, 90.0), trade(300, 120.0)]}, ORB: {"trades": [trade(300, 80.0)]}}
    pool = conductor.load_pool()
    days = {"2026-12-23": books(-86400), DAY: books(0)}
    res = account_sim.simulate(days, pool)
    assert [t["src"] for t in res[DAY]["trades"]] == [PULL, PULL] and res[DAY]["counts"]["lost_priority"] == 1
    assert res[DAY] == account_sim.simulate(days, pool, policy="pair")[DAY]
    old = account_sim.simulate(days, pool)["2026-12-23"]             # the day before: as it was, the knife is refused
    assert old["counts"]["rule_block"] > 0 and not any(t["src"] == PULL for t in old["trades"])
    assert account_sim.simulate({DAY: days[DAY]}, pool, policy="regime")[DAY]["counts"]["rule_block"] > 0


def test_the_launcher_reads_a_damaged_learning_file_without_touching_it(tmp_path, monkeypatch, capsys):
    from apex import config
    from apex.engine import learning
    monkeypatch.setattr(learning, "STATE", str(tmp_path / "state.json"))
    monkeypatch.setattr(config, "CHAMPION_OWNER", ("conductor", "2026-11-09"))
    assert run_apex.saved_champion(config, learning) == "conductor" and "[WARN]" in capsys.readouterr().out
    for text, want in (('{"champion": "c2', "conductor"), ("[]", "conductor"), ('{"champion": "c20_9x"}', "c20_9x")):
        (tmp_path / "state.json").write_text(text, "utf8")
        assert run_apex.saved_champion(config, learning) == want
        assert (tmp_path / "state.json").read_text("utf8") == text


@pytest.mark.parametrize("mode, answer, line", [("live", True, "standby is blocked"), ("live", False, "refused the keep-awake"),
                                                ("live", None, None), ("sim", True, None)])
def test_the_launcher_keeps_the_laptop_awake_in_live_only(launcher, monkeypatch, capsys, mode, answer, line):  # noqa: F811
    from apex import awake
    calls = []

    def hold():
        calls.append("hold")
        if answer is None:
            raise RuntimeError("no")
        return answer
    monkeypatch.setattr(awake, "hold", hold)
    monkeypatch.setattr(awake, "release", lambda: calls.append("release"))
    launcher(mode)
    assert calls == (["hold", "release"] if mode == "live" else [])
    out = capsys.readouterr().out
    assert (line in out) if line else ("standby" not in out and "keep-awake" not in out)


if __name__ == "__main__":
    child(sys.argv[1:])
