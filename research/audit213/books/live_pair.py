"""Audit 213 / books: which account does today's code build as the LIVE one, and which shadows beside it?
Real apex.engine.conductor factories, day 2026-12-28, launcher's live setting, private data folder, no journals.
No engine, feed or tape."""
import os, sys
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__)); priv = os.path.join(HERE, "tmp", "doc210", "livepair")
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
os.environ.update(APEX_DATA=priv, APEX_RESEARCH=os.path.join(priv, "research"), APEX_PORT="9482", APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, ROOT)
from apex import config as C
from apex.engine import conductor as K, paper
DAY = "2026-12-28"; books = {n: paper.Book(n, p, DAY) for n, p in C.VARIANTS.items()}
live = K.live_conductor(DAY, list(books), log_dir="")
print("LIVE account:", type(live).__name__, "| policy:", getattr(live, "policy", None), "| pool, in order:", [m["book"] for m in live.members])
print("  refusal rules (guards):", getattr(live, "guards", None), "| start capital", C.START_CAPITAL, "| paper only", C.PAPER_ONLY)
for n in C.PAIR_SHADOWS + ("trial_summit", "trial_plan_pressure", "trial_entry"):
    a = K.comparison_conductor(DAY, list(books), n, books[n].p)
    a.log_dir = ""
    print(f"  shadow {n:20} {type(a).__name__:18} policy {a.policy:22} pool {[m['book'] for m in a.members][:6]}{' ...' if len(a.members) > 6 else ''} ({len(a.members)})")
