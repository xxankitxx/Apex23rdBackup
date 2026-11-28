"""reference: the champion's cached arena trades per split and day type (no evaluation, no pricing)."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena

C = arena.champion_trades()
for sp in ("found", "judged", "window"):
    days = arena.sessions(sp)
    for typ in ("normal", "expiry"):
        dd = [d for d in days if arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))]
        print(sp, typ, arena.stats(C[C.day.isin(dd)], dd))
