"""Nightly paper record of the ONE overnight rule that passed docs/248. No account trades it; no order, no engine, no feed.

The rule, unchanged from the test: at 10:00, if Nifty is above its opening price sell the put 50 points below it and buy the put
100 points further down (below its opening price: the same with calls above). 2 lots. Hold to expiry day 15:20; leave at the next
five-minute mark once the loss, after charges, reaches the premium received (watched from the next session on). One position at a
time. No entry on expiry day. Real bid and ask of the recording, engine charges.

Fixed on 31 Dec 2026, before the first trade:
  - only sessions from 31 Dec 2026 count, starting with no position;
  - judged once, at exactly 40 settled trades. PASS needs all four: money above zero; still above zero without the best trade;
    under half lost; more money than the opposite side taken at the same moments. Anything else: drop it;
  - dropped earlier if the total falls Rs 50,000 or more from its highest point (the test's worst fall was Rs 41,651).
A settled trade is written once and never worked out again. A trade whose expiry day has no recording is listed as not settled.

    py -3.13 research/conductor/overnight_credit.py [day]      reads research/itm5dec/out/opt_<day>.npz, all sessions up to the day
Out: data/learning/overnight_credit.json and .md"""
import json, os, re, sys, warnings
from datetime import date, timedelta
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT, os.path.join(ROOT, "research", "spreads31dec")]
import night                                                  # the tested pricing itself: rebuild(), charges, gaps
from apex import fsutil
from apex.config import is_trading_day
SRC = os.path.join(ROOT, "research", "itm5dec", "out")
OUT = os.path.join(os.environ.get("APEX_DATA") or os.path.join(ROOT, "data"), "learning", "overnight_credit.json")
FROM, NEED, FALL = "2026-12-31", 40, 50000.
G, NG, ENTRY, LAST = night.G, night.NG, night.EG["10:00"], night.NG - 1
STALE = 10                                                    # minutes without a fresh quote before a price is called old


def clock(g):
    t = 9 * 60 + 15 + int(G[g]); return f"{t // 60:02d}:{t % 60:02d}"


def session(day, src=SRC):
    """minute-end bid and ask with the minute each was last seen, and the index from put-call parity (as in the test)"""
    with np.load(os.path.join(src, f"opt_{day}.npz"), allow_pickle=True) as z:
        ix = np.minimum(np.arange(375) * 60 + 59, len(z["bid"]) - 1)
        b, a, p, K, e = z["bid"][ix].astype(float), z["ask"][ix].astype(float), z["ltp"][ix], z["K"].astype(float), str(z["expiry"])
    ok = (b > 0) & (a >= b); seen = np.where(ok, np.arange(375)[:, None, None], -1); np.maximum.accumulate(seen, axis=0, out=seen)
    b, a = (np.where(seen >= 0, np.take_along_axis(x, np.maximum(seen, 0), 0), np.nan) for x in (b, a))
    sp = np.full(375, np.nan); g = np.abs(p[:, :, 0] - p[:, :, 1])
    for m in np.flatnonzero(np.isfinite(g).any(1)):
        k = int(np.nanargmin(g[m])); sp[m] = K[k] + p[m, k, 0] - p[m, k, 1]
    f = np.where(np.isfinite(sp), np.arange(375), 0); np.maximum.accumulate(f, out=f)
    return dict(day=day, expiry=e, K=K, bid=b, ask=a, seen=seen, spot=sp[f])


def legs(up, k0):
    """(sign, strike, 0 call / 1 put)"""
    return [(s, k0 + d, c) for s, d, c in night.side(up)["credit 50/100"]]


def marks(S, L):
    """bid and ask of the legs at the day's five-minute marks; a strike that is not stored is rebuilt as in the test.
    -> bid, ask [marks x legs], stored?, old?"""
    K = S["K"]; mid, hw = ((S["bid"] + S["ask"]) / 2)[G], ((S["ask"] - S["bid"]) / 2)[G]; ks = [k for _, k, _ in L]
    A = np.arange(min(K[0], *ks) - 100, max(K[-1], *ks) + 101, 50.); on = np.isin(K, A)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); X, real, _, _ = night.rebuild(K[on], mid[:, on, 0], mid[:, on, 1], A)
    H = np.interp(X, night.GX, night.GY) / 2; ix = np.searchsorted(A, K[on]); h = hw[:, on]; H[:, ix] = np.where(np.isfinite(h), h, H[:, ix])
    j, c = [int(np.searchsorted(A, k)) for k in ks], [c for _, _, c in L]; age = np.full((NG, len(L)), 0)
    for n, (_, k, s) in enumerate(L):
        i = np.flatnonzero(K == k)
        if len(i): age[:, n] = G - S["seen"][G, i[0], s]
    return (X - H)[:, j, c], (X + H)[:, j, c], real[:, j, c], (age > STALE).any(1)


def enter(S):
    """the trade at 10:00, or the reason there is none"""
    m = int(G[ENTRY]); sp = S["spot"]; f = sp[np.isfinite(sp)]
    if S["day"] >= S["expiry"]: return None, "expiry day"
    if not len(f) or not np.isfinite(sp[m - 1]): return None, "no index price at 10:00"
    mv = sp[m - 1] - f[0]
    if not mv: return None, "Nifty unchanged since the open"
    k0 = S["K"][np.argmin(abs(S["K"] - sp[m - 1]))]; T = []
    for up in (mv > 0, mv < 0):
        L = legs(up, float(k0)); b, a, real, old = marks(S, L)
        if not real[ENTRY].all() or old[ENTRY]: return None, "no live price for a leg at 10:00"
        p = [float(a[ENTRY, n] if s > 0 else b[ENTRY, n]) for n, (s, _, _) in enumerate(L)]; q = night.Q
        T.append(dict(legs=[[s, k, "PE" if c else "CE"] for s, k, c in L], paid=p, premium=abs(sum(s * x for (s, _, _), x in zip(L, p))) * q))
    t = dict(day=S["day"], time=clock(ENTRY), expiry=S["expiry"], side="up" if mv > 0 else "down", nifty=round(float(sp[m - 1]), 2), moved=round(float(mv), 2), **T[0])
    return dict(t, opposite=T[1]), None


def money(S, L, paid):
    """rupees after charges at each mark if closed there; NaN where there is no price yet"""
    b, a, real, old = marks(S, [(s, k, int(c == "PE")) for s, k, c in L]); net = np.zeros(NG)
    for n, (s, _, _) in enumerate(L):
        x = np.maximum(b[:, n] if s > 0 else a[:, n], .05); p = paid[n] * night.Q; net += s * (x * night.Q - p) - night.fee(p, s > 0) - night.fee(x * night.Q, s < 0)
    return net, ~real.all(1), old


def follow(t, days):
    """walk one position through the sessions given (the entry session first). Sets result/exit when it is settled."""
    hit = False; end = None; t["marks"] = []
    for S in days:
        if S["day"] > t["expiry"]: break
        net, made, old = money(S, t["legs"], t["paid"]); first = ENTRY if S["day"] == t["day"] else 0
        for g in range(first, NG):
            if not np.isfinite(net[g]): continue
            last = S["day"] == t["expiry"] and g == LAST
            if hit or last:
                end = dict(exit_day=S["day"], exit_time=clock(g), result=round(float(net[g]), 2), why="loss reached the premium" if hit else "held to expiry",
                           rebuilt=bool(made[g]), old_price=bool(old[g])); break
            hit = S["day"] > t["day"] and net[g] <= -t["premium"]
        if end: t.update(end, _g=g); return t
        ok = np.flatnonzero(np.isfinite(net))
        if len(ok): t["marks"].append([S["day"], clock(ok[-1]), round(float(net[ok[-1]]), 2)])
    return t


def verdict(T):
    n = len(T); r = np.array([t["result"] for t in T]); o = [t["opposite"]["result"] for t in T]; q = np.maximum.accumulate(np.concatenate(([0.], np.cumsum(r))))
    fall = float((q - np.concatenate(([0.], np.cumsum(r)))).max())
    if fall >= FALL and n <= NEED: return "DROP: it fell Rs 50,000 from its highest point", fall
    if n < NEED: return f"counting: {n} of {NEED} trades", fall
    r, o = r[:NEED], o[:NEED]
    ok = r.sum() > 0 and r.sum() - r.max() > 0 and (r <= 0).sum() * 2 < NEED and r.sum() > sum(o)
    return ("PASS" if ok else "FAIL: drop it"), fall


def run(day=None, out=OUT, src=SRC, start=FROM):
    old = {}
    if os.path.exists(out):
        with open(out, encoding="utf-8") as f: old = json.load(f)      # a damaged record stops the step: it is never written over
    done = old.get("settled", []); lost = old.get("not_settled", []); prev = max(done + lost, key=lambda t: t["exit_day"], default=None)
    have = sorted(m[1] for m in (re.fullmatch(r"opt_(\d{4}-\d\d-\d\d)\.npz", n) for n in os.listdir(src)) if m)
    lo = prev["exit_day"] if prev else start; days = [d for d in have if d >= max(lo, start) and (day is None or d <= day)]
    asof = max(days + [old.get("asof") or ""]); skipped = {k: v for k, v in (old.get("no_trade") or {}).items() if k < lo}
    S = [session(d, src) for d in days]; free = (prev["exit_day"], prev["_g"]) if prev else ("", 0); now = None; wait = []
    for n, s in enumerate(S):
        if (s["day"], ENTRY) < free: continue                         # still in a trade at 10:00
        t, why = enter(s)
        if not t: skipped[s["day"]] = why; continue
        w = [x for x in S[n:] if x["day"] <= t["expiry"]]; o = follow({k: v for k, v in dict(t, **t["opposite"]).items() if k != "opposite"}, w); follow(t, w)
        if "result" not in o and asof >= t["expiry"] and o["marks"]: o["result"] = o["marks"][-1][2]        # its last price; the judged trade itself is never settled this way
        t["opposite"]["result"] = o.get("result"); t["sessions_missing"] = [d for d in weekdays(t["day"], min(t["expiry"], asof)) if d not in days]
        if "result" not in t and asof < t["expiry"]: now = t; break
        if "result" not in t: t.update(exit_day=t["expiry"], _g=LAST, why="no usable price at its end"); lost = lost + [t]
        elif wait or o.get("result") is None: wait = wait + [t]           # closed, but the opposite side still runs: shown, frozen once it has ended
        else: done = done + [t]
        free = (t["exit_day"], t["_g"])
    call, fall = verdict(done); shown = done + wait; r = [t["result"] for t in shown]
    d = dict(rule="sell 50 away, buy 100 further, behind the day's move at 10:00; to expiry, out when the loss reaches the premium; 2 lots", since=start, asof=asof or None, need=NEED,
             trades=len(r), lost=sum(x <= 0 for x in r), won=sum(x > 0 for x in r), net_rs=round(sum(r), 2), opposite_rs=round(sum(t["opposite"]["result"] for t in done), 2),
             deepest_fall_rs=round(fall, 2), verdict=call, open=now, closed_waiting=wait, settled=done, not_settled=lost, no_trade=skipped,
             sessions_without_recording=[x for x in weekdays(start, asof) if x not in have] if asof else [])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for p, x in ((out, json.dumps(d, indent=1)), (out[:-5] + ".md", text(d))):
        with open(p + ".tmp", "w", encoding="utf-8") as f: f.write(x)
        fsutil.replace(p + ".tmp", p)
    return d


def weekdays(a, z):
    x, z, o = date.fromisoformat(a), date.fromisoformat(z), []
    while x <= z:
        if is_trading_day(x): o.append(x.isoformat())
        x += timedelta(1)
    return o


def text(d):
    L = lambda t: " / ".join(f"{'bought' if s > 0 else 'sold'} {k:.0f} {c} at {p:.2f}" for (s, k, c), p in zip(t["legs"], t["paid"]))
    o = ["# Overnight rule on paper (docs/248)", "", f"Sessions from {d['since']}" + (f" to {d['asof']}" if d['asof'] else "; none recorded yet") + ". Paper only: no account trades it.", "",
         f"**{d['lost']} lost, {d['won']} won, Rs {d['net_rs']:+,.0f}** after charges, 2 lots. Opposite side at the same moments: Rs {d['opposite_rs']:+,.0f}.",
         f"Deepest fall Rs {d['deepest_fall_rs']:,.0f}. Verdict: {d['verdict']}.", ""]
    t = d["open"]
    if t:
        m = t["marks"][-1] if t["marks"] else None; o += [f"Open since {t['day']} {t['time']}, expiry {t['expiry']}: {L(t)}. Premium Rs {t['premium']:,.0f}." +
            (f" If closed at {m[0]} {m[1]}: Rs {m[2]:+,.0f}." if m else ""), ""]
    T = d["settled"] + d["closed_waiting"]
    if T:
        o += ["| Opened | Trade | Closed | Why | Rupees | Note |", "|---|---|---|---|---|---|"]
        for t in reversed(T):
            note = ", ".join(n for n, x in (("price rebuilt", t["rebuilt"]), ("old price", t["old_price"]), ("sessions missing: " + " ".join(t["sessions_missing"]), t["sessions_missing"])) if x)
            o.append(f"| {t['day']} {t['time']} | {L(t)} | {t['exit_day']} {t['exit_time']} | {t['why']} | {t['result']:+,.0f} | {note} |")
    for t in d["not_settled"]: o.append(f"\nNot settled, no price at its end: trade of {t['day']}, expiry {t['expiry']}.")
    if d["sessions_without_recording"]: o.append("\nSessions without a recording: " + ", ".join(d["sessions_without_recording"]) + ".")
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    d = run(sys.argv[1] if len(sys.argv) > 1 else None); print(text(d))
