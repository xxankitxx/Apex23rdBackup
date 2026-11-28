"""s12: confirm with the REAL c20_9y class (stepped by fastlab through the discovery sessions) that the sibling trades
the account copied were entries c20_9y itself had VETOED. fastlab has no open interest, so only the IV_RICH veto can
fire here (the OI_WALL veto is silent in fastlab); a sibling trade with c20_9x on the same second and no IV_RICH veto
on a normal day is therefore an OI_WALL veto or a cooldown difference: marked 'not iv_rich'."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
from apex.engine.council import c20_9y as Y9
from apex import fastlab as FL

KEEP = []


class Spy(Y9.Strategy):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        KEEP.append(self)


t0 = time.time()
days = sys.argv[1:] or lab.fast_days()
base = lab.account()
for day in days:
    KEEP.clear()
    D = FL.load_day(day); L = FL.live_day(D)
    tr = lab.play_class(D, L, Spy)
    v = [(FL.hm(int(i)), int(i), side, kind) for (_d, i, side, kind) in (KEEP[-1].y_vetoes or [])]
    print(f"\n{day} (expiry {day in lab.EXPIRY}): fastlab c20_9y trades {len(tr)}, vetoes {len(v)}  [{time.time() - t0:.0f} s]")
    for hmv, i, side, kind in v:
        sod = i                                            # seconds since 09:15
        hit = [t for t in base[day]["trades"] if t["src"] != "c20_9y" and abs(tlib.sod(float(t["trigger_t"])) - sod) <= 5]
        s = f"   veto {kind:8s} {side} at 09:15+{i:5d}s"
        if hit:
            t = hit[0]
            s += f"   -> the account copied {t['src']} {t['rr']} at {t['time_in']}: {float(t['ret_pct']):+.1f} %  ({t['reason']})"
        print(s)
    sib = [t for t in base[day]["trades"] if t["src"] != "c20_9y"]
    for t in sib:
        sod = tlib.sod(float(t["trigger_t"]))
        near = [x for x in v if abs(x[1] - sod) <= 5]
        print(f"   account sibling trade {t['time_in']} {t['src']} {t['rr']} {float(t['ret_pct']):+.1f} %: {'IV_RICH veto of c20_9y the same second' if near else 'no iv_rich veto in fastlab (not iv_rich)'}")
