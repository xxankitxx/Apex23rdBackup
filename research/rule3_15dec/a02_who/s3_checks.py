"""stage 3: the candidate rules, their neighbours (minutes), placebos, other accounts. Writes s3_checks.json and prints."""
import random, hashlib, time, sys, who as W
R = W.R; FA = W.FAMS; S = W.SHORT
def cells(txt):
    inv = {v: k for k, v in S.items()}
    return {(inv[c[0]], inv[c[2]]) for c in txt.split()}
CAND = {
    "R3 as tested (L>L B>B)": "L>L B>B",
    "A Leader alone rests after its own loss": "L>L",
    "E Leader own loss + Breakout after a Pullback loss": "L>L P>B",
    "B Leader rests after any book's loss": "L>L O>L P>L B>L",
    "C Leader and Breakout rest after any book's loss": "L>L O>L P>L B>L L>B O>B P>B B>B",
    "D best of 2,048 (C without Leader-loss resting Breakout)": "L>L O>L P>L B>L P>B B>B",
}
def rule_of(txt, minutes=60, loss=True, same_side=True):
    on = cells(txt)
    return W.make(lambda lf, cf, lb, cb: (lf, cf) in on, minutes=minutes, loss=loss, same_side=same_side)
out = {"candidates": [], "minutes": [], "placebo_after_win": [], "placebo_random": [], "accounts": [], "either_side": []}
t0 = time.time(); n = 0
which = sys.argv[1]
if which == "a":
    print("== candidates, per family")
    for nm, txt in CAND.items():
        row, by, ref, sc = W.score(nm, rule_of(txt)); out["candidates"].append(row); n += 1
        print(W.show(row))
        for f in FA:
            d = row["per_family"][f]
            print(f"      {f:14s} refused: {d['ref_losers']} losers, {d['ref_winners']} winners (of them {d['ref_big_winners']} of +20% or more), sum {d['ref_sum_pct']:+.1f}% | left in the account: {d['lost']} lost of {d['trades']}, sum of trade results {d['sum_ret_pct']:+.1f}%, best {d['best_pct']:.1f}%")
    print("== minutes (neighbours)")
    for nm, txt in CAND.items():
        for mins in (15, 30, 45, 60, 75, 90, 120, 180, 400):
            row, *_ = W.score(f"{nm[:1]} {mins:3d} min | {txt}", rule_of(txt, mins)); row.pop("per_family"); out["minutes"].append(row); n += 1
            print(W.show(row))
    print("== same who, but EITHER side")
    for nm, txt in CAND.items():
        row, *_ = W.score(f"{nm[:1]} either side | {txt}", rule_of(txt, same_side=False)); row.pop("per_family"); out["either_side"].append(row); n += 1; print(W.show(row))
    print("== placebo: same who, but rest after a WIN (not a loss)")
    for nm, txt in CAND.items():
        row, *_ = W.score(f"{nm[:1]} after a WIN | {txt}", rule_of(txt, loss=False)); row.pop("per_family"); out["placebo_after_win"].append(row); n += 1; print(W.show(row))
    W.dump("s3_checks_a.json", out)
elif which == "b":
    print("== placebo: refuse the same number of Leader / Breakout trades at random (150 draws each)")
    for nm, txt in CAND.items():
        row, by, ref, sc = W.score(nm, rule_of(txt)); n += 1
        cnt = {f: row["per_family"][f]["ref_losers"] + row["per_family"][f]["ref_winners"] for f in FA}
        base_n = {"Leader": 129, "Opening range": 29, "Pullback": 48, "Breakout": 51}
        p = {f: cnt[f] / base_n[f] for f in FA}
        res = []
        for seed in range(150):
            def rr(day, trig, m, t, closed, ctx, seed=seed):
                f = W.F(m["book"])
                if p.get(f, 0) <= 0: return None
                h = int(hashlib.md5(f"{seed}|{day}|{m['book']}|{t['t_in']}".encode()).hexdigest()[:8], 16) / 0xffffffff
                return "random" if h < p[f] else None
            r2, *_ = W.score("rnd", rr); n += 1
            res.append((r2["all36"], r2["lost"], r2["trades"], r2["first18"], r2["last18"], r2["no_big_days"], r2["ref_losers"], r2["ref_winners"]))
        beat = lambda i, v: sum(x[i] >= v for x in res)
        med = lambda i: sorted(x[i] for x in res)[len(res) // 2]
        d = {"name": nm, "refused_by_family": cnt, "rule_money": row["all36"], "random_median_money": med(0), "random_draws_with_more_money": beat(0, row["all36"]),
             "random_draws_more_first18": beat(3, row["first18"]), "random_draws_more_last18": beat(4, row["last18"]), "random_draws_more_nobig": beat(5, row["no_big_days"]),
             "rule_lost": row["lost"], "random_median_lost": med(1), "random_draws_with_as_few_losers": sum(x[1] <= row["lost"] for x in res),
             "random_median_refused_losers": med(6), "random_median_refused_winners": med(7), "draws": len(res)}
        out["placebo_random"].append(d); print(d)
    W.dump("s3_checks_b.json", out)
else:
    print("== other accounts (R.ACCTS):", R.ACCTS)
    for acct, pol in R.ACCTS:
        if pol is None: continue
        b0, *_ = W.score(f"{acct}: no rule", None, policy=pol); b0.pop("per_family"); out["accounts"].append(b0); n += 1; print(W.show(b0))
        for nm, txt in CAND.items():
            row, *_ = W.score(f"{acct}: {nm[:28]}", rule_of(txt), policy=pol); row.pop("per_family"); row["account"] = acct; out["accounts"].append(row); n += 1; print(W.show(row))
    W.dump("s3_checks_c.json", out)
print(n, "runs", round(time.time() - t0, 1), "s")
