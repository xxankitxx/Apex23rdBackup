"""s13: do the account's losers come in runs? What the NEXT trade did after a loser / a winner, and eleven 'loss
memory' admissions that use only the account's own earlier trades of the day (allowed by rule 5):
  pause N minutes after a loser; pause after two straight losers; same-side lock after a loser; a day stop.
Also the recorded day results of the engine's own shadow accounts (conductor_sl = side lock, conductor_wp60 = whipsaw)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 260)
df = lab.trades()
base = lab.account()

# --- what the next trade did
rows = []
for day, r in base.items():
    tr = r["trades"]
    for i in range(1, len(tr)):
        prev, cur = tr[i - 1], tr[i]
        two = i >= 2 and tr[i - 2]["pnl_rs"] < 0 and prev["pnl_rs"] < 0
        rows.append({"day": day, "expiry": day in lab.EXPIRY, "prev_loss": prev["pnl_rs"] < 0, "two_losses": two, "same_side": prev["rr"] == cur["rr"],
                     "gap_min": (cur["trigger_t"] - prev["t_out"]) / 60.0, "ret": cur["ret_pct"], "win": cur["pnl_rs"] > 0})
S = pd.DataFrame(rows)
print("the account's NEXT trade, by what the previous one did:")
print(S.groupby(["expiry", "prev_loss"]).agg(n=("ret", "size"), win_rate=("win", "mean"), mean_ret=("ret", "mean"), sum_ret=("ret", "sum")).round(2).to_string())
print("\nafter two straight losers:")
print(S[S.two_losses].groupby(["expiry"]).agg(n=("ret", "size"), win_rate=("win", "mean"), mean_ret=("ret", "mean"), sum_ret=("ret", "sum"), days=("day", "nunique")).round(2).to_string())
print("\nafter a loser, same side again / other side:")
print(S[S.prev_loss].groupby(["expiry", "same_side"]).agg(n=("ret", "size"), win_rate=("win", "mean"), mean_ret=("ret", "mean"), sum_ret=("ret", "sum")).round(2).to_string())
print("\nafter a loser, by the gap to the next trigger:")
S["gap"] = pd.cut(S.gap_min, [-1, 2, 5, 15, 60, 999], labels=["<2 min", "2-5", "5-15", "15-60", ">60"])
print(S[S.prev_loss].groupby(["gap"], observed=True).agg(n=("ret", "size"), win_rate=("win", "mean"), mean_ret=("ret", "mean"), sum_ret=("ret", "sum")).round(2).to_string())


def pause_after_loss(N):
    def admit(trig, m, t, taken, books):
        if taken and taken[-1]["pnl_rs"] < 0 and trig - taken[-1]["t_out"] < N * 60:
            return "pause after a loser"
        return None
    return admit


def pause_after_two(N):
    def admit(trig, m, t, taken, books):
        if len(taken) >= 2 and taken[-1]["pnl_rs"] < 0 and taken[-2]["pnl_rs"] < 0 and trig - taken[-1]["t_out"] < N * 60:
            return "pause after two losers"
        return None
    return admit


def side_lock(N):
    def admit(trig, m, t, taken, books):
        if taken and taken[-1]["pnl_rs"] < 0 and taken[-1]["rr"] == t.get("rr") and trig - taken[-1]["t_out"] < N * 60:
            return "same side after a loser"
        return None
    return admit


def day_stop(X):
    def admit(trig, m, t, taken, books):
        if sum(x["pnl_rs"] for x in taken) <= -X * 1000.0:      # X % of Rs 1,00,000
            return "day stop"
        return None
    return admit


RUNS = [("pause 5 min after a loser", pause_after_loss(5)), ("pause 10 min after a loser", pause_after_loss(10)),
        ("pause 15 min after a loser", pause_after_loss(15)), ("pause 30 min after a loser", pause_after_loss(30)),
        ("pause 15 min after two straight losers", pause_after_two(15)), ("pause 30 min after two straight losers", pause_after_two(30)),
        ("no more trades after two straight losers", pause_after_two(10 ** 6)),
        ("same side locked 10 min after a loser", side_lock(10)), ("same side locked 30 min after a loser", side_lock(30)),
        ("day stop at -15 %", day_stop(15)), ("day stop at -25 %", day_stop(25))]
rows = []
for name, a in RUNS:
    r = lab.account(admit=a)
    s = lab.summary(r)
    c = lab.compare(r, base, show=False)
    rows.append({"admission": name, "sum": s["sum_pct"], "wo_best": s["sum_without_best_day"], "trades": s["trades"], "win": s["winners"], "lose": s["losers"],
                 "blocked": s["blocked"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"],
                 "diff_wo_27oct": round(sum(v for k, v in c["by_day"].items() if k != "2026-10-27"), 1)})
print("\nloss-memory admissions on the live pool (baseline +935.5, 103 trades, 54 winners, 49 losers):")
print(pd.DataFrame(rows).to_string(index=False))

# the engine's own shadow accounts, as recorded (day % = sum of rupee results / 1,00,000)
acc = df[df.family == "account"]
t = acc.groupby(["book", "day"]).pnl_rs.sum().unstack("day").fillna(0.0) / 1000.0
t["sum"] = t.sum(axis=1)
n = acc.groupby("book").agg(trades=("ret_pct", "size"), winners=("win", "sum"))
print("\nthe engine's recorded accounts (day %, from the trades' rupee results):")
print(t.round(0).join(n).to_string())
