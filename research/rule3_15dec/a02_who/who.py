"""15 Dec 2026, agent 02: WHO rests after a loss. Shared helpers. Read-only on everything outside this folder."""
import json, os, sys
os.environ["APEX_PORT"] = "8982"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
K = R.K
FAMS = ["Leader", "Opening range", "Pullback", "Breakout"]
SHORT = {"Leader": "L", "Opening range": "O", "Pullback": "P", "Breakout": "B"}


def F(b):
    f = R.fam(b)
    return "Breakout" if f == "noise_brk" else f


def make(rests, minutes=60, same_side=True, loss=True):
    """rests(loser_family, candidate_family, loser_book, candidate_book) -> True when the candidate must rest.
    minutes: a number or a function(loser_family, candidate_family). loss=False: rest after a WIN instead (placebo)."""
    def rule(day, trig, m, t, closed, ctx):
        cb = m["book"]; cf = F(cb)
        for x in reversed(closed):
            lf = F(x["src"])
            mins = minutes(lf, cf) if callable(minutes) else minutes
            if trig >= float(x["t_out"]) + 60.0 * mins:
                if callable(minutes):
                    continue
                break
            bad = (x.get("pnl_rs") or 0) <= 0
            if bad != loss:
                continue
            if same_side and x["rr"] != t["rr"]:
                continue
            if rests(lf, cf, x["src"], cb):
                return "rest %s>%s" % (SHORT.get(lf, lf), SHORT.get(cf, cf))
        return None
    return rule


def score(name, rule, policy=None):
    by, ref = R.run(rule, policy=policy)
    sc = K.evaluate(by)
    row = {"name": name}
    for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs"):
        row[k] = sc[k]["end_rs"]
    a = sc["all36"]
    row.update(trades=a["trades"], lost=a["lost"], fall=a["deepest_fall_pct"], worst_day=a["worst_day_pct"], down_days=a["down_days"],
               live_trades=sc["live10"]["trades"], live_lost=sc["live10"]["lost"],
               better=sc["days_better_than_four"], worse=sc["days_worse_than_four"],
               ref_losers=sum(r["ret_pct"] <= 0 for r in ref), ref_winners=sum(r["ret_pct"] > 0 for r in ref))
    # per family: refused losers / winners, and what the family contributes in the account that results
    pf = {f: {"ref_losers": 0, "ref_winners": 0, "ref_big_winners": 0, "ref_sum_pct": 0.0, "trades": 0, "lost": 0, "sum_ret_pct": 0.0, "pnl_rs": 0, "best_pct": 0.0} for f in FAMS}
    for r in ref:
        d = pf.setdefault(F(r["book"]), dict(pf["Leader"], **{k: 0 for k in pf["Leader"]}))
        d["ref_losers" if r["ret_pct"] <= 0 else "ref_winners"] += 1; d["ref_sum_pct"] = round(d["ref_sum_pct"] + r["ret_pct"], 1)
        if r["ret_pct"] >= 20: d["ref_big_winners"] += 1
    for r in sc["ledger"]:
        d = pf.setdefault(F(r["book"]), dict(pf["Leader"], **{k: 0 for k in pf["Leader"]}))
        d["trades"] += 1; d["lost"] += r["pnl_rs"] <= 0; d["sum_ret_pct"] = round(d["sum_ret_pct"] + r["ret_pct"], 1); d["pnl_rs"] += r["pnl_rs"]
        d["best_pct"] = max(d["best_pct"], r["ret_pct"])
    row["per_family"] = pf
    row["big_wins_kept"] = sum(r["ret_pct"] >= 20 for r in sc["ledger"])
    return row, by, ref, sc


def show(row):
    c = K.C.inr
    return (f"{row['name'][:46]:46s} L{row['lost']:3d}/{row['trades']:3d} all {c(row['all36']):>18s} live {c(row['live10']):>10s} f18 {c(row['first18']):>13s} "
            f"l18 {c(row['last18']):>13s} nobig {c(row['no_big_days']):>11s} cost {c(row['real_costs']):>13s} fall {row['fall']:5.1f} +{row['better']}/-{row['worse']} "
            f"ref L{row['ref_losers']} W{row['ref_winners']} big{row['big_wins_kept']}")


def dump(name, rows):
    json.dump(rows, open(os.path.join(HERE, name), "w", encoding="utf-8"), indent=1, default=str)
