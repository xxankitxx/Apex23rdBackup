"""s06: is the fast simulator the engine's? 150 random vetoes through lab.account() (the engine's own offline twin) and
through rt.sim(); and rt.Shuffler against lab.veto_test on 12 of them."""
import sys, time
import numpy as np
import rt
import lab

df = rt.load()
arr = rt.day_arrays(df)
base_fast = rt.sim(arr)
base_lab = lab.account()
ok = all(abs(base_fast[d] - base_lab[d]["ret_day_pct"]) < 1e-6 for d in rt.DAYS)
print("baseline equal on every day:", ok, " sum", round(sum(base_fast.values()), 1))
y = df[df.book == "c20_9y"].reset_index(drop=True)
conds = rt.candidate_conditions(y)
conds = [c for c in conds if not rt.is_health(c[0])]
print("candidate conditions on c20_9y (8 to 30 blocked):", len(conds), " items:", len({c[0] for c in conds}))
rng = np.random.default_rng(11)
pick = rng.choice(len(conds), 150, replace=False)
# key each pool trade by (day, book, t_in) -> blocked?
bad, t0 = 0, time.time()
for j in pick:
    col, op, val, _m = conds[j]
    blk = rt.apply_cond(df, col, op, val)
    fast = rt.sim(arr, blk)
    key = {(r.day, r.book, r.t_in): b for r, b in zip(df.itertuples(), blk)}

    def admit(trig, m, t, taken, books, key=key, cur=[None]):
        return None

    # lab.account gives admit no day: find the row by (book, t_in), unique across days
    k2 = {(b, tin): v for (d, b, tin), v in key.items()}

    def admit2(trig, m, t, taken, books, k2=k2):
        return "veto" if k2[(m["book"], t["t_in"])] else None
    ref = lab.account(admit=admit2)
    if not all(abs(fast[d] - ref[d]["ret_day_pct"]) < 1e-6 for d in rt.DAYS):
        bad += 1
        print("MISMATCH", col, op, val, {d: (fast[d], ref[d]["ret_day_pct"]) for d in rt.DAYS if abs(fast[d] - ref[d]["ret_day_pct"]) > 1e-6})
print("150 random vetoes: mismatches", bad, " seconds", round(time.time() - t0, 1))
sh = rt.Shuffler(y.day.to_numpy(), y.ret_pct.to_numpy())
dfa = lab.trades()
ya = dfa[dfa.book == "c20_9y"]
for j in pick[:12]:
    col, op, val, m = conds[j]
    p_fast = sh.p(m)
    if op == "==":
        fn = (lambda r, col=col, val=val: (r[col] == val) if r[col] is not None and r[col] == r[col] else False)
    elif op == "<":
        fn = (lambda r, col=col, val=val: r[col] < val)
    else:
        fn = (lambda r, col=col, val=val: r[col] > val)
    try:
        ref = lab.veto_test(fn, show=False)
    except Exception as e:  # noqa: BLE001
        print(col, op, val, "lab.veto_test failed:", type(e).__name__, e)
        continue
    print(f"{col:24s} {op} {str(val):>10s}  blocked {int(m.sum()):2d}/{ref['blocked']:2d}  sum {y.ret_pct[m].sum():+7.1f}/{ref['blocked_sum_ret']:+7.1f}  p fast {p_fast:.4f}  p lab {ref['p_shuffle']:.4f}")
