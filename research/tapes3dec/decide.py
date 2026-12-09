"""3 Dec night (owner: "there is no pattern. You need to take the best decisions. Whichever conductor you have right now
with multiple books, improve the decision making for that. Test that.").

No new book. The account as it stands (ts_c20_9y, spot_orb45, apex_edge, noise_brk; same-side rule; the engine's own
admission) and ONE question: while the account HOLDS a trade and something else speaks, what should it do?
Today it holds to the held book's own exit and the other signal is thrown away ("occupied").

DECISIONS, WRITTEN BEFORE ANY RESULT (each is one rule for the whole record, no level tuned)
  hold              today's behaviour
  flip              another account book signals the OTHER side: sell the held option at the tape's bid, take that signal
  leave             the same moment: sell, but do not take the signal
  flip_leader       only when the other-side signal is the leader's
  flip_if_under     only when the held option's bid is under its entry at that second
  flip_if_over      only when it is over its entry (the mirror of the line above)
  lead_takes        the leader signals (either side) while a non-leader trade is held: sell it, take the leader
  crowd5 / crowd10  5 / 10 different books outside the account opened the OTHER side in the last 5 minutes, and fewer
                    than half that many opened the held side: sell
  crowd5_under      crowd5, only when the held option's bid is under its entry
A decision counts only if it beats "hold" in BOTH halves of the days and without its best day.
Early sales are priced from the recorded tape (bid one second after the decision); 26 replay days + 4 live days.

    py -3.13 research/tapes3dec/decide.py <noise_brk fastlab pkl>"""
import copy, os, pickle, sys
ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners"))
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from apex import fastlab as FL
from apex.conductor import account_sim as AS
from apex.engine import conductor as cond
import system_report as SR
SR.LIVE_EXTRA = ("2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03")
OUT = os.path.join(ROOT, "research", "tapes3dec", "out")
FOUR = SR.FOUR
LEAD = SR.LEAD


def bid_at(D, tr, when):
    if D is None or str(tr.get("expiry")) != str(D["expiry"]):
        return None
    K = D["K"]; j = np.flatnonzero(K == int(float(tr["strike"])))
    if not len(j):
        return None
    i = int(round(when - float(D["t_open"])))
    if i < 0 or i >= FL.N - 12:
        return None
    b = D["opt"][i:i + 10, j[0], 0 if tr["rr"] == "CE" else 1, 0]
    ok = np.flatnonzero(np.isfinite(b) & (b > 0))
    return float(b[ok[0]]) if len(ok) else None


def walk(day, books, D, crowd, policy):
    mem = [{"book": n, "tier": 1} for n in FOUR]
    pool = AS._trades({n: books[n] for n in FOUR if n in books}, mem, None)
    ev = [(trig, 0, pr, m, t) for trig, pr, m, t in pool] + [(t, 1, 0, None, (b, rr)) for t, b, rr in crowd]
    ev.sort(key=lambda x: (x[0], x[1], x[2]))
    from apex import config
    held, taken, acts = None, [], []
    cap = float(config.START_CAPITAL)
    closed_at = None

    def admit(trig, m, t):
        return cond.delta_block(t.get("weather_trig"), t) or cond.regime_admit(day, m, t, closed=taken, now_s=trig)

    def buy(trig, m, t):
        """as account_sim: whole lots from the account's own capital; the record carries what the engine's rules read."""
        nonlocal held, cap
        px = float(t["entry"])
        lots = int(cap // (px * config.LOT_SIZE))
        if lots < 1:
            return
        qty = lots * config.LOT_SIZE
        pnl = round((float(t["exit"]) - px) * qty, 2)
        cap = round(cap + pnl, 2)
        held = {"src": m["book"], "tier": 1, "key": t.get("key"), "strike": t.get("strike"), "rr": t.get("rr"), "expiry": t.get("expiry"),
                "trigger_t": trig, "t_in": t["t_in"], "t_out": t["t_out"], "entry": px, "exit": float(t["exit"]), "qty": qty,
                "pnl_rs": pnl, "ret_pct": t.get("ret_pct"), "reason": t.get("reason"), "why": t.get("why"), "capital_after": cap}
        taken.append(held)

    def sell(when):
        nonlocal held, cap
        px = bid_at(D, held, when + 1)
        if px is None:
            return False
        old = held["pnl_rs"]
        pnl = round((px - held["entry"]) * held["qty"], 2)
        cap = round(cap - old + pnl, 2)
        acts.append((held["src"], 100.0 * (pnl - old) / (held["entry"] * held["qty"])))
        held.update(exit=px, pnl_rs=pnl, ret_pct=round(100.0 * (px / held["entry"] - 1.0), 3), t_out=when + 1, reason="DECISION", capital_after=cap)
        held = None
        return True

    recent = []
    for trig, kind, _p, m, t in ev:
        if held is not None and (trig > float(held["t_out"]) or (trig == float(held["t_out"]) and (kind == 1 or m["book"] != held["src"]))):
            closed_at = (float(held["t_out"]), held["src"]); held = None
        if kind == 1:
            recent.append((trig, t[0], t[1]))
            if held is not None and policy.startswith("crowd") and trig > float(held["t_in"]):
                k = 10 if policy.startswith("crowd10") else 5
                recent[:] = [r for r in recent if trig - r[0] <= 300]
                opp = {r[1] for r in recent if r[2] != held["rr"] and r[0] >= float(held["t_in"])}
                same = {r[1] for r in recent if r[2] == held["rr"] and r[0] >= float(held["t_in"])}
                if len(opp) >= k and len(same) < len(opp) / 2:
                    if policy.endswith("under"):
                        px = bid_at(D, held, trig)
                        if px is None or px >= float(held["entry"]):
                            continue
                    sell(trig)
            continue
        if held is None:
            if closed_at == (trig, m["book"]):
                continue
            if not admit(trig, m, t):
                buy(trig, m, t)
            continue
        if policy == "hold" or policy.startswith("crowd") or trig <= float(held["t_in"]):
            continue
        opp = t["rr"] != held["rr"]
        lead = m["book"] == LEAD
        px = bid_at(D, held, trig)
        go = take = False
        if policy == "flip":
            go = take = opp
        elif policy == "leave":
            go = opp
        elif policy == "flip_leader":
            go = take = opp and lead
        elif policy == "flip_if_under":
            go = take = opp and px is not None and px < float(held["entry"])
        elif policy == "flip_if_over":
            go = take = opp and px is not None and px >= float(held["entry"])
        elif policy == "lead_takes":
            go = take = lead and held["src"] != LEAD
        if not go:
            continue
        if take:
            was = taken.pop()                                  # the rule is asked with the account's CLOSED trades
            no = admit(trig, m, t)
            taken.append(was)
            if no:
                continue
        if sell(trig) and take:
            buy(trig, m, t)
    return 100.0 * (cap / float(config.START_CAPITAL) - 1.0), len(taken), sum(x["pnl_rs"] <= 0 for x in taken), acts


def main():
    cond.REGIME_NOISE_FROM = cond.SAME_SIDE_FROM = "2026-10-01"
    days = SR.load(pickle.load(open(sys.argv[1], "rb")))
    P = ["hold", "flip", "leave", "flip_leader", "flip_if_under", "flip_if_over", "lead_takes", "crowd5", "crowd10", "crowd5_under"]
    res = {p: {} for p in P}; acts = {p: [] for p in P}; chk = []
    for d, (src, books) in days.items():
        D = FL.load_day(d) if d in FL.days() else None
        crowd = sorted((float(t["t_in"]), n, t["rr"]) for n, b in books.items() if n not in FOUR and not n.startswith("conductor") and n != "RAW"
                       for t in b["trades"] if t.get("t_in") is not None)
        for p in P:
            r = walk(d, copy.deepcopy(books), D, crowd, p)
            res[p][d] = r[:3]; acts[p] += r[3]
        ref = SR.account(d, books, FOUR)
        chk.append(abs(ref["ret_day_pct"] - res["hold"][d][0]))
    ds = sorted(days); h = (len(ds) + 1) // 2; A, B = set(ds[:h]), set(ds[h:])
    L = [f"{len(ds)} days {ds[0]} to {ds[-1]} ({sum(s == 'replay' for s, _ in days.values())} replay, {sum(s == 'live' for s, _ in days.values())} live); "
         f"'hold' against the account simulator: largest day difference {max(chk):.2f} %", "",
         f"{'decision':14s} {'trades':>6s} {'losing':>6s} {'day sum':>8s} {'1st half':>9s} {'2nd half':>9s} {'no best day':>11s} {'up':>3s} {'down':>4s} {'worst':>7s} {'acted':>6s} {'helped':>6s} {'hurt':>5s} {'gain from acting':>16s} {'days better/worse':>17s}"]
    base = res["hold"]
    for p in P:
        v = res[p]; s = lambda S: sum(v[d][0] for d in S)
        a = acts[p]
        L.append(f"{p:14s} {sum(x[1] for x in v.values()):6d} {sum(x[2] for x in v.values()):6d} {s(ds):+8.1f} {s(A):+9.1f} {s(B):+9.1f} {s(ds) - max(x[0] for x in v.values()):+11.1f} "
                 f"{sum(x[0] > 0 for x in v.values()):3d} {sum(x[0] < 0 for x in v.values()):4d} {min(x[0] for x in v.values()):+7.1f} {len(a):6d} {sum(x[1] > 0 for x in a):6d} {sum(x[1] < 0 for x in a):5d} "
                 f"{sum(x[1] for x in a):+16.1f} {sum(v[d][0] > base[d][0] + 1e-6 for d in ds):8d}/{sum(v[d][0] < base[d][0] - 1e-6 for d in ds):<8d}")
    txt = "\n".join(L); print(txt)
    open(os.path.join(OUT, "decide.txt"), "w", encoding="utf-8").write(txt + "\n")
    pickle.dump(dict(res=res, acts=acts), open(os.path.join(OUT, "decide.pkl"), "wb"))


if __name__ == "__main__":
    main()
