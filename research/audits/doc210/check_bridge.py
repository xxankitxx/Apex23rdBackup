"""One constructed observation through the Windows worker. No tape, feed or server."""
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch
import psutil


def check():
    if "apex.config" in sys.modules:
        raise RuntimeError("Use a fresh interpreter")
    with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ):
        for name in list(os.environ):
            if name.startswith("APEX_"):
                del os.environ[name]
        data = Path(directory) / "doc210" / "check"
        os.environ.update(APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                          APEX_PORT="18781", APEX_SUMMIT_LIVE="entry_plan_pressure",
                          APEX_SHADOW24="1")   # the comparison is off unless asked for (28 Dec)
        from apex import config
        from apex.gateway import live_shadow_comparison
        from .live_bridge import Link, shared_memory, get, HEART
        from .live_worker import folder
        from .test_live_session import observation
        from .rules import PROFILES
        assert Path(config.DATA_DIR).resolve() == data.resolve()
        root = folder(data, config.PORT)
        assert b"unavailable" in live_shadow_comparison().body
        root.mkdir(exist_ok=True, parents=True)
        pointer = root / "current.txt"
        pointer.write_text("../untrusted", encoding="ascii")
        assert b"unavailable" in live_shadow_comparison().body
        link = Link(config, print)
        name = link.shm.name
        try:
            t = config.now_ist()
            e = observation(t.timestamp())
            e.day = t.date().isoformat()
            ready = time.monotonic() + 300
            while not get(link.buf, HEART) and time.monotonic() < ready:
                time.sleep(.05)  # nothing is sent before the worker's first heartbeat
            link.after_step(e, True, time.perf_counter())
            assert link.seq == 1 and not link.paused
            until = time.monotonic() + 15
            while time.monotonic() < until:
                if link.proc.poll() is not None:
                    raise RuntimeError("worker exited prematurely")
                token = pointer.read_text("ascii")
                if token.startswith(e.day + "/"):
                    path = root / token / "comparison.json"
                    if path.exists():
                        report = json.loads(path.read_bytes())
                        page = live_shadow_comparison()
                        if report["status"] == "Tracking" and page.body.count(b"<tbody ") == 24:
                            break
                time.sleep(.05)
            else:
                raise RuntimeError("No complete live comparison page")
            assert report["sent"] == report["consumed"] == report["steps"] == 1
            assert report["peak_frame"] == 1 and b"Peak at frame 1" in page.body
            assert report["peak_budget_us"] is not None
            assert abs(report["max_capture_us"] - report["peak_prepare_us"]
                       - report["peak_publish_us"]) <= .11
            assert set(report["books"]) == set(PROFILES)
            assert not any(side["issue"] for b in report["books"].values()
                           for side in (b["native"], b["variant"]))
            assert page.headers["cache-control"] == "no-store"
            # A Windows venv may start a small redirector and then a second
            # python.exe. Check the actual interpreter, not only the shim.
            host = psutil.Process(link.proc.pid)
            processes = [host, *host.children(recursive=True)]
            worker = max(processes, key=lambda p: p.memory_info().rss)
            assert "research.audits.doc210.live_worker" in worker.cmdline()
            if os.name == "nt":
                assert worker.nice() == psutil.BELOW_NORMAL_PRIORITY_CLASS, worker.nice()
            print("Worker priority verified. Sampled working set %.1f MiB." %
                  (worker.memory_info().rss / 2**20))
            assert b"/static/shadow24.js" in page.body
            assert b"/static/shadow24.js" not in path.with_suffix(".html").read_bytes()
            with patch.dict(os.environ, APEX_SHADOW24_AFTER=str(time.time() + 5)):
                assert b"unavailable" in live_shadow_comparison().body
            assert report["session"][:8].encode() in page.body
            assert all(("<code>" + n + "</code>").encode() in page.body for n in PROFILES)
            print("One sample. 24 pairs. All 24 controls matched. Gateway read OK.")
        finally:
            link.close()
        assert link.proc.returncode == 0
        assert not psutil.wait_procs(processes, timeout=2)[1], "worker descendant survived"
        final = json.loads(path.read_bytes())
        assert final["status"] in ("Stopped", "Closed") and final["gaps"] == 0
        assert b"Archived session" in live_shadow_comparison().body
        try:
            test = shared_memory.SharedMemory(name=name, create=False, track=False)
        except FileNotFoundError:
            pass
        else:
            test.close()
            raise RuntimeError("Comparison buffer still open")
        print(f"Worker {link.proc.pid} exited cleanly. Final state {final['status']}. Ring released.")


if __name__ == "__main__":
    check()
