"""s14: cross-check of my preempt walk (idle_lib.sim_preempt) against the engine's own offline twin, which on the evening
of 16 Nov gained a tier-2 "filler" with take-over by a tier-1 trigger (apex/conductor/account_sim.simulate_day,
price_at=...). Same pools (A0, A1, B0, B1), same price source for the sale (the first live bid from one second after
the c20 trigger, fastlab cache). If account_sim has no price_at argument (the code is being changed tonight) the
script says so and stops.

    py -3.13 -B data/research/16nov/agents/a10_idle/s14_engine_takeover.py
"""
import inspect
import os
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402


def delta_ok(w, t):
    d = w.get("delta")
    if d is None:
        d = t.get("delta_in")
    return d is None or abs(float(d)) >= 0.52 - 1e-9


def c_always(w, t, m, trig, taken):
    return delta_ok(w, t)


def c_vwap(w, t, m, trig, taken):
    return delta_ok(w, t) and w["vwap_side_with"] is True


def engine_takeover(book, admit):
    from apex.conductor import account_sim as sim
    if "price_at" not in inspect.signature(sim.simulate_day).parameters:
        return None
    B = lab.books_by_day()
    ms = lab._members(list(lab.LIVE_POOL) + [{"book": book, "tier": 2}])
    order = {m["book"]: i for i, m in enumerate(ms)}
    out = {}
    for day in lab.DISCOVERY:
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}

        def price_at(h, when, day=day):
            return IL.bid_at(day, h.get("strike"), h.get("rr"), when)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out[day] = sim.simulate_day(day, books, ms, order, admit=admit, price_at=price_at)
    return out


def main():
    base = IL.base()
    print("baseline sum", lab.summary(base)["sum_pct"])
    for tag, book, cond in (("A0 lvl_trail_re always", "lvl_trail_re", c_always), ("A1 lvl_trail_re vwap_side_with", "lvl_trail_re", c_vwap),
                            ("B0 t28_fill always", "t28_fill", c_always), ("B1 t28_fill vwap_side_with", "t28_fill", c_vwap)):
        adm = IL.filler_admit(cond)
        eng = engine_takeover(book, adm)
        if eng is None:
            print("account_sim.simulate_day has no price_at argument now: no cross-check possible")
            return
        mine = IL.sim_preempt([book], admit=adm)
        ce, cm = IL.fast_compare(eng, base), IL.fast_compare(mine, base)
        se = lab.summary(eng)
        print(f"\n{tag}")
        print(f"  engine twin with take-over: sum {se['sum_pct']:+.1f}, diff {ce['sum_diff']:+.1f}, better {ce['better']} worse {ce['worse']} same {ce['same']}, "
              f"exact p {ce['p_signflip']:.3f}, without best {ce['wo_best']:+.1f}, trades {se['trades']} ({se['winners']} W, {se['losers']} L), "
              f"take-overs {sum(eng[d]['counts'].get('takeover', 0) for d in eng)}")
        print("     " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in ce["by_day"].items()))
        print(f"  my walk (sim_preempt):      diff {cm['sum_diff']:+.1f}, better {cm['better']} worse {cm['worse']} same {cm['same']}; "
              f"largest day gap between the two {max(abs(ce['by_day'][d] - cm['by_day'][d]) for d in ce['by_day']):.1f} points")


if __name__ == "__main__":
    main()
