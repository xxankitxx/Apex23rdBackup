"""16 Nov 2026 (docs/65 section 11): the engine's account and its offline twin must reach the same account.

tests/fuzz_twin.py plays made-up days through the REAL functions (paper.request_entry / try_fill_entry / close_trade,
Conductor.step, account_sim.simulate_day) and compares trades, capital and the take-over and hand-over counts. It runs
as its own process because it replaces the weather photograph at import."""
import os
import subprocess
import sys

HARNESS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuzz_twin.py")


def _run(first, n, mode):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.pop("APEX_DATA", None)
    out = subprocess.run([sys.executable, "-B", HARNESS, str(first), str(n), mode], capture_output=True, text=True,
                         encoding="utf-8", errors="replace", timeout=900, env=env)
    return out.returncode, out.stdout + out.stderr


def test_engine_and_twin_agree_on_random_days():
    for first, n, mode in ((1, 60, "grid"), (8001, 60, "jit"), (5001, 40, "pend,norefire"), (20001, 30, "pend,norefire,wp")):
        code, text = _run(first, n, mode)
        assert code == 0 and f"{n} days" in text and " 0 day(s) differ" in text, (mode, text[-1500:])
