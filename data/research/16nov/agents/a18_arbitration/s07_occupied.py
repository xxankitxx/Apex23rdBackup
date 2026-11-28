"""s07: the triggers the account never takes because it is occupied. For the live pool, every 'occupied' line of the
account's log: the trade it was holding, the trade it missed, and what each did FROM THAT SECOND:
   held_rest  = held exit / held option's bid at the missed trigger - 1   (tape, 12 sessions; 16 Nov has no tape yet)
   missed     = the missed trade's own recorded return
A switch (sell the held trade at the bid, take the trigger) is worth  (1 + missed) / (1 + held_rest) - 1.
Then the same for a wider pool (every c20 book and twin), to have more cases."""
import pandas as pd
from common import *
import tape
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 400)


def occupied_table(members, label):
    res = acct(members)
    B = books_with_ts()
    prio = {m: i for i, m in enumerate(members)}
    rows = []
    for d in DAYS:
        taken = res[d]["trades"]
        seen = {}
        for ev in res[d]["log"]:
            if ev["event"] not in ("occupied", "pending"):
                continue
            trig = ev["t"]
            mt = [t for t in B[d][ev["book"]]["trades"] if abs((t.get("trigger_t") or t["t_in"]) - trig) < 0.5 and t["key"] == ev["key"]]
            if not mt:
                continue
            m = mt[0]
            k = (round(trig), ev["key"])
            if k in seen and prio[seen[k]["book"]] <= prio[ev["book"]]:
                seen[k]["also"].append(ev["book"])
                continue
            held = [t for t in taken if t["trigger_t"] <= trig <= t["t_out"]]
            if not held:
                continue
            h = held[-1]
            q = tape.quote(d, h["key"], trig) if d != "2026-11-16" else None
            if q is None and h["key"] == m["key"]:
                q = (m.get("entry_bid") or m["entry"], m["entry"])
            rest = (h["exit"] / q[0] - 1.0) * 100.0 if q else None
            seen[k] = dict(day=d, exp=d in EXP, time=m["time_in"], book=ev["book"], also=[], missed_key=m["key"].split("|", 3)[3], missed_ret=m["ret_pct"],
                           missed_out=m["time_out"], held_by=h["src"], held_key=h["key"].split("|", 3)[3], held_in=h["time_in"], held_out=h["time_out"],
                           held_ret=h["ret_pct"], held_so_far=(q[0] / h["entry"] - 1.0) * 100.0 if q else None, held_rest=rest,
                           same_contract=h["key"] == m["key"], same_side=h["rr"] == m["rr"],
                           switch_gain=((1 + m["ret_pct"] / 100.0) / (1 + rest / 100.0) - 1.0) * 100.0 if rest is not None else None,
                           outlasts=m["t_out"] > h["t_out"])
        rows += list(seen.values())
    r = pd.DataFrame(rows)
    print(f"\n==== {label}: {len(r)} distinct occupied triggers on {r['day'].nunique() if len(r) else 0} days ====")
    if not len(r):
        return r
    print(r[["day", "time", "book", "missed_key", "missed_ret", "held_by", "held_key", "held_in", "held_out", "held_ret", "held_so_far", "held_rest",
             "same_contract", "same_side", "switch_gain"]].round(1).to_string())
    for nm, s in (("all", r), ("expiry days", r[r.exp]), ("normal days", r[~r.exp]), ("same side", r[r.same_side]), ("opposite side", r[~r.same_side])):
        s2 = s.dropna(subset=["held_rest"])
        if not len(s2):
            continue
        print(f"  {nm:14s} n {len(s2):3d} on {s2.day.nunique()} days | missed: W {(s2.missed_ret > 0).sum():3d} mean {s2.missed_ret.mean():+6.2f} sum {s2.missed_ret.sum():+7.1f} | "
              f"held from that second: W {(s2.held_rest > 0).sum():3d} mean {s2.held_rest.mean():+6.2f} sum {s2.held_rest.sum():+7.1f} | "
              f"switch better in {(s2.switch_gain > 0).sum()} of {len(s2)}, mean switch gain {s2.switch_gain.mean():+6.2f}")
    r.to_csv(os.path.join(HERE, f"s07_occupied_{label.split()[0]}.csv"), index=False)
    return r


occupied_table(LIVE, "live pool (9y > 9s > 9v > 9x > 9t)")
occupied_table([TS, "c20_9s", "c20_9v", "c20_9x", "c20_9t"], "ts_pool (ts > 9s > 9v > 9x > 9t)")
r = occupied_table([TS, "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_9e", "c20_9h", "c20_8x", "fx_c20_9y"], "wide pool (ts first, then every c20 book and fx)")
if len(r):
    # sign-flip on the per-day mean switch gain
    import random, statistics
    g = r.dropna(subset=["switch_gain"]).groupby("day")["switch_gain"].sum()
    rnd = random.Random(7); m = statistics.mean(g); hits = sum(abs(statistics.mean(v if rnd.random() < 0.5 else -v for v in g)) >= abs(m) - 1e-12 for _ in range(20000))
    print(f"\nwide pool, switch gain summed by day: {dict(g.round(1))}  sign-flip p {hits / 20000:.3f}")
