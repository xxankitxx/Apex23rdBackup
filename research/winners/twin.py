"""1 Dec: "let the winner run" exits for the pullback book, on data the recorded month never saw.

The 26 replayed days are the best quarter of seventeen ([[four-year-test]]), so an exit chosen on them proves nothing.
This runs the SAME entry twin as doc 116 (research/first_passage/fplab.py: the engine's pullback rule re-walked each
second; year = the broker's 1-second futures history with a model option, real = the recorded sessions with real
quotes) under exits that do not sell at +20 % but raise a floor under the trade instead.

Every policy below was written down before its own result was seen (1 Dec, small hours); the later groups were
added after earlier groups had been read, and say so.

    py -3.13 research/winners/twin.py            -> out/twin.txt, out/twin_<policy>.pkl"""
import math
import os
import pickle
import sys
import time

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "first_passage"))
import fplab as L                                                          # noqa: E402

N, R0, R_END, R_FLAT = L.N, L.R0, L.R_END, L.R_FLAT
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# floor: ("ladder", [(peak %, floor %), ...]) or ("trail", arm %, giveback as a fraction of the PREMIUM at its peak)
POL = {
    "B0":    dict(tgt=20.0, stop=10.0, hold=1800),                                           # today's book
    "LAD":   dict(stop=10.0, hold=1800, floor=("ladder", [(20, 7), (25, 15), (40, 25)])),    # freqtrade's documented ladder
    "TR8":   dict(stop=10.0, hold=1800, floor=("trail", 20.0, 0.08)),
    "TR10":  dict(stop=10.0, hold=1800, floor=("trail", 20.0, 0.10)),
    "TR12":  dict(stop=10.0, hold=1800, floor=("trail", 20.0, 0.12)),
    "TR5":   dict(stop=10.0, hold=1800, floor=("trail", 20.0, 0.05)),                        # keeps at least +14 %
    "TR3":   dict(stop=10.0, hold=1800, floor=("trail", 20.0, 0.03)),                        # keeps at least +16.4 %
    "T30":   dict(tgt=30.0, stop=10.0, hold=1800),                                           # a farther fixed target
    "TR5C":  dict(stop=10.0, hold=1800, floor=("trail", 20.0, 0.05), run_hold=1800),         # as TR5, at most 30 min more
    # losers: tighten the stop when the trade has shown nothing (the repository review's idea, numbers fixed here)
    "LT10":  dict(tgt=20.0, stop=10.0, hold=1800, tight=(600, 5.0, 5.0)),                    # 10 min in, never +5 %: stop 5 % under the price
    "BE10":  dict(tgt=20.0, stop=10.0, hold=1800, floor=("ladder", [(10, 0)])),              # +10 % seen: stop to entry
    # second group, added after an1.txt showed 81 % of winners but 29 % of losers above entry two minutes in (written before
    # their results were seen): sell a trade that is not above a line at a fixed moment
    "E120":  dict(tgt=20.0, stop=10.0, hold=1800, cut=(120, 0.0)),                           # 2 min in and below entry: out
    "E180":  dict(tgt=20.0, stop=10.0, hold=1800, cut=(180, -2.0)),                          # 3 min in and under -2 %: out
    # third group (before their results): ADDITIVE re-entry. A trade sold at +20 % went on to +30 % later that day in
    # 87 % of cases against 37 % for stopped trades (an1.txt C). Buy the same side again at once after a target.
    "RE1":   dict(tgt=20.0, stop=10.0, hold=1800, re=1),                                     # one re-entry after a target
    "RE3":   dict(tgt=20.0, stop=10.0, hold=1800, re=3),                                     # up to three in a chain
    "REC":   dict(tgt=20.0, stop=10.0, hold=1800, re=1, re_on=("TIME",)),                    # control: re-enter after a clock exit
    "RES":   dict(tgt=20.0, stop=10.0, hold=1800, re=1, re_on=("STOP",)),                    # control: re-enter after a stop
    # fourth group (before their results): wide room after +20 %. On the replayed month a +20 % trade reached +40 %
    # before falling back to its entry price 14 times against 9 (an4.txt). Stop to entry at +20 %, sell at +40 / +60 %.
    "W40":   dict(tgt=40.0, stop=10.0, hold=1800, floor=("ladder", [(20, 0)])),
    "W60":   dict(tgt=60.0, stop=10.0, hold=1800, floor=("ladder", [(20, 0)])),
    "W40H":  dict(tgt=40.0, stop=10.0, hold=1800, floor=("ladder", [(20, 0)]), run_hold=3600),   # at most an hour more
    # fifth group, 1 Dec evening (before their results): buying cheaper, and buying only after the option confirms
    "LIM1":  dict(tgt=20.0, stop=10.0, hold=1800, limit=(1.0, 120)),
    "LIM2":  dict(tgt=20.0, stop=10.0, hold=1800, limit=(2.0, 120)),
    "LIM2L": dict(tgt=20.0, stop=10.0, hold=1800, limit=(2.0, 600)),
    "LIM3L": dict(tgt=20.0, stop=10.0, hold=1800, limit=(3.0, 600)),
    "CF60":  dict(tgt=20.0, stop=10.0, hold=1800, confirm=(60, 0.0)),
    "CF120": dict(tgt=20.0, stop=10.0, hold=1800, confirm=(120, 0.0)),
    "CF120M": dict(tgt=20.0, stop=10.0, hold=1800, confirm=(120, -2.0)),
    # sixth group, 1 Dec evening (before their results): a lower bid that buys at the market if it is not filled
    "CH1_30":  dict(tgt=20.0, stop=10.0, hold=1800, limit=(1.0, 30), chase=True),
    "CH2_30":  dict(tgt=20.0, stop=10.0, hold=1800, limit=(2.0, 30), chase=True),
    "CH1_60":  dict(tgt=20.0, stop=10.0, hold=1800, limit=(1.0, 60), chase=True),
    "CH2_60":  dict(tgt=20.0, stop=10.0, hold=1800, limit=(2.0, 60), chase=True),
    "CH2_120": dict(tgt=20.0, stop=10.0, hold=1800, limit=(2.0, 120), chase=True),
    "E300":  dict(tgt=20.0, stop=10.0, hold=1800, cut=(300, -3.0)),                          # 5 min in and under -3 %: out
}


def floor_of(peak, P, cur):
    f = P.get("floor")
    if not f:
        return cur
    if f[0] == "ladder":
        for lv, fl in f[1]:
            if peak >= lv:
                cur = max(cur, float(fl))
        return cur
    _, arm, give = f
    if peak >= arm:
        cur = max(cur, 100.0 * ((1.0 + peak / 100.0) * (1.0 - give) - 1.0))
    return cur


def exit_of(r, P):
    """r: % gain of the option's mid, one value a second from the first held second. -> (index, reason)."""
    stop = -P.get("stop", 10.0); tgt = P.get("tgt"); hold = P.get("hold", 1800)
    arm = P["floor"][1] if P.get("floor") and P["floor"][0] == "trail" else (P["floor"][1][0][0] if P.get("floor") else None)
    peak = -1e9; floor = stop; t_arm = None
    tight = P.get("tight"); cut = P.get("cut"); done_cut = False
    for k in range(len(r)):
        x = r[k]
        if x != x:
            continue
        if x > peak:
            peak = x
            floor = floor_of(peak, P, floor)
            if arm is not None and t_arm is None and peak >= arm:
                t_arm = k
        if tight is not None and k >= tight[0] and peak < tight[1]:
            floor = max(floor, x - tight[2])
        if x <= floor:
            return k, ("STOP" if floor < 0 else "FLOOR")
        if cut is not None and not done_cut and k >= cut[0]:
            done_cut = True
            if x < cut[1]:
                return k, "CUT"
        if tgt is not None and x >= tgt:
            return k, "TARGET"
        if t_arm is None or arm is None or P["floor"][0] == "ladder" and peak < 20:
            if k >= hold:
                return k, "TIME"
        elif P.get("run_hold") is not None and k - t_arm >= P["run_hold"]:
            return k, "TIME"
    return len(r) - 1, "FLAT"


def run_day(S, P):
    st = L.pb_state(S)
    ok = st["ok"] & ~st["range_on"] & (st["rng"] >= 60.0) & ~S["black"]
    with np.errstate(invalid="ignore"):
        zone = ok & (st["f"] >= 0.50) & (st["f"] <= 0.78) & (st["fmax"] <= 0.80)
    rows = np.flatnonzero(zone)
    rows = rows[(rows >= R0) & (rows < R_END)]
    out = []; free = R0; done = None
    for i in rows:
        if i < free:
            continue
        key = (st["d"][i], st["ext"][i])
        if key == done or i - st["ext"][i] < 30:
            continue
        done = key
        side = "CE" if st["d"][i] > 0 else "PE"
        o = L.option(S, i, side)
        if o is None:
            continue
        e = L.entry_facts(S, st, i, side, o)
        if e is None or e["gt"] is None or e["gt"] < 0.5:
            continue
        # 1 Dec (docs/122): two ways to "buy cheaper". limit=(x %, wait s): a bid x % under the signal's ask; no fill in
        # the wait = no trade. confirm=(n s, level %): buy n seconds later, only if the option's bid is then at or above
        # level % over the signal's ask. The impulse is spent either way, as when the engine's gate refuses.
        if P.get("limit") is not None:
            x, wait = P["limit"]
            a_ = o["ask"][i + 2: i + 2 + int(wait)]
            with np.errstate(invalid="ignore"):
                hit = np.flatnonzero(a_ <= e["entry"] * (1.0 - x / 100.0))
            if not len(hit) and not P.get("chase"):
                continue
            i = i + 1 + int(hit[0]) if len(hit) else i + int(wait)     # chase: no fill in the wait -> buy at the ask then
            if not np.isfinite(o["ask"][min(i + 1, N - 1)]) or i >= R_END:
                continue
            e["entry"] = float(o["ask"][i + 1])
        if P.get("confirm") is not None:
            n_s, lv = P["confirm"]
            b_ = o["bid"][min(i + int(n_s), N - 1)]
            if not np.isfinite(b_) or b_ < e["entry"] * (1.0 + lv / 100.0) or i + n_s >= R_END:
                continue
            i = i + int(n_s); px_ = o["ask"][i + 1]
            if not np.isfinite(px_):
                continue
            e["entry"] = float(px_)
        chain = 0
        while True:
            j0 = i + 2
            bid = o["bid"][j0: R_FLAT + 1]; ask = o["ask"][j0: R_FLAT + 1]
            r = 100.0 * (0.5 * (bid + ask) / e["entry"] - 1.0)
            k, why = exit_of(r, P)
            jx = min(j0 + k + 1, N - 1)
            px = o["bid"][jx]; n = 0
            while not np.isfinite(px) and n < 30 and jx + 1 < N:
                jx += 1; n += 1; px = o["bid"][jx]
            if not np.isfinite(px):
                break
            e.update(day=S["day"], kind=S["kind"], i_out=jx, ret=100.0 * (float(px) / e["entry"] - 1.0), why=why,
                     hold_s=jx - i, mins=(555 * 60 + i) / 60.0, chain=chain)
            out.append(e)
            free = jx + 1
            # re-entry (additive): the trade just closed the way P["re_on"] names -> buy the same side again at once
            if chain >= P.get("re", 0) or why not in P.get("re_on", ("TARGET",)) or jx >= R_END or S["black"][jx]:
                break
            o2 = L.option(S, jx, side)
            e2 = L.entry_facts(S, st, jx, side, o2) if o2 is not None and np.isfinite(st["rng"][jx]) else None
            if e2 is None:
                break
            i, o, e, chain = jx, o2, e2, chain + 1
    return out


def day_pct(tr):
    by = {}
    for t in tr:
        by[t["day"]] = by.get(t["day"], 1.0) * (1.0 + t["ret"] / 100.0)
    return {d: 100.0 * (v - 1.0) for d, v in by.items()}


def line(tr):
    if not tr:
        return "no trades"
    r = np.array([t["ret"] for t in tr]); ds = day_pct(tr)
    return (f"{len(r):4d} trades, mean {r.mean():+5.2f} %, winners {100 * (r > 0).mean():4.1f} %, >= +20 %: {int((r >= 19.5).sum()):3d}, "
            f">= +30 %: {int((r >= 30).sum()):3d}, <= -8 %: {int((r <= -8).sum()):3d}, day sum {sum(ds.values()):+7.1f}, "
            f"worst day {min(ds.values()):+6.1f}")


def paired(a, b, days):
    da, db = day_pct(a), day_pct(b)
    x = np.array([da.get(d, 0.0) - db.get(d, 0.0) for d in days])
    s = x.std(ddof=1)
    return x.mean(), (x.mean() / (s / math.sqrt(len(x))) if s > 0 else 0.0)


def main():
    os.makedirs(OUT, exist_ok=True)
    pols = {k: POL[k] for k in (sys.argv[1].split(",") if len(sys.argv) > 1 else POL)}
    hist = L.hist_days(); real = [d for d in L.FL.days() if d != "2026-10-19"]
    half = len(hist) // 2
    sets = (("year, first half", hist[:half], "hist"), ("year, second half", hist[half:], "hist"), ("recorded sessions", real, "real"))
    res = {k: {s[0]: [] for s in sets} for k in pols}
    used = {s[0]: [] for s in sets}
    t0 = time.time()
    for name, days, kind in sets:
        for d in days:
            try:
                S = L.real_session(d) if kind == "real" else L.hist_session(d)
            except Exception as ex:
                print("ERR", d, repr(ex)[:100], flush=True); continue
            if S is None:
                continue
            used[name].append(d)
            for k, P in pols.items():
                res[k][name] += run_day(S, P)
        print(name, len(used[name]), "sessions", round(time.time() - t0), "s", flush=True)
    lines = []
    for name, _, _ in sets:
        lines.append(f"\n{name}: {len(used[name])} sessions")
        for k in pols:
            m, t = paired(res[k][name], res["B0"][name], used[name]) if "B0" in res and k != "B0" else (0.0, 0.0)
            lines.append(f"  {k:5s} {line(res[k][name])}" + (f" | against today's book, per day: {m:+.2f} (t {t:+.1f})" if k != "B0" else ""))
    print("\n".join(lines))
    open(os.path.join(OUT, "twin.txt" if len(sys.argv) < 2 else f"twin_{sys.argv[1].replace(',', '_')}.txt"), "w", encoding="utf-8").write("\n".join(lines))
    for k in pols:
        pickle.dump(res[k], open(os.path.join(OUT, f"twin_{k}.pkl"), "wb"))


if __name__ == "__main__":
    main()
