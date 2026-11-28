"""s04: the live account with each exit twin / sibling LEADING the pool (same-second ties go to the leader, so the
account follows the leader's exit on the shared entries). Also single-book accounts and day-type pools."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_columns", 60)

POOL = lab.LIVE_POOL
base = lab.account()
bs = lab.summary(base)
print("BASELINE (live pool):")
lab.summary(base, show=True)

rows = []


def run(name, members=None, res=None, show=False):
    r = res if res is not None else lab.account(members=members)
    s = lab.summary(r, show=show)
    c = lab.compare(r, base, show=False)
    last5 = sum(r[d]["ret_day_pct"] for d in lab.DISCOVERY[-5:])
    rows.append({"account": name, "sum": s["sum_pct"], "wo_best": s["sum_without_best_day"], "expiry": s["expiry_sum"], "normal": s["normal_sum"],
                 "last5": round(last5, 1), "up": s["days_up"], "worst": s["worst_day"], "trades": s["trades"], "win": s["winners"], "lose": s["losers"],
                 "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"]})
    return r


def merged(exp_members, norm_members):
    """one pool on expiry days, another on normal days."""
    ed = [d for d in lab.DISCOVERY if d in lab.EXPIRY]
    nd = [d for d in lab.DISCOVERY if d not in lab.EXPIRY]
    r = lab.account(members=exp_members, days=ed)
    r.update(lab.account(members=norm_members, days=nd))
    return r


run("live pool (baseline)", POOL)
# 1. each book alone
for b in ("c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "st15_c20_9y", "tp_c20_9y", "pgb_c20_9y", "pm_c20_9y", "fx_c20_9y", "fr_c20_9y"):
    run(f"alone: {b}", [b])
# 2. each twin / sibling leading the live pool
for b in ("st15_c20_9y", "tp_c20_9y", "pgb_c20_9y", "pm_c20_9y", "fx_c20_9y", "fr_c20_9y", "rx_c20_9y", "lw_c20_9y"):
    run(f"lead: {b} + pool", [b] + POOL)
for b in ("c20_9s", "c20_9v", "c20_9x", "c20_9t"):
    run(f"lead: {b} first", [b] + [x for x in POOL if x != b])
# 3. twin replaces c20_9y in the pool
for b in ("st15_c20_9y", "tp_c20_9y", "pgb_c20_9y"):
    run(f"replace 9y by {b}", [b] + POOL[1:])
# 4. day-type pools
run("expiry: tp lead / normal: st15 lead (+pool)", res=merged(["tp_c20_9y"] + POOL, ["st15_c20_9y"] + POOL))
run("expiry: tp lead / normal: pool", res=merged(["tp_c20_9y"] + POOL, POOL))
run("expiry: pool / normal: st15 lead", res=merged(POOL, ["st15_c20_9y"] + POOL))
run("expiry: tp lead / normal: pgb lead", res=merged(["tp_c20_9y"] + POOL, ["pgb_c20_9y"] + POOL))
run("expiry: tp lead / normal: st15, pgb lead", res=merged(["tp_c20_9y"] + POOL, ["st15_c20_9y", "pgb_c20_9y"] + POOL))
run("expiry: tp lead / normal: 9v lead", res=merged(["tp_c20_9y"] + POOL, ["c20_9v"] + [x for x in POOL if x != "c20_9v"]))
run("expiry: tp alone / normal: st15 alone", res=merged(["tp_c20_9y"], ["st15_c20_9y"]))
run("expiry: tp alone / normal: pool", res=merged(["tp_c20_9y"], POOL))
run("expiry: tp, 9y only / normal: st15, 9y, 9s", res=merged(["tp_c20_9y", "c20_9y"], ["st15_c20_9y", "c20_9y", "c20_9s"]))
# 5. the pool without c20_9t (docs/64: 9t first loses; here: is 9t a drag even last?)
run("pool without 9t", POOL[:4])
run("pool: 9y + 9s only", ["c20_9y", "c20_9s"])
run("tp/st15 lead, pool without 9t", res=merged(["tp_c20_9y"] + POOL[:4], ["st15_c20_9y"] + POOL[:4]))

T = pd.DataFrame(rows)
print()
print(T.to_string(index=False))
T.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a08_losers\out_s04_accounts.csv", index=False)

print("\n\nDETAIL of the main candidates against the baseline:")
for name, r in (("lead: st15 + pool", lab.account(members=["st15_c20_9y"] + POOL)),
                ("lead: tp + pool", lab.account(members=["tp_c20_9y"] + POOL)),
                ("expiry: tp lead / normal: st15 lead (+pool)", merged(["tp_c20_9y"] + POOL, ["st15_c20_9y"] + POOL))):
    print(f"\n## {name}")
    lab.summary(r, show=True)
    lab.compare(r, base)
