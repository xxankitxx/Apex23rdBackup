"""a01, 15 Dec 2026: facts known just before each book's trigger, for every trade of the 120 books on the 36 days,
and the next trade's average return / win share by bucket of each fact on the first 18 days, last 18 days, 10 live days.
Writes facts.pkl (one row per trade), facts_tables.json and prints tables. Nothing after the trigger second is used in a fact.
    APEX_PORT=8981 py -3.13 facts.py"""
import sys, json, os, pickle, heapq, time
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
from apex.engine import conductor as cond
HERE = os.path.dirname(os.path.abspath(__file__))
print("v4 from", cond.REGIME_V4_FROM, "noise from", getattr(cond, "REGIME_NOISE_FROM", None), "same side from", cond.SAME_SIDE_FROM, flush=True)


def family(b):
    if "c20_9" in b: return "Leader"
    if "_ctl" in b: return "Control"
    if b == "apex_edge" or b.startswith("edge_"): return "Pullback"
    if b.startswith("spot_orb"): return "OpeningRange"
    if "fade" in b: return "Fade"
    if b.startswith("p02_") or b.startswith("p05_"): return "Forecast"
    if b.startswith("t28_"): return "t28"
    return "Other"


def build():
    rows = []
    hist_day = {b: [] for b in K.BOOKS}      # per earlier day: (day %, trades, wins) ; None when the book did not trade
    hist_w = {b: [0, 0] for b in K.BOOKS}    # wins, trades over all earlier days
    for d in K.DAYS:
        ts = K.trades(d)
        open_h = []                          # heap of (_out, seq, trade) for trades triggered and not yet finished
        g, n_fin, last, streak = {}, {}, {}, {}
        all_w = all_n = 0; side_w = {"CE": 0, "PE": 0}; side_n = {"CE": 0, "PE": 0}; fam_g = {}
        fam_wn = {}
        day_stats = {}
        for i, t in enumerate(ts):
            now = t["_tr"]
            while open_h and open_h[0][0] < now:             # finished strictly before now
                _, _, u = heapq.heappop(open_h)
                b = u["book"]; r = float(u["ret_pct"]); w = r > 0
                g[b] = g.get(b, 1.0) * (1 + r / 100.0); n_fin[b] = n_fin.get(b, 0) + 1; last[b] = w
                s = streak.get(b, 0); streak[b] = (s + 1 if s > 0 else 1) if w else (s - 1 if s < 0 else -1)
                all_n += 1; all_w += w; side_n[u["rr"]] += 1; side_w[u["rr"]] += w
                f = family(b); fw = fam_wn.setdefault(f, [0, 0, 0.0]); fw[0] += w; fw[1] += 1; fw[2] += r
            b = t["book"]; f = family(b)
            same = len({u["book"] for _, _, u in open_h if u["rr"] == t["rr"] and u["book"] != b})
            opp = len({u["book"] for _, _, u in open_h if u["rr"] != t["rr"] and u["book"] != b})
            pnl = 100.0 * (g[b] - 1.0) if b in g else None
            if b in g:
                better = sum(1 for x, v in g.items() if v > g[b]); rank = better + 1; nrank = len(g)
            else:
                rank = nrank = None
            hd = hist_day[b]
            def prev(k):
                xs = hd[-k:]
                if len(xs) < k: return None
                return sum((x[0] if x else 0.0) for x in xs)
            hw = hist_w[b]
            fw = fam_wn.get(f)
            sec = now - (int(now) // 86400) * 86400  # UTC seconds of day
            ist_min = ((sec + 19800) % 86400) / 60.0
            rows.append({"day": d, "book": b, "fam": f, "tr": now, "side": t["rr"], "ret": float(t["ret_pct"]), "win": float(t["ret_pct"]) > 0,
                         "mins": ist_min - 555.0,                         # minutes after 09:15
                         "pnl_today": pnl, "n_fin": n_fin.get(b, 0), "last": last.get(b), "streak": streak.get(b, 0),
                         "rank": rank, "rank_share": (rank / nrank) if rank else None, "top5": (rank <= 5) if rank else None,
                         "yday": (hd[-1][0] if hd and hd[-1] else None) if hd else None, "yday_traded": bool(hd and hd[-1]),
                         "p3": prev(3), "p5": prev(5), "p10": prev(10),
                         "wr_prev": (hw[0] / hw[1]) if hw[1] >= 10 else None,
                         "same": same, "opp": opp, "net_same": same - opp, "open_any": same + opp,
                         "all_wr_today": (all_w / all_n) if all_n >= 10 else None,
                         "side_wr_today": (side_w[t["rr"]] / side_n[t["rr"]]) if side_n[t["rr"]] >= 5 else None,
                         "other_side_wr_today": (side_w["PE" if t["rr"] == "CE" else "CE"] / side_n["PE" if t["rr"] == "CE" else "CE"]) if side_n["PE" if t["rr"] == "CE" else "CE"] >= 5 else None,
                         "fam_wr_today": (fw[0] / fw[1]) if fw and fw[1] >= 3 else None,
                         "fam_avg_today": (fw[2] / fw[1]) if fw and fw[1] >= 3 else None,
                         "dte": (t.get("weather_trig") or {}).get("dte"), "expiry_day": (t.get("weather_trig") or {}).get("expiry_day")})
            heapq.heappush(open_h, (t["_out"], i, t))
            ds = day_stats.setdefault(b, [1.0, 0, 0]); ds[0] *= 1 + float(t["ret_pct"]) / 100.0; ds[1] += 1; ds[2] += float(t["ret_pct"]) > 0
        for b in K.BOOKS:                    # the day is over: it becomes history for the next day
            ds = day_stats.get(b)
            hist_day[b].append((100.0 * (ds[0] - 1.0), ds[1], ds[2]) if ds else None)
            if ds: hist_w[b][0] += ds[2]; hist_w[b][1] += ds[1]
    return rows


NUM = ["mins", "pnl_today", "n_fin", "streak", "rank", "rank_share", "yday", "p3", "p5", "p10", "wr_prev", "same", "opp", "net_same",
       "all_wr_today", "side_wr_today", "other_side_wr_today", "fam_wr_today", "fam_avg_today", "dte"]
CAT = ["fam", "last", "top5", "side", "expiry_day", "yday_traded"]


def edges(vals, q=5):
    v = sorted(vals); n = len(v)
    e = sorted({v[int(n * k / q)] for k in range(1, q)})
    return e


def bucket(x, e):
    if x is None: return "none"
    k = sum(x >= c for c in e)
    lo = "-inf" if k == 0 else f"{e[k-1]:.4g}"; hi = "+inf" if k == len(e) else f"{e[k]:.4g}"
    return f"{k}: [{lo}, {hi})"


def stat(rs):
    if not rs: return None
    n = len(rs); days = {}
    for r in rs: days.setdefault(r["day"], []).append(r["ret"])
    dm = [sum(v) / len(v) for v in days.values()]
    return {"n": n, "avg": round(sum(r["ret"] for r in rs) / n, 3), "win": round(100.0 * sum(r["win"] for r in rs) / n, 1),
            "days": len(days), "day_avg": round(sum(dm) / len(dm), 3), "days_up": sum(x > 0 for x in dm)}


def tables(rows, label):
    S = {"first18": set(K.H1), "last18": set(K.H2), "live10": set(K.LIVE), "last18_not_live": set(K.H2) - set(K.LIVE)}
    h1 = [r for r in rows if r["day"] in S["first18"]]
    out = {}
    for fact in NUM + CAT:
        if fact in NUM:
            vals = [r[fact] for r in h1 if r[fact] is not None]
            if len(vals) < 50: continue
            e = edges(vals); key = lambda r, e=e, fact=fact: bucket(r[fact], e)
        else:
            key = lambda r, fact=fact: str(r[fact])
        tab = {}
        for sname, ds in S.items():
            grp = {}
            for r in rows:
                if r["day"] in ds: grp.setdefault(key(r), []).append(r)
            for k, rs in grp.items(): tab.setdefault(k, {})[sname] = stat(rs)
        out[fact] = tab
    # verdict: best and worst bucket by first-18 average return (>= 30 trades there, 'none' left out for the verdict)
    verd = {}
    for fact, tab in out.items():
        c = {k: v for k, v in tab.items() if k != "none" and v.get("first18") and v["first18"]["n"] >= 30}
        if len(c) < 2: continue
        hi = max(c, key=lambda k: c[k]["first18"]["avg"]); lo = min(c, key=lambda k: c[k]["first18"]["avg"])
        v = {"good": hi, "bad": lo}
        ok = True
        for s in ("first18", "last18", "live10", "last18_not_live"):
            a, b = c[hi].get(s), c[lo].get(s)
            if not a or not b: v[s] = None; ok = ok and s == "last18_not_live"; continue
            v[s] = {"d_avg": round(a["avg"] - b["avg"], 3), "d_win": round(a["win"] - b["win"], 1), "d_dayavg": round(a["day_avg"] - b["day_avg"], 3), "n_good": a["n"], "n_bad": b["n"]}
            if s != "last18_not_live": ok = ok and v[s]["d_avg"] > 0 and v[s]["d_win"] > 0
        v["same_way_all_three"] = ok
        verd[fact] = v
    print(f"\n================ {label}: {len(rows)} trades ================")
    for fact, tab in out.items():
        print(f"\n-- {fact}" + (f"   verdict: {'SAME WAY' if verd[fact]['same_way_all_three'] else 'not consistent'}  good={verd[fact]['good']} bad={verd[fact]['bad']}" if fact in verd else ""))
        for k in sorted(tab):
            parts = []
            for s in ("first18", "last18", "live10", "last18_not_live"):
                x = tab[k].get(s)
                parts.append(f"{s[:7]} n{x['n']:6d} avg{x['avg']:+7.2f} win{x['win']:5.1f} dayavg{x['day_avg']:+6.2f} up{x['days_up']:2d}/{x['days']:2d}" if x else f"{s[:7]} -".ljust(58))
            print(f"   {k:24s} " + " | ".join(parts))
    return {"tables": out, "verdict": verd}


if __name__ == "__main__":
    t0 = time.time(); rows = build(); print("rows", len(rows), round(time.time() - t0, 1), "s", flush=True)
    pickle.dump(rows, open(os.path.join(HERE, "facts.pkl"), "wb"))
    res = {"all_120_books": tables(rows, "ALL 120 BOOKS"),
           "todays_four": tables([r for r in rows if r["book"] in K.FOUR], "TODAY'S FOUR (each book alone on paper)"),
           "no_clones": None}
    # one row per (day, family, trigger minute, side): clones of one idea firing together count once
    seen, uniq = set(), []
    for r in rows:
        k = (r["day"], r["fam"], int(r["tr"] // 60), r["side"])
        if k not in seen: seen.add(k); uniq.append(r)
    res["no_clones"] = tables(uniq, "ONE PER FAMILY, SIDE AND MINUTE (clones counted once)")
    json.dump(res, open(os.path.join(HERE, "facts_tables.json"), "w"), indent=1, default=str)
    print("\n\n===== VERDICTS =====")
    for pop in res:
        print("\n", pop)
        for fact, v in res[pop]["verdict"].items():
            f = lambda s: (f"{v[s]['d_avg']:+6.2f}/{v[s]['d_win']:+5.1f}" if v.get(s) else "   -   ")
            print(f"  {fact:20s} {'YES' if v['same_way_all_three'] else 'no ':3s} good {v['good']:22s} bad {v['bad']:22s} H1 {f('first18')} H2 {f('last18')} live {f('live10')} H2notlive {f('last18_not_live')}")
    print("done", round(time.time() - t0, 1), "s")
