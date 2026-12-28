"""Audit 213 / books: which books and accounts will exist in today's live engine that did not on 24 Dec?
Reads the saved record of 24 Dec (data/paper/2026-12-24.json) and today's registry (apex.config with the launcher's
live setting, private data folder). Reads only."""
import json, os, sys
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__)); priv = os.path.join(HERE, "tmp", "doc210", "newbooks")
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
os.environ.update(APEX_DATA=priv, APEX_RESEARCH=os.path.join(priv, "research"), APEX_PORT="9482", APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, ROOT)
from apex import config as C
from research.audits.doc210.rules import PROFILES
rec = json.load(open(os.path.join(ROOT, "data", "paper", "2026-12-24.json"), encoding="utf-8")); old = rec.get("books", rec)
now = dict(C.VARIANTS)
print("books saved on 24 Dec:", len(old), "| books in today's registry:", len(now))
print("in today's registry, not in the 24 Dec record:", sorted(set(now) - set(old)))
print("in the 24 Dec record, not in today's registry:", sorted(set(old) - set(now)))
print("live account today:", C.CHAMPION_OWNER, "| pair from", C.PAIR_FROM, "| live fixes from", C.LIVE_FIXES_FROM, "-> on today:", C.live_fixes("2026-12-28"), "| on 24 Dec:", C.live_fixes("2026-12-24"))
print("accounts with their own fills today:", C.live_books("2026-12-28"))
print("the 24 shadow profiles all registered:", not set(PROFILES) - set(now), "| of them accounts:", sum(bool(now[n].get("conductor")) for n in PROFILES),
      "| of them in live_books:", sorted(set(PROFILES) & set(C.live_books("2026-12-28"))))
pool = [n for n in ("apex_edge", "spot_orb45") if n in PROFILES]; print("pair sources among the 24 profiles:", pool or "none")
