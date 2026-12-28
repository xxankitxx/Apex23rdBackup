"""Run the isolated checks in a fresh interpreter. No feed or engine ticks."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch


def _registry(engine):
    """Load only local symbol definitions into the otherwise empty check."""
    from apex import config
    from apex.feed_core import Registry

    path = Path(config.ROOT) / "data" / "instruments.json"
    meta = json.loads(path.read_bytes())
    for item in meta["items"]:
        item.pop("token", None)
        item.pop("depth_token", None)
    engine.t.c = lambda k: meta["version"] if k == "reg_version" else 0
    with patch.object(Registry, "load", return_value=meta):
        engine.load_registry()
    if not engine.opts or engine.fut_id is None or engine.spot_id is None:
        raise RuntimeError("Missing Nifty symbols in saved registry")


def _native_payload(engine):
    """Send no orders. Exercise the production book map with an empty quote table."""
    import numpy as np
    from apex import config
    from apex.table import ROW_DTYPE
    from . import live_bridge as bridge
    from .live_session import Comparison
    from .rules import PROFILES

    buf = bytearray(bridge.HEADER + bridge.STRIDE)
    sender = bridge.Producer(buf)
    engine.now_dt = config.now_ist()
    engine.now_s = engine.now_dt.timestamp()
    engine._shadow24_time = int(engine.now_s * 1e9)
    engine.m.snap = np.zeros(config.MAX_ROWS, dtype=ROW_DTYPE)
    engine.ctx = dict(now_s=engine.now_s, risk_only=True, blackout=dict(on=True),
                      pred=engine.pred, gen2=engine.gen2)
    sender.send(engine)
    if sender.paused:
        raise RuntimeError(f"Native startup capture failed: {sender.detail}")
    packet = bridge.read_one(buf)
    comparison = Comparison(packet[1])
    comparison.update(*packet)
    if (comparison.mismatch or set(comparison.money) != set(PROFILES) or
            comparison.key != engine.key or len(comparison.opts) != len(engine.opts)
            or any(b.pos or b.trades for b in engine.books.values())):
        raise RuntimeError("Native startup did not reconcile")
    print(f"Native empty-quote check: {len(engine.books)} originals, {len(engine.items)} registered "
          f"instruments, {len(engine.opts)} options and {len(comparison.money)} pairs matched.")


def verify(parallel, registry=False):
    if "apex.config" in sys.modules:
        raise RuntimeError("Run this check in a fresh process")
    with tempfile.TemporaryDirectory() as root, patch.dict(os.environ):
        data = Path(root) / "doc210" / "check"
        for key in list(os.environ):
            if key.startswith("APEX_"):
                del os.environ[key]
        os.environ.update(APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                          APEX_FAST="1", APEX_PORT="18781")
        if parallel:
            os.environ["APEX_SUMMIT_LIVE"] = "entry_plan_pressure"
        from .isolated import IsolatedEngine, preflight
        from apex import config

        # Named stand-ins, not real shared memory. Only construct and check
        # the day. A worker launch, engine step or connection is a test failure.
        def placeholder(name):
            return SimpleNamespace(shm=SimpleNamespace(name=name))

        t, b = preflight("sim")
        with (patch.object(threading.Thread, "start", side_effect=RuntimeError("no threads")) as start,
              patch.object(subprocess, "Popen", side_effect=RuntimeError("no workers")) as spawn,
              patch.object(IsolatedEngine, "step", side_effect=RuntimeError("no steps")) as step):
            engine = IsolatedEngine(placeholder(t), placeholder(b), "sim")
            try:
                if registry:
                    _registry(engine)
                engine.start_day(config.now_ist().date().isoformat() if registry else "2026-12-28")
                suite = engine.variants
                if (suite.steps or len(suite.books) != 24 or len(suite.accounts) != 16
                        or engine._variant_fault or engine.champion != "conductor"
                        or [m["book"] for m in engine.conductor.members] != ["apex_edge", "spot_orb45"]
                        or not engine.pred or not engine.pred.fc.ok):
                    raise RuntimeError("Unexpected initial state") from engine._variant_fault
                print(f"Offline startup only. {len(engine.books)} originals, {len(suite.books)} private, "
                      f"{suite.steps} steps. Parallel accounts requested = {parallel}.")
                if registry:
                    _native_payload(engine)
            finally:
                engine._account_logs(False)
                for component, method in (("ideas", "close"), ("ledger", "close"), ("watch", "close"),
                                          ("missed", "close"), ("avwap", "close_journal"), ("indpanel", "stop")):
                    fn = getattr(getattr(engine, component, None), method, None)
                    if fn:
                        fn()
            for attempted in (start, spawn, step):
                attempted.assert_not_called()
        tests = unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent))
        result = unittest.TextTestRunner().run(tests)
        if not result.wasSuccessful() or not result.testsRun:
            raise SystemExit(1)


if __name__ == "__main__":
    if set(sys.argv[1:]) - {"--parallel-accounts", "--registry"}:
        raise SystemExit("Optional flags --parallel-accounts and --registry")
    verify("--parallel-accounts" in sys.argv, "--registry" in sys.argv)
