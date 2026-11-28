"""fastacc.py: a line-for-line copy of apex/conductor/account_sim.simulate_day's loop on pre-sorted trades, so that
shuffle tests (hundreds of accounts) run in seconds. Members carry no register rule here (the live pool has none).
check() proves it gives the same day results as lab.account on the baseline and on an admit function.
Every FINAL number in the report is re-run with lab.account; this file is only for the shuffles and screens."""
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

START = 100000.0
LOT = None
_PRE = {}


def _lot():
    global LOT, START
    if LOT is None:
        from apex import config
        LOT = config.LOT_SIZE
        START = float(config.START_CAPITAL)
    return LOT


def prepared(members, days=None):
    key = (tuple(members), tuple(days or lab.DISCOVERY))
    if key not in _PRE:
        B = lab.books_by_day()
        out = {}
        for day in (days or lab.DISCOVERY):
            rows = []
            for pr, name in enumerate(members):
                for t in (B[day].get(name) or {}).get("trades") or []:
                    if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                        continue
                    trig = t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"]
                    rows.append((float(trig), pr, name, t))
            rows.sort(key=lambda x: (x[0], x[1]))
            out[day] = rows
        _PRE[key] = out
    return _PRE[key]


def account(members=None, admit=None, days=None):
    lot = _lot()
    members = list(members or lab.LIVE_POOL)
    P = prepared(members, days)
    res = {}
    for day, rows in P.items():
        cap = START
        held = None
        taken = []
        for trig, pr, name, t in rows:
            if held is not None:
                h_trig, h_out, h_book = held
                if trig <= h_trig:
                    continue
                elif trig < h_out or (trig == h_out and name == h_book):
                    continue
                else:
                    held = None
            if admit is not None and admit(trig, {"book": name}, t, taken, None):
                continue
            px = float(t["entry"])
            lots = int(cap // (px * lot))
            if lots < 1:
                continue
            qty = lots * lot
            pnl = round((float(t["exit"]) - px) * qty, 2)
            cap = round(cap + pnl, 2)
            held = (trig, float(t["t_out"]), name)
            taken.append({"src": name, "key": t.get("key"), "strike": t.get("strike"), "rr": t.get("rr"), "trigger_t": trig,
                          "t_in": t["t_in"], "t_out": t["t_out"], "time_in": t.get("time_in"), "time_out": t.get("time_out"),
                          "entry": px, "exit": float(t["exit"]), "pnl_rs": pnl, "ret_pct": t.get("ret_pct"),
                          "reason": t.get("reason"), "why": t.get("why"), "capital_after": cap, "_t": t})
        res[day] = {"day": day, "trades": taken, "n": len(taken), "ret_day_pct": round(100.0 * (cap / START - 1.0), 3),
                    "counts": {"rule_block": 0, "occupied": 0}}
    return res


def signflip_exact(diff):
    """exact two-sided sign-flip p-value of the mean difference over all 2^n sign patterns."""
    import itertools
    d = [x for x in diff]
    obs = abs(sum(d))
    n = len(d)
    hits = tot = 0
    for signs in itertools.product((1, -1), repeat=n):
        tot += 1
        if abs(sum(s * x for s, x in zip(signs, d))) >= obs - 1e-9:
            hits += 1
    return hits / tot


def cmp(new, old):
    d = sorted(set(new) & set(old))
    diff = [new[x]["ret_day_pct"] - old[x]["ret_day_pct"] for x in d]
    return {"sum_diff": round(sum(diff), 1), "better": sum(v > 1e-9 for v in diff), "worse": sum(v < -1e-9 for v in diff),
            "by_day": {x: round(v, 1) for x, v in zip(d, diff)}, "diff": diff}


def check():
    import time
    import arb
    t0 = time.time()
    a = lab.account()
    t1 = time.time()
    b = account()
    t2 = time.time()
    ok = all(abs(a[d]["ret_day_pct"] - b[d]["ret_day_pct"]) < 1e-6 and a[d]["n"] == b[d]["n"] for d in a)
    print(f"baseline: lab.account {t1 - t0:.1f} s, fast {t2 - t1:.2f} s, identical day results: {ok}")
    fn = lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0
    ad = arb.make_admit(fn)
    a = lab.account(admit=ad)
    b = account(admit=ad)
    ok = all(abs(a[d]["ret_day_pct"] - b[d]["ret_day_pct"]) < 1e-6 and a[d]["n"] == b[d]["n"] for d in a)
    print("with an arbitration admit: identical day results:", ok)
    for mem in (["c20_9t", "c20_9y", "c20_9s", "c20_9v", "c20_9x"], ["st15_c20_9y"] + lab.LIVE_POOL, ["c20_9y"]):
        a = lab.account(members=mem)
        b = account(members=mem)
        ok = all(abs(a[d]["ret_day_pct"] - b[d]["ret_day_pct"]) < 1e-6 and a[d]["n"] == b[d]["n"] for d in a)
        print("pool", mem[:2], "identical:", ok)


if __name__ == "__main__":
    check()
