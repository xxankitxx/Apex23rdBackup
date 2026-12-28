"""Audit 213 (worker), question 4: can a private (shadow) fill write into the baseline?
docs/210: "Private fills cannot write forecast links into the baseline, add to its fire counters or update its
weather trigger history." Each case is run twice: through isolated._private_context (as the worker and the
offline engine do) and, as the contrast that shows the test can see a leak, with the baseline's own context."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
for k in list(os.environ):
    if k.startswith("APEX_") and k != "APEX_PORT":
        del os.environ[k]
priv = HERE / "doc210" / "feedback"
os.environ.update(APEX_DATA=str(priv), APEX_RESEARCH=str(priv / "research"), APEX_FAST="1",
                  APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, r"D:\ApexOptions"); os.chdir(r"D:\ApexOptions")
from copy import deepcopy
from unittest.mock import MagicMock
from research.audits.doc210 import isolated as I
from research.audits.doc210.rules import PROFILES
from research.audits.doc210.test_isolated import fixture, prepare, make_signal, NOW

bad = []
for name in ("p02_clock", "p05_adaptive", "n01_ctl_flow", "spot_dc12_t12_first", "spot_dc12_t12_1130"):
    for private in (True, False):
        e, s = fixture()
        b = s.books[name]
        rule = PROFILES[name]
        ctx = prepare(e, s, rule, 1, reject=False)
        ctx["_wx"] = wx = MagicMock(name="weather")
        make_signal(b, ctx, 1)
        led = getattr(ctx.get("pred"), "led", None)
        fires0 = deepcopy(ctx["fires"])
        cache0 = ctx.get("_step_cache")
        s.entries.step(b, I._private_context(ctx) if private else ctx)
        pending = bool(b.ctl.get("pending_entry"))
        fill = dict(ctx, now_s=NOW + 1, regime={"state": "DIRECTIONAL", "dir": -1})
        s.entries.step(b, I._private_context(fill) if private else fill)
        links = led.link.call_count if led is not None else None
        row = dict(book=name, private=private, pending_then_filled=(pending, bool(b.pos)),
                   forecast_link_calls=links, fires_changed=ctx["fires"] != fires0,
                   weather_touched=len(wx.mock_calls), step_cache_added=ctx.get("_step_cache") is not cache0,
                   baseline_book_touched=bool(e.books[name].ctl or e.books[name].pos or e.books[name].trades))
        print(row)
        if private and (links or row["fires_changed"] or row["weather_touched"] or row["baseline_book_touched"]
                        or not b.pos):
            bad.append(row)
print("LEAK OR NO FILL:" if bad else "NO WRITE INTO THE BASELINE FROM A PRIVATE FILL", bad)
