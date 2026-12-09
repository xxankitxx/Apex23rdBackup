"""3 Dec: the heavyweights-ahead book (hw_lead5) in ONE account with the leader, on every taped day (fast bench).
Rule, written first: one position, all-in; the leader's trade is taken whenever the account is flat at its entry; a
heavyweight signal is taken only when the account is flat; a leader trade that arrives while a heavyweight trade is
open is LOST (counted). Levels from the first half only, as bench.py.   py -3.13 research/tapes3dec/with_leader.py 97"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench as B
from bench import FL, np
from concurrent.futures import ProcessPoolExecutor


def one(a):
    day, lv = a
    r = B.feats(day)
    if r is None:
        return day, None
    D, X = r
    c = np.nan_to_num(B.conds(X, lv)["hw_lead5"]).astype(int)
    e = np.flatnonzero((c != 0) & (np.r_[0, c[:-1]] != c))
    sig = [(int(i), "CE" if c[i] > 0 else "PE", "hw") for i in e]
    lead = [dict(i_in=int(t["i_in"]), i_out=int(t["i_out"]), ret=float(t["ret"]), src="leader", side=t["side"]) for t in FL.play(D, FL.live_day(D), "c20_9y")]
    alone = [dict(i_in=int(t["i_in"]), i_out=int(t["i_out"]), ret=float(t["ret"]), src="hw", side=t["side"]) for t in FL.run(D, sig)]
    P = D["P"]; black = D.get("black")
    ev = sorted([(t["i_in"], 0, t) for t in lead] + [(i, 1, s) for i, s, _ in sig], key=lambda x: (x[0], x[1]))
    acct, lost, free = [], [], 0
    for i, k, x in ev:
        if k == 0:
            if i >= free:
                acct.append(x); free = x["i_out"]
            else:
                lost.append(x)
        else:
            if i < free + P["cool"] * (free > 0) or i < P["t0"] or i > P["t1"] or (black is not None and black[i]):
                continue
            j = FL.pick(D, i, x)
            t = FL.exit_ladder(D, i, x, j, P) if j is not None else None
            if t is None:
                continue
            acct.append(dict(i_in=int(t["i_in"]), i_out=int(t["i_out"]), ret=float(t["ret"]), src="hw", side=x)); free = int(t["i_out"])
    for L in (lead, alone, acct, lost):
        for t in L:
            t["day"] = day
    return day, dict(lead=lead, alone=alone, acct=acct, lost=lost, dte0=bool(D["dte0"]))


if __name__ == "__main__":
    Q = B.Q
    days = FL.days(); h = (len(days) + 1) // 2; A, Bh = days[:h], days[h:]
    with ProcessPoolExecutor(max_workers=max(1, min(8, (os.cpu_count() or 4) - 2))) as ex:
        S = [s for s in ex.map(B.sizes, A) if s]
        lv = {k: float(np.percentile(np.concatenate([s[k] for s in S]), Q)) for k in S[0]}
        R = {d: v for d, v in ex.map(one, [(d, lv) for d in days]) if v}
    out = [f"level {Q}: hw_gap300 beyond {lv['hw_gap300']:.1f} points; {len(R)} days",
           f"{'':26s} {'trades':>6s} {'losing':>6s} {'won':>5s} {'ALL':>8s} {'1st half':>9s} {'2nd half':>9s} {'up':>3s} {'down':>4s} {'worst':>7s} {'best':>7s} {'no best day':>11s} {'expiry':>8s} {'normal':>8s}"]
    def row(name, tr):
        dp = FL.day_pct(tr); f = lambda ds: sum(v for d, v in dp.items() if d in ds)
        r = np.array([t["ret"] for t in tr]); ex_ = {d for d in R if R[d]["dte0"]}
        out.append(f"{name:26s} {len(tr):6d} {int((r <= 0).sum()):6d} {100 * (r > 0).mean():4.0f}% {f(set(days)):+8.1f} {f(set(A)):+9.1f} {f(set(Bh)):+9.1f} {sum(v > 0 for v in dp.values()):3d} {sum(v < 0 for v in dp.values()):4d} "
                   f"{min(dp.values()):+7.1f} {max(dp.values()):+7.1f} {f(set(days)) - max(dp.values()):+11.1f} {f(ex_):+8.1f} {f(set(days) - ex_):+8.1f}")
        return dp
    g = lambda k: [t for d in R for t in R[d][k]]
    dl = row("leader alone", g("lead")); row("heavyweight book alone", g("alone")); da = row("both in one account", g("acct"))
    row("  of which leader trades", [t for t in g("acct") if t["src"] == "leader"]); row("  of which heavyweight", [t for t in g("acct") if t["src"] == "hw"])
    lost = g("lost")
    out.append(f"leader trades lost because a heavyweight trade was open: {len(lost)}, their sum {sum(t['ret'] for t in lost):+.1f} % ({sum(t['ret'] > 0 for t in lost)} winners)")
    better = sum(da.get(d, 0) > dl.get(d, 0) + 1e-9 for d in R); worse = sum(da.get(d, 0) < dl.get(d, 0) - 1e-9 for d in R)
    out.append(f"days the account did better than the leader alone {better}, worse {worse}, same {len(R) - better - worse}")
    out.append("day by day (leader alone -> both): " + "  ".join(f"{d[5:]} {dl.get(d, 0):+.0f}->{da.get(d, 0):+.0f}" for d in sorted(R)))
    txt = "\n".join(out); print(txt)
    open(os.path.join(B.OUT, f"with_leader_{Q}.txt"), "w", encoding="utf-8").write(txt + "\n")
