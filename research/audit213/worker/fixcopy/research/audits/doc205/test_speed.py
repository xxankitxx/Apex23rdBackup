"""Short fixture checks only. Run directly in a disposable Python interpreter."""
from collections import deque
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import os
import random
import sys
import tempfile
import time
import unittest

try:
    from . import speed
except ImportError:
    import speed


def test_guard():
    c = SimpleNamespace(PAPER_ONLY=True, REPLAY_FAST=True, DATA_DIR="scratch", ROOT="app")
    with patch.dict(os.environ, APEX_DATA="scratch", APEX_FAST="1", APEX_LAUNCH_MODE="batch"):
        speed._check_worker(c)
        for option, value in [("APEX_DATA", "other"), ("APEX_FAST", "0"), ("APEX_LAUNCH_MODE", "live")]:
            with patch.dict(os.environ, {option: value}), unittest.TestCase().assertRaises(RuntimeError):
                speed._check_worker(c)
        with patch.object(c, "PAPER_ONLY", False), unittest.TestCase().assertRaises(RuntimeError):
            speed._check_worker(c)
        with patch.object(c, "DATA_DIR", "app/data"), patch.dict(os.environ, APEX_DATA="app/data"):
            with unittest.TestCase().assertRaises(RuntimeError):
                speed._check_worker(c)


def test_hero_revisions():
    n = SimpleNamespace(reg_version=1, key={"contract": 9}, w0="expiry", atm=100)
    reads = []
    def native(q):
        reads.append(q.reg_version)
        return [(q.key["contract"], q.w0, q.atm)]
    fn = speed._hero_cache(native)
    fn(n).clear()
    assert fn(n) == [(9,"expiry",100)] and len(reads) == 1
    n.atm = 150
    assert fn(n) == [(9,"expiry",150)]
    n.w0 = "next"
    assert fn(n) == [(9,"next",150)]
    n.reg_version = 2
    n.key["contract"] = 13
    assert fn(n) == [(13,"next",150)]
    n.key = {"contract": 14}
    assert fn(n) == [(14,"next",150)]
    assert len(reads) == 5
    assert fn(SimpleNamespace()) == []


def _real_engine():
    # Execute only as __main__. Import and monkey patches never enter a live
    # interpreter or a project's pytest process.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from apex import engine_main as em, config as c
    from apex.engine import paper
    attrs = ("step","tick","run_books","_entry","compute_greeks","_start_day","end_day","_risk_step")
    originals = [getattr(em.Engine, k) for k in attrs]
    save = paper.save_books
    native = em.Engine._fwd_view
    manifest = speed.install()
    assert speed.install() == manifest
    assert originals == [getattr(em.Engine, k) for k in attrs]
    assert save is paper.save_books
    assert paper.save_books_async({}, "fixture") is True
    assert manifest["step"] == 0.1
    with unittest.TestCase().assertRaises(RuntimeError):
        em.Engine(None, None, "live")
    e = object.__new__(em.Engine)
    e._basis_med = 1.5
    e._fwd_t = 0.
    e._pb_view_f = {"ok": True}
    e._hist_cols = None
    e.fwd = 25200.25
    rng = random.Random(205)
    h = e.fspot_hist = deque()
    secs = c.SPOT_DC_S
    count = 0
    for i in range(2*secs+4):
        if i < secs or rng.random() > .35:
            h.append((float(i),rng.randrange(24800,25300)))
            e._fwd_t = float(i)
        while h and i-h[0][0] > secs+5:
            h.popleft()
        e._hist_cols = None
        for offset in (0.,.1,.5,.6,.9):
            now = float(i)+offset
            assert native(e,now) == e._fwd_view(now)
            count += 1
    h.clear()
    assert native(e, 0.) == e._fwd_view(0.)
    e._basis_med = None
    assert native(e, 100.) == e._fwd_view(100.)
    e._basis_med = 1.5
    e._fwd_t = float(secs)
    h.extend((float(i),rng.randrange(24900,25100)) for i in range(secs+1))
    def elapsed(call):
        t = time.perf_counter()
        for i in range(4000):
            call(e,secs+(i%10)/10)
        return time.perf_counter()-t
    print("Native/adapter forward-range timings only:", round(elapsed(native),4),
          round(elapsed(em.Engine._fwd_view),4), "seconds for 4,000 calls each")
    print("Checked", count, "native/optimized forward windows plus cold, stale, gap and cache cases")


if __name__ == "__main__":
    test_guard()
    test_hero_revisions()
    with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, APEX_DATA=folder, APEX_FAST="1",
                    OPENBLAS_NUM_THREADS="1", APEX_LAUNCH_MODE="batch"):
        _real_engine()
