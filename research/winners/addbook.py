"""1 Dec (evening), step 1 of the improvement plan: which OTHER book, added to the account's pool, makes it more money.

The account from 2 Dec (V4) mirrors c20_9y, spot_orb45 and apex_edge and is flat much of the day. Every other book
the engine runs (about 110, the shadow accounts left out) is tried here in two ways:
  ADD      the three keep their places, the candidate is the fourth (it gets the account only when it is free)
  REPLACE  for the c20 family only: the candidate takes c20_9y's place as the first book
No replay: apex/conductor/account_sim walks the books' recorded trades. The three keep the engine's own admission
rule (regime_admit, V4 on every day); the candidate trades as itself.

Two records: the doc 119 replay (26 days, today's code, every book every day) and the live record (real fills; a
book counts only on days it existed). A candidate is marked only if it adds in BOTH halves of the replay days AND on
the live record. With this many candidates some pass by luck: random_entry (a coin-flip book) is the yardstick, and
the count that pass is set beside the count a shuffle of each candidate's days lets through.

    py -3.13 research/winners/addbook.py            -> out/addbook.txt, out/addbook.json"""
import copy
import glob
import json
import os
import random
import sys

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apex.conductor import account_sim as AS                              # noqa: E402
from apex.engine import conductor as cond, rules                          # noqa: E402
import pools                                                              # noqa: E402  (V4 on every day, two refusals off)

OUT = pools.OUT
THREE = ("c20_9y", "spot_orb45", "apex_edge")
REG = rules.register_rules()
COST = 0.25                                                               # rough charges, % of the premium, a round trip


def book_names(J):
    return [k for k, v in J.items() if isinstance(v, dict) and isinstance(v.get("trades"), list)
            and not k.startswith("conductor") and k != "RAW"]


def load(kind):
    days = {}
    if kind == "replay":
        R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
        files = [(d, os.path.join(ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json"))
                 for d in sorted(R["days"]) if d != "2026-10-19"]
    else:
        files = [(os.path.basename(p)[:10], p) for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json")))]
    for d, p in files:
        try:
            J = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not all(isinstance(J.get(b), dict) for b in THREE):
            continue
        days[d] = {b: {"trades": [t for t in J[b]["trades"] if t.get("exit") is not None and t.get("strike") is not None
                                  and t.get("rr") in ("CE", "PE")]} for b in book_names(J)}
    return days


def admit_for(day):
    def admit(trig, m, t, closed, books):
        if m["book"] in ("spot_orb45", "apex_edge"):
            return cond.regime_admit(day, m, t, closed=closed, now_s=trig)
        if "c20" in m["book"]:                                            # a leader, c20_9y or its stand-in: the rule the
            return cond.regime_admit(day, {"book": cond.REGIME_V4_LEAD}, t, closed=closed, now_s=trig)   # live leader gets
        return None
    return admit


def account(day, books, names, src_day=None):
    """the account's day with `names` as the pool, in that order. src_day: {book: other day's books} is not used;
    kept simple: books is this day's {book: {"trades"}}."""
    mem = [{"book": n, "tier": 1} for n in names]
    r = AS.simulate_day(day, copy.deepcopy({n: books[n] for n in names if n in books}), mem,
                        {n: i for i, n in enumerate(names)}, reg=REG, admit=admit_for(day))
    return r


def own(books, n):
    c = 1.0
    for t in books.get(n, {}).get("trades", []):
        c *= 1.0 + float(t["ret_pct"]) / 100.0
    return 100.0 * (c - 1.0)


def study(days, cands, mode):
    """{cand: dict(per-day account %, taken trades of the candidate, ...)}; base = the three."""
    base = {d: account(d, b, THREE) for d, b in days.items()}
    out = {}
    for x in cands:
        names = THREE + (x,) if mode == "add" else (x,) + THREE[1:]
        dd = [d for d in days if x in days[d]]
        if not dd:
            continue
        rows = {d: account(d, days[d], names) for d in dd}
        mine = [t for d in dd for t in rows[d]["trades"] if t["src"] == x]
        out[x] = dict(days=dd, acc={d: rows[d]["ret_day_pct"] for d in dd}, base={d: base[d]["ret_day_pct"] for d in dd},
                      n=sum(rows[d]["n"] for d in dd), n_base=sum(base[d]["n"] for d in dd),
                      took=len(mine), took_won=sum(float(t["ret_pct"]) > 0 for t in mine),
                      took_sum=sum(float(t["ret_pct"]) for t in mine),
                      own={d: own(days[d], x) for d in dd}, own_n=sum(len(days[d][x]["trades"]) for d in dd))
    return base, out


def halves(dd):
    h = len(dd) // 2
    return set(dd[:h]), set(dd[h:])


def summ(r):
    dd = r["days"]; a, b = halves(dd)
    ch = {d: r["acc"][d] - r["base"][d] for d in dd}
    return dict(tot=sum(r["acc"].values()), ch=sum(ch.values()), ch1=sum(ch[d] for d in a), ch2=sum(ch[d] for d in b),
                worst=min(r["acc"].values()), up=sum(v > 0.05 for v in ch.values()), dn=sum(v < -0.05 for v in ch.values()),
                own=sum(r["own"].values()), net=sum(ch.values()) - COST * (r["n"] - r["n_base"]))


def shuffle_pass(days, cands, rounds=20, seed=7):
    """how many candidates would 'add in both halves' if each candidate's days were dealt to other days: its trades
    keep their clock times and results, but land on a day they did not happen on, so any fit between the candidate
    and the three's idle time, or the day's kind, is broken. Its own average result is kept."""
    rnd = random.Random(seed); dlist = list(days); counts = []
    base = {d: account(d, days[d], THREE)["ret_day_pct"] for d in dlist}
    for _ in range(rounds):
        perm = dlist[:]; rnd.shuffle(perm)
        k = 0
        for x in cands:
            ch = {}
            for d, src in zip(dlist, perm):
                if x not in days[src]:
                    continue
                b = dict(days[d]); off = None
                tr = []
                for t in days[src][x]["trades"]:
                    u = dict(t)
                    if off is None:
                        # same clock time on the other day
                        from datetime import datetime
                        off = (datetime.strptime(d, "%Y-%m-%d") - datetime.strptime(src, "%Y-%m-%d")).total_seconds()
                    for key in ("t_in", "t_out", "trigger_t"):
                        if u.get(key) is not None:
                            u[key] = float(u[key]) + off
                    u["expiry"] = d if str(t.get("expiry")) == src else t.get("expiry")
                    tr.append(u)
                b[x] = {"trades": tr}
                ch[d] = account(d, b, THREE + (x,))["ret_day_pct"] - base[d]
            h1, h2 = halves(dlist)
            if sum(ch.get(d, 0) for d in h1) > 0 and sum(ch.get(d, 0) for d in h2) > 0:
                k += 1
        counts.append(k)
    return counts


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    rep, live = load("replay"), load("live")
    cands = sorted({x for b in rep.values() for x in b} - set(THREE))
    P(f"replay: {len(rep)} days; live: {len(live)} days ({min(live)} to {max(live)}); candidates: {len(cands)}")
    res = {}
    for mode in ("add", "replace"):
        cc = cands if mode == "add" else [x for x in cands if "c20" in x]
        b_rep, s_rep = study(rep, cc, mode)
        b_live, s_live = study(live, cc, mode)
        P("")
        P(("ADD the candidate as the fourth book" if mode == "add" else "REPLACE c20_9y with the candidate (c20 family)")
          + f"   [the three alone: replay {sum(v['ret_day_pct'] for v in b_rep.values()):+.1f} on {len(rep)} days, "
            f"live {sum(v['ret_day_pct'] for v in b_live.values()):+.1f} on {len(live)} days]")
        P("  candidate              | REPLAY change  1st half  2nd half  days up/dn  worst day  took won   their sum  after charges | "
          "LIVE days  change  1st half  2nd half  took won  | book alone replay / live")
        rows = []
        for x in cc:
            if x not in s_rep:
                continue
            a = summ(s_rep[x]); l = summ(s_live[x]) if x in s_live else None
            ok = a["ch1"] > 0 and a["ch2"] > 0 and l is not None and l["ch"] > 0
            strong = ok and l["ch1"] > 0 and l["ch2"] > 0
            rows.append((a["ch"], x, a, l, ok, strong))
        rows.sort(reverse=True)
        for ch, x, a, l, ok, strong in rows:
            r = s_rep[x]
            s = (f"  {x:22s} | {a['ch']:+8.1f}     {a['ch1']:+7.1f}   {a['ch2']:+7.1f}     {a['up']:2d}/{a['dn']:2d}     {a['worst']:+7.1f}   "
                 f"{r['took']:3d} {r['took_won']:3d}   {r['took_sum']:+8.1f}    {a['net']:+8.1f}    | ")
            if l is None:
                s += "   -  (not in the live record)                      "
            else:
                q = s_live[x]
                s += f"{len(q['days']):4d}    {l['ch']:+7.1f}  {l['ch1']:+7.1f}   {l['ch2']:+7.1f}   {q['took']:3d} {q['took_won']:3d}  "
            s += f"| {a['own']:+8.1f} / " + (f"{l['own']:+8.1f}" if l else "    -")
            P(s + ("   <== adds in all four halves" if strong else "   <- adds in both replay halves and live" if ok else ""))
        res[mode] = {x: dict(replay=a, live=l, ok=ok, strong=strong) for _c, x, a, l, ok, strong in rows}
        n_ok = sum(o for *_x, o, _s in rows); n_st = sum(s for *_x, s in rows)
        both = sum(1 for _c, _x, a, _l, _o, _s in rows if a["ch1"] > 0 and a["ch2"] > 0)
        P(f"  {len(rows)} candidates: {both} add in both replay halves; {n_ok} of those also add on the live record; {n_st} add in all four halves")
        if mode == "add":
            sh = shuffle_pass(rep, [x for _c, x, *_r in rows])
            P(f"  luck check: with each candidate's days dealt to other days, 'adds in both replay halves' is passed by "
              f"{min(sh)} to {max(sh)} candidates (middle {sorted(sh)[len(sh) // 2]}) in {len(sh)} shuffles, against {both} as recorded")
    json.dump(res, open(os.path.join(OUT, "addbook.json"), "w"), indent=1)
    open(os.path.join(OUT, "addbook.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
