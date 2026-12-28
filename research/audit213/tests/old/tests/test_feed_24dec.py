"""23 Dec, feed fixes for the 24 Dec session: the open, a long outage, a dead tape writer, silent stretches, a killed feed."""
import gzip
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from types import SimpleNamespace

import pytest

from apex import breadth_live as cash
from apex import config, feed_breeze as FB, feed_core as FC

DAY = "2026-12-24"


def _at(hms):
    return datetime.fromisoformat(f"{DAY}T{hms}+05:30").timestamp()


def _listen(monkeypatch, start, seconds):
    """Run the candle reader from wall time `start` with a healthy, silent connection. Returns (basket, ended early)."""
    clock = [_at(start)]
    end = clock[0] + seconds
    b = cash.Basket(DAY, {}, {"X": "4.1!1"}, {})
    stop = cash.threading.Event()

    def wait(delay):
        clock[0] += delay
        if clock[0] >= end or b.reader_stage[0] == "backoff":
            stop.set()
        return stop.is_set()
    stop.wait = wait

    class Client:
        connected = False

        def __init__(self, **kw):
            pass

        def on(self, *a):
            pass

        def emit(self, *a):
            pass

        def connect(self, *a, **kw):
            self.connected = True

        def disconnect(self):
            self.connected = False
    monkeypatch.setattr(cash, "time", SimpleNamespace(time=lambda: clock[0], monotonic=lambda: clock[0]))
    monkeypatch.setitem(sys.modules, "socketio", SimpleNamespace(Client=Client))
    monkeypatch.setitem(sys.modules, "truststore", SimpleNamespace(inject_into_ssl=lambda: None))
    monkeypatch.setattr(cash, "ordered", lambda c: None)
    cash.listen(b, {}, stop)
    return b, clock[0] < end


def test_a_connection_made_before_the_open_is_kept_at_0915(monkeypatch):
    b, early = _listen(monkeypatch, "08:15:30", 3600)               # up to 09:15:30
    assert not early and b.reader_health()["last_disconnect"]["reason"] == "Candle feed disconnected"


def test_a_connection_silent_after_the_open_is_still_replaced(monkeypatch):
    b, early = _listen(monkeypatch, "09:14:00", 300)
    assert early and b.reader_health()["last_disconnect"]["reason"] == "Candle feed silent"
    assert _at("09:15:35") < b.reader_health()["last_disconnect"]["at"] <= _at("09:15:39")


class Ctl:
    def __init__(self):
        self.d = {}

    def set(self, k, v):
        self.d[k] = v

    def c(self, k):
        return self.d.get(k, 0)


def _feed(monkeypatch):
    f = object.__new__(FB.BreezeFeed)
    f.t, f.breeze, f.subscribed, f.profile = Ctl(), None, set(), ""
    said = []
    monkeypatch.setattr(FB, "log", said.append)
    return f, said


def test_a_connection_restored_after_a_long_outage_gets_its_full_30_seconds(monkeypatch):
    f, _ = _feed(monkeypatch)
    f.last_msg = time.monotonic() - 100
    monkeypatch.setattr(FB, "drop_stream", lambda b: None)
    monkeypatch.setattr(FB, "connect_stream", lambda b: None)
    f.subscribe_all = lambda: True
    assert f.connect()
    assert time.monotonic() - f.last_msg < 30


def test_a_silence_that_ends_by_itself_is_logged_once(monkeypatch):
    f, said = _feed(monkeypatch)
    clock = SimpleNamespace(now=1000.0, monotonic=lambda: clock.now)
    monkeypatch.setattr(FB, "time", clock)
    f.last_msg = 1000.0
    for _ in range(43):                     # 10.75 s of silence, one look every 0.25 s
        clock.now += 0.25
        f._note_quiet(True)
    assert said == []
    f.last_msg = clock.now
    for _ in range(8):
        f._note_quiet(True)
    assert len(said) == 1 and "about 11 s" in said[0]
    clock.now += 60                         # after the close silence is normal
    f._note_quiet(False)
    assert len(said) == 1


@pytest.mark.parametrize("profile", ["", "two"])
def test_a_refused_login_names_the_command_and_not_the_token(monkeypatch, profile):
    f, said = _feed(monkeypatch)
    f.profile = profile

    class Broker:
        def __init__(self, api_key):
            pass

        def generate_session(self, **kw):
            raise Exception("Could not authenticate credentials. Please check your API key and session key")
    import requests
    monkeypatch.setattr(requests.Session, "request", requests.Session.request)
    monkeypatch.setitem(sys.modules, "breeze_connect", SimpleNamespace(BreezeConnect=Broker))
    monkeypatch.setattr(FB, "load_credentials", lambda p: dict(api_key="AAA1", api_secret="BBB2", session_token="CCC3"))
    with pytest.raises(FB.LoginRefused):
        f.login()
    text = " ".join(said)
    assert "py -3.13 run_apex.py session" + (" --profile two" if profile else "") in text
    assert not any(s in text for s in ("AAA1", "BBB2", "CCC3"))


def test_a_refused_login_leaves_its_own_state_and_a_fresh_start_clears_it(monkeypatch, tmp_path):
    seen, state = [], {"feed_state": 0}
    table = SimpleNamespace(c=lambda k: state[k], set=lambda k, v: state.__setitem__(k, v))

    class Feed:
        refuse = True

        def __init__(self, t, profile):
            seen.append(t.c("feed_state"))

        def run(self):
            if Feed.refuse:
                raise FB.LoginRefused("expired")
    monkeypatch.setattr(config, "LOG_DIR", str(tmp_path))
    monkeypatch.setattr(FB, "Table", lambda: table)
    monkeypatch.setattr(FB, "BreezeFeed", Feed)
    monkeypatch.setattr(FB, "install_trust", lambda: "test")
    monkeypatch.setattr(FB, "LOG", None)
    monkeypatch.setattr(sys, "argv", ["feed"])
    monkeypatch.setattr("signal.signal", lambda *a: None)
    with pytest.raises(SystemExit) as e:
        FB.main()
    assert e.value.code == FB.EXIT_LOGIN_REFUSED == 3 and state["feed_state"] == 8
    Feed.refuse = False                     # the owner saved a new token; the launcher starts the feed again
    FB.main()
    assert seen == [0, 0] and state["feed_state"] != 8
    from apex.engine.guard import LIVE_STATES
    assert 8 not in LIVE_STATES             # no entries and no sale on price while refused


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_a_dead_tape_writer_counts_losses_and_never_fills_the_memory(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "TICKS_DIR", str(tmp_path))
    real = FC.Recorder._line

    def line(self, f, k, t, d):
        if k == "p":
            raise OSError(28, "No space left on device")
        return real(self, f, k, t, d)
    monkeypatch.setattr(FC.Recorder, "_line", line)
    rec = FC.Recorder(DAY)
    for i in range(50):
        rec.put("p", i, ["x"])
    rec.th.join(5)
    assert not rec.th.is_alive()
    for i in range(50):
        rec.put("p", i, ["x"])
    assert rec.q.qsize() == 0 and rec.dropped >= 99                # the one packet being written is not counted


def test_a_killed_feed_leaves_a_tape_that_reads_up_to_the_last_second(tmp_path):
    code = ("import sys,time\nfrom apex import config,feed_core as F\nconfig.TICKS_DIR=sys.argv[1]\n"
            "r=F.Recorder('2026-12-24')\n"
            "for i in range(2000): r.put('p',time.time_ns(),['4.1!1',i])\n"
            "time.sleep(1.6)\nr.put('p',time.time_ns(),['4.1!1',2000])\ntime.sleep(1.6)\nprint('ready',flush=True)\ntime.sleep(60)\n")
    p = subprocess.Popen([sys.executable, "-B", "-c", code, str(tmp_path)], stdout=subprocess.PIPE, text=True,
                         env={**os.environ, "APEX_DATA": str(tmp_path)},
                         cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        assert p.stdout.readline().strip() == "ready"
    finally:
        p.kill()
        p.wait(10)
        p.stdout.close()
    got = []
    with pytest.raises(EOFError):                                  # no trailer: that is how a killed part ends
        with gzip.open(tmp_path / f"{DAY}.jsonl.gz", "rt", encoding="utf-8") as f:
            for text in f:
                got.append(json.loads(text))
    assert sum(r["k"] == "p" for r in got) == 2001
