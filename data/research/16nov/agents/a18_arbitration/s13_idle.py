"""s13: how much of the session the c20 side holds a position at all (minutes occupied, of 375), baseline and proposal."""
from common import *
NORM = [d for d in DAYS if d not in EXP]; EXPD = [d for d in DAYS if d in EXP]
base = acct(LIVE)
prop = acct([TS, "c20_9t"], days=NORM); prop.update(acct([TS], days=EXPD))
print(f"{'day':10s} {'type':6s} | base: min held  share | proposal: min held  share")
tb = tp = 0.0
for d in DAYS:
    b, p = base[d]["occupied_min"], prop[d]["occupied_min"]
    tb += b; tp += p
    print(f"{d} {'EXPIRY' if d in EXP else 'normal':6s} | {b:14.1f} {b / 375:6.1%} | {p:18.1f} {p / 375:6.1%}")
print(f"{'mean':17s} | {tb / 13:14.1f} {tb / 13 / 375:6.1%} | {tp / 13:18.1f} {tp / 13 / 375:6.1%}")
for nm, dd in (("expiry", EXPD), ("normal", NORM)):
    print(f"  {nm}: baseline {sum(base[d]['occupied_min'] for d in dd) / len(dd):.0f} min a day, proposal {sum(prop[d]['occupied_min'] for d in dd) / len(dd):.0f} min a day")
