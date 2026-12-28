"""Task K step 2: true cost of the pair's live trades, and entry patience. Reads K/paths/ only. No apex imports.
py -3.13 -I sim.py  -> trades.csv, variants.csv, tables.md
Sweep, whole-lot sizing and charges follow apex/engine/truefill.py + summit_entry.py; exits follow paper.check_exit."""
import csv, glob, json, math, os, statistics as st, sys
from datetime import datetime, timezone, timedelta
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); IST = timezone(timedelta(hours=5, minutes=30))
LOT, FREEZE, START = 65, (1800 // 65) * 65, 100000.0
TGT, STOP, HOLD, EXIT_LAG = 20.0, 10.0, 1800.0, 1.0


def fees(q, value, buy):
    sv = 20 * -(-q // FREEZE) + value * .0003563
    return 1.18 * sv + value * (.00003 if buy else .0015)


class T:
    def __init__(s, p):
        z = np.load(p); s.q = z["q"]; s.d = z["d"]; s.__dict__.update(json.loads(str(z["meta"])))
        s.trig = s.trigger_t or s.t_in
        ok = np.isfinite(s.q[:, 2]) & np.isfinite(s.q[:, 4]) & (s.q[:, 2] > 0) & (s.q[:, 4] >= s.q[:, 2])
        s.q = s.q[ok]; s.qt = s.q[:, 0]; s.dt = s.d[:, 0]
        # the total-volume field refreshes only about once a minute, so a new trade is read from last price / last quantity
        s.newprint = np.r_[True, (np.diff(s.q[:, 1]) != 0) | (np.diff(s.q[:, 6]) != 0)]
        s.fresh = np.r_[0, 1 + np.flatnonzero((np.diff(s.q[:, 2:6], axis=0) != 0).any(1))]   # rows where bid/ask changed
        m = datetime.fromtimestamp(s.t_in, IST).replace(hour=15, minute=0, second=0, microsecond=0)
        s.t1500 = m.timestamp()

    def at(s, t):
        i = int(np.searchsorted(s.qt, t, "right")) - 1
        return max(i, 0)

    def mkt(s, t):
        """the moment a market order is priced: now, or (QUOTE = "next") at the first bid/ask refresh after now, 5 s at most"""
        if QUOTE != "next": return t
        k = np.searchsorted(s.qt[s.fresh], t, "right")
        return min(s.qt[s.fresh[k]], t + 5) if k < len(s.fresh) else t

    def mkt2(s, t):
        k = np.searchsorted(s.qt[s.fresh], t, "right"); return min(s.qt[s.fresh[k]], t + 5) if k < len(s.fresh) else t

    def ladder(s, t, q, buy):
        """whole quantity through the visible book at t; (price, basis)"""
        i = s.at(t); top = s.q[i, 4 if buy else 2]; sz = s.q[i, 5 if buy else 3]
        j = int(np.searchsorted(s.dt, t, "right")) - 1
        if j >= 0 and t - s.dt[j] <= 5:
            lv = s.d[j, 1:].reshape(5, 4); left, tot, last = q, 0., None
            for r in lv:
                p, n = (r[2], r[3]) if buy else (r[0], r[1])
                if not (np.isfinite(p) and p > 0 and np.isfinite(n) and n >= 1): break
                if last is None:
                    if abs(p - top) > .011: break
                    n = min(n, sz)
                k = min(left, n); tot += k * p; left -= k; last = p
                if left <= 0: return tot / q, "sweep"
        return float(top), "touch"

    def buy(s, t, cash, limit=None):
        """(qty, price, fee, basis): the largest whole-lot order the cash pays for, charges included"""
        px = limit if limit else s.q[s.at(t), 4]
        lots = int(cash // (px * LOT))
        while lots > 0:
            q = lots * LOT; p, b = (limit, "limit") if limit else s.ladder(s.mkt(t), q, True)
            if q * p + fees(q, q * p, True) <= cash: return q, p, fees(q, q * p, True), b
            lots -= 1
        return None

    def own_exit(s, t0, px):
        """apex_edge: +20 / -10 % of px on the last price, 30 min, or 15:00; sold EXIT_LAG s after the reading"""
        end = min(t0 + HOLD, s.t1500)
        a, b = np.searchsorted(s.qt, [t0, end], "right")
        r = 100 * (s.q[a:b, 1] / px - 1); k = np.flatnonzero((r >= TGT) | (r <= -STOP))
        if len(k):
            return s.qt[a + k[0]] + EXIT_LAG, "TARGET" if r[k[0]] > 0 else "STOP"
        return end, "TIME"


def load():
    ts = [T(p) for p in sorted(glob.glob(os.path.join(H, "paths", "*.npz")))]
    return sorted(ts, key=lambda t: (t.trig, t.book != "apex_edge"))


def entry(t, v):
    """(fill time, limit price or None) or None when nothing is bought. v = (kind, x, wait, chase)"""
    kind, x, w, chase = v
    if kind == "now": return t.t_in, None
    end = t.trig + w
    if kind == "wait": return (max(end, t.t_in), None) if end < t.t_out else None
    i0 = t.at(t.t_in)
    if kind == "limit": L = t.q[t.at(t.trig), 4] * (1 - x / 100)
    elif kind == "bid": L = t.q[i0, 2]
    else: L = (t.q[i0, 2] + t.q[i0, 4]) / 2
    L = math.floor(L / .05 + 1e-6) * .05
    if t.q[i0, 4] <= L + 1e-6: return t.t_in, None                  # already cheaper than the limit: buy the ask
    stop = min(end, t.t_out)
    a, b = np.searchsorted(t.qt, [t.t_in, stop], "right")
    Q = t.q[a:b]
    hit = (Q[:, 4] <= L + 1e-6)
    if FILL != "ask": hit |= (Q[:, 1] < L - 1e-6 if FILL == "through" else Q[:, 1] <= L + 1e-6) & t.newprint[a:b]
    k = np.flatnonzero(hit)
    if len(k): return t.qt[a + k[0]], L
    return (end, None) if chase and end < t.t_out else None


FILL = "through"; QUOTE = "now"


def play(t, v, cash, exits):
    """one signal: dict or None. exits: 'rec' = the book's recorded sale time for both books; 'own' = apex_edge's
    +20/-10/30 min counted from the account's own price, spot_orb45 at its recorded time"""
    e = entry(t, v)
    if e is None: return None
    te, L = e; o = t.buy(te, cash, L)
    if o is None: return None
    q, p, f, b = o
    if exits == "own" and t.book == "apex_edge": tx, why = t.own_exit(te, p)
    else: tx, why = t.t_out, "REC"
    s, sb = t.ladder(t.mkt(tx), q, False)
    net = (s - p) * q - f - fees(q, s * q, False)
    return dict(t=t, te=te, tx=tx, q=q, buy=p, sell=s, fee=f + fees(q, s * q, False), net=net, ret=100 * net / cash, cash=cash, why=why, bb=b, sb=sb,
                gap=tx - t.qt[t.at(tx)])


def account(ts, v, exits, pend=True):
    """all-in, one position at a time, fresh 1 lakh each morning. {day: [trades]}"""
    out = {d: [] for d in DAYS}; free = {}; cash = {}
    for t in ts:
        if t.t_in < free.get(t.day, 0): continue
        c = cash.get(t.day, START); r = play(t, v, c, exits)
        if r is None:
            if pend: free[t.day] = min(t.trig + v[2], t.t_out)     # the unfilled order kept the account busy
            continue
        out[t.day].append(r); cash[t.day] = c + r["net"]; free[t.day] = r["tx"]
    return out


def score(o, days=None):
    days = days or DAYS
    f = {d: math.prod(1 + r["ret"] / 100 for r in o[d]) for d in days}
    return dict(lose=sum(x < 1 - 1e-9 for x in f.values()), win=sum(x > 1 + 1e-9 for x in f.values()), n=sum(len(o[d]) for d in days),
                won=sum(r["net"] > 0 for d in days for r in o[d]), sum=sum(r["ret"] for d in days for r in o[d]),
                comp=START * math.prod(f.values()), f=f)


NAMES = {}
V = [("now", 0, 0, 0)]; NAMES[V[0]] = "buy at once"
for ch in (0, 1):
    for x in (1, 2, 3, 5):
        for w in (30, 60, 180):
            v = ("limit", x, w, ch); V.append(v); NAMES[v] = f"limit {x} % lower, {w} s, " + ("then buy anyway" if ch else "else skip")
for w in (5, 15, 30): V.append(("wait", 0, w, 1)); NAMES[V[-1]] = f"wait {w} s, then buy"
for k in ("bid", "mid"):
    for ch in (0, 1):
        for w in (30, 60, 180):
            v = (k, 0, w, ch); V.append(v); NAMES[v] = f"rest at the {k}, {w} s, " + ("then buy anyway" if ch else "else skip")
DAYS = []


def main():
    global FILL, QUOTE
    ts = load(); DAYS[:] = sorted({t.day for t in ts}); out = []; w = out.append
    ALLD = json.load(open(os.path.join(H, "days.json"))) if os.path.exists(os.path.join(H, "days.json")) else DAYS
    DAYS[:] = ALLD if len(ALLD) > len(DAYS) and len(sys.argv) < 2 else DAYS
    # --- sanity
    g = {k: [] for k in ("entry", "entry_bid", "entry_ask", "exit", "exit_bid", "exit_ask")}
    for t in ts:
        for k, tt, c in (("entry", t.t_in, 1), ("entry_bid", t.t_in, 2), ("entry_ask", t.t_in, 4), ("exit", t.t_out, 1), ("exit_bid", t.t_out, 2), ("exit_ask", t.t_out, 4)):
            if getattr(t, k): g[k].append((abs(t.q[t.at(tt), c] / getattr(t, k) - 1) * 100, t.day, t.time_in, getattr(t, k), t.q[t.at(tt), c]))
    w("### Tape against journal, at the exact fill moment (% gap)\n")
    for k, x in g.items():
        w(f"- {k}: n {len(x)}, exact {sum(a[0] < .01 for a in x)}, median {st.median(a[0] for a in x):.2f}, worst {max(x)}")
    lead = []; gaps = []
    for t in ts:
        gaps += list(np.diff(t.qt[t.fresh])); lead.append((100 * (t.q[t.at(t.mkt2(t.t_in)), 4] / t.q[t.at(t.t_in), 4] - 1), 100 * (t.q[t.at(t.mkt2(t.t_out)), 2] / t.q[t.at(t.t_out), 2] - 1), t.book))
    w(f"\nbid/ask refresh gap: median {np.median(gaps):.2f} s, 90th pct {np.percentile(gaps, 90):.2f} s")
    for bk in ("apex_edge", "spot_orb45"):
        x = np.array([l[:2] for l in lead if l[2] == bk]); w(f"{bk}: ask one refresh after the buy {x[:,0].mean():+.3f} %, bid one refresh after the sale {x[:,1].mean():+.3f} % (means, n {len(x)})")
    # --- true cost on the baseline trades
    base = account(ts, V[0], "rec"); B = [r for d in DAYS for r in base[d]]
    ow = csv.writer(open(os.path.join(H, "trades.csv"), "w", newline=""))
    ow.writerow("day book time_in key reason rule_entry rule_exit rule_ret qty trig_ask bid ask paid buy_basis sold sell_basis entry_cost_pct exit_cost_pct charges_pct net_ret".split())
    C = []
    for r in B:
        t = r["t"]; i = t.at(t.t_in)
        c = (100 * (r["buy"] / t.entry - 1), 100 * (t.exit - r["sell"]) / t.entry, 100 * r["fee"] / (r["q"] * r["buy"]))
        rr = 100 * (t.exit / t.entry - 1); C.append((*c, rr, r["ret"], 100 * (t.q[i, 4] / t.q[i, 2] - 1)))
        ow.writerow([t.day, t.book, t.time_in, t.key[10:], t.reason, t.entry, t.exit, f"{rr:.2f}", r["q"], t.q[t.at(t.trig), 4], t.q[i, 2], t.q[i, 4], f"{r['buy']:.2f}", r["bb"],
                     f"{r['sell']:.2f}", r["sb"], *(f"{x:.2f}" for x in c), f"{r['ret']:.2f}"])
    C = np.array(C)
    w(f"\n### True cost, {len(B)} trades (baseline, recorded exits)\n")
    w("entry over rule %, exit under rule %, charges %, rule return %, net return %, spread at buy %")
    w("mean " + " ".join(f"{x:+.3f}" for x in C.mean(0)) + "\nmedian " + " ".join(f"{x:+.3f}" for x in np.median(C, 0)) + "\nsum " + " ".join(f"{x:+.1f}" for x in C.sum(0)))
    w(f"rows with paid under rule {int((C[:,0]<0).sum())}, over {int((C[:,0]>0).sum())}")
    for bk in ("apex_edge", "spot_orb45"):
        m = np.array([r["t"].book == bk for r in B]); w(f"{bk} n {m.sum()} mean " + " ".join(f"{x:+.3f}" for x in C[m].mean(0)))
    w(f"basis buy {[(b, sum(r['bb'] == b for r in B)) for b in ('sweep', 'touch')]} sell {[(b, sum(r['sb'] == b for r in B)) for b in ('sweep', 'touch')]}")
    rule = {d: [dict(ret=100 * (r["t"].exit / r["t"].entry - 1), net=r["t"].exit - r["t"].entry) for r in base[d]] for d in DAYS}
    for nm, o in (("rule", rule), ("net", base)):
        s = score(o); w(f"{nm}: losing days {s['lose']} winning {s['win']} trades {s['n']} won {s['won']} sum {s['sum']:+.1f} comp {s['comp']:,.0f}")
    # --- variants
    h1, h2 = DAYS[:15], DAYS[15:]; vt = csv.writer(open(os.path.join(H, "variants.csv"), "w", newline=""))
    vt.writerow("fill exits variant losing_days winning_days trades won sum_pct comp half1 half2 lose1 lose2 filled_of_base missed_win missed_win_pct avoided_loss avoided_loss_pct better_entry_pct_on_filled days_better days_worse".split())
    for FILL, QUOTE in (("through", "now"), ("touch", "now"), ("through", "next")):
        for ex in ("own", "rec"):
            R = {v: account(ts, v, ex) for v in V}; S = {v: score(R[v]) for v in V}
            b0 = S[V[0]]; b_sig = [r["t"] for d in DAYS for r in R[V[0]][d]]
            b_ret = {id(t): play(t, V[0], START, ex)["ret"] for t in b_sig}; b_px = {id(t): play(t, V[0], START, ex)["buy"] for t in b_sig}
            w(f"\n### fill rule {FILL}, market orders priced {QUOTE}, exits {ex}\n")
            w("| entry | losing days | trades | won | sum % | 1 lakh | first half | second half | winners missed (their %) | losers avoided (their %) | bought cheaper by % (filled) | days better/worse |\n|" + "---|" * 12)
            for v in V:
                s = S[v]; mw = al = 0; mwp = alp = 0.; imp = []
                for t in b_sig:                                    # signal by signal, on the baseline's own trades
                    r = play(t, v, START, ex)
                    if r: imp.append(100 * (1 - r["buy"] / b_px[id(t)]))
                    elif b_ret[id(t)] > 0: mw += 1; mwp += b_ret[id(t)]
                    else: al += 1; alp += b_ret[id(t)]
                a, b = score(R[v], h1), score(R[v], h2)
                bt = sum(s["f"][d] > b0["f"][d] + 1e-9 for d in DAYS); ws = sum(s["f"][d] < b0["f"][d] - 1e-9 for d in DAYS)
                w(f"| {NAMES[v]} | {s['lose']} | {s['n']} | {s['won']} | {s['sum']:+.1f} | {s['comp']:,.0f} | {a['comp']:,.0f} ({a['lose']}) | {b['comp']:,.0f} ({b['lose']}) | {mw} ({mwp:+.0f}) | {al} ({alp:+.0f}) | {np.mean(imp):+.2f} | {bt}/{ws} |")
                vt.writerow([FILL + "/" + QUOTE, ex, NAMES[v], s["lose"], s["win"], s["n"], s["won"], f"{s['sum']:.1f}", f"{s['comp']:.0f}", f"{a['comp']:.0f}", f"{b['comp']:.0f}", a["lose"], b["lose"],
                             len(imp), mw, f"{mwp:.1f}", al, f"{alp:.1f}", f"{np.mean(imp):.3f}", bt, ws])
            # leave one day out
            for crit in ("comp", "lose"):
                key = (lambda v, dd: math.prod(S[v]["f"][d] for d in dd)) if crit == "comp" else (lambda v, dd: (-sum(S[v]["f"][d] < 1 - 1e-9 for d in dd), math.prod(S[v]["f"][d] for d in dd)))
                f = []; picks = {}
                for d in DAYS:
                    c = max(V, key=lambda v: key(v, [x for x in DAYS if x != d])); f.append(S[c]["f"][d]); picks[NAMES[c]] = picks.get(NAMES[c], 0) + 1
                w(f"\nleave one day out by {crit}: losing {sum(x < 1 - 1e-9 for x in f)}, 1 lakh -> {START * math.prod(f):,.0f}; picks {picks}")
                for A, Bb, nm in ((h1, h2, "chosen on first half, run on second"), (h2, h1, "chosen on second half, run on first")):
                    c = max(V, key=lambda v: key(v, A)); s = score(R[c], Bb); z = score(R[V[0]], Bb)
                    w(f"{nm} by {crit}: {NAMES[c]}: {s['comp']:,.0f} losing {s['lose']} against buy-at-once {z['comp']:,.0f} losing {z['lose']}")
            w(f"variants above buy-at-once: {sum(S[v]['comp'] > b0['comp'] for v in V[1:])} of {len(V) - 1}; with fewer losing days {sum(S[v]['lose'] < b0['lose'] for v in V[1:])}, more {sum(S[v]['lose'] > b0['lose'] for v in V[1:])}")
            g_ = [(r["gap"], r["t"].day, r["t"].time_in) for v in V for d in DAYS for r in R[v][d] if r["gap"] > 10]
            w(f"sales priced on a quote older than 10 s: {sorted(set(g_), reverse=True)[:6]}")
    open(os.path.join(H, "tables.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    main()
