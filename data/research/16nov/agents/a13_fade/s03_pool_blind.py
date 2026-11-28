"""s03: each charter book pooled into the live account with no condition, behind the c20 books (and in front),
plus the families together. Also what the account loses: which c20 trades get displaced."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import lab

BOOKS = ["fade20", "fade60", "fade60x", "fade3x", "orbfade", "thr_sis", "thr_hw", "fade_switch", "fade_switch_r002",
         "straddle_spike", "premium_momentum"]
base = lab.account()
sb = lab.summary(base, show=True)
print()


def run(label, members, admit=None, show_days=False):
    res = lab.account(members=members, admit=admit)
    s = lab.summary(res)
    c = lab.compare(res, base, show=False)
    extra = {k: v for k, v in s["owners"].items() if k not in lab.LIVE_POOL}
    n_c20 = sum(v for k, v in s["owners"].items() if k in lab.LIVE_POOL)
    print(f"{label:38s} sum {s['sum_pct']:+8.1f} (diff {c['sum_diff']:+7.1f}; w/o best {s['sum_without_best_day']:+7.1f}) up {s['days_up']:2d}/13 "
          f"better {c['better']} worse {c['worse']} p {c['p_signflip']:.2f}  trades {s['trades']} W{s['winners']} L{s['losers']} "
          f"c20 {n_c20} extra {extra}")
    if show_days:
        print("      diff by day: " + "  ".join(f"{x[5:]} {v:+.0f}" for x, v in c["by_day"].items()))
    return res, s, c


print("--- behind the live pool")
for b in BOOKS:
    run("pool + " + b, lab.LIVE_POOL + [b], show_days=True)
print("--- in front of the live pool")
for b in BOOKS:
    run(b + " + pool", [b] + lab.LIVE_POOL, show_days=True)
print("--- groups, behind")
run("pool + fade20,fade60,orbfade", lab.LIVE_POOL + ["fade20", "fade60", "orbfade"], show_days=True)
run("pool + all five fades", lab.LIVE_POOL + ["fade20", "fade60", "fade60x", "fade3x", "orbfade"], show_days=True)
run("pool + fade3x,fade60x (expiry)", lab.LIVE_POOL + ["fade3x", "fade60x"], show_days=True)
run("pool + orbfade,fade3x", lab.LIVE_POOL + ["orbfade", "fade3x"], show_days=True)
run("pool + thr_sis,thr_hw", lab.LIVE_POOL + ["thr_sis", "thr_hw"], show_days=True)
run("pool + thr_hw,thr_sis", lab.LIVE_POOL + ["thr_hw", "thr_sis"], show_days=True)
print("--- the shadow accounts as recorded (book rows of family 'account')")
df = lab.trades()
a = df[df.family == "account"]
print(a.groupby("book").agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: int((s > 0).sum())), sum_ret=("ret_pct", "sum")).round(1).to_string())
