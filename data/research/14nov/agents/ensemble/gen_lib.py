"""ensemble generator factory: a schedule -> an arena generator.

SPEC = {"normal": [unit, ...], "expiry": [unit, ...]} with unit = (family, exit variant, window[, gate]) in priority
order (the first unit wins a tie on the same second). Families and exit variants: fams.py. Windows (minutes from
09:15): sched.WINS. Gates, read at the decision second from rows <= i only: "trend" = 60-minute efficiency ratio
er3600 >= 0.30, "chop" = below it, "quiet" = the session's range so far < 0.9 day-sigmas, "wide" = at least that.
Signals are returned in priority order within each second (run_day's sort is stable, so ties keep this order)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import fams

WINS = {"all": (0, 400), "am": (0, 135), "pm": (135, 400), "open": (0, 75), "mid": (75, 255), "late": (255, 400)}


def _gate_ok(ctx, i, g):
    if not g:
        return True
    if g in ("trend", "chop"):
        e = ctx["X"]["er3600"][i]
        e = (0.0 if g == "trend" else 1.0) if e != e else e
        return (e >= 0.30) if g == "trend" else (e < 0.30)
    em = ctx["meta"].get("em")
    fw = np.asarray(ctx["D"]["fwd"][: i + 1], float); fw = fw[np.isfinite(fw)]
    r = (fw.max() - fw.min()) / em if (len(fw) and em) else np.nan
    if g == "quiet":
        return bool(r == r and r < 0.9)
    if g == "wide":
        return bool(r == r and r >= 0.9)
    raise ValueError(g)


def make(spec, tag="ens"):
    def signals(ctx):
        typ = "expiry" if ctx["D"]["dte0"] else "normal"
        units = spec.get(typ, [])
        cache = {}
        out = []
        for k, u in enumerate(units):
            f, x, w = u[0], u[1], u[2]
            g = u[3] if len(u) > 3 else None
            if f not in cache:
                cache[f] = fams.FAMS[f](ctx) or []
            lo, hi = WINS[w]
            ex = dict(fams.EXITS[x])
            for i, side in cache[f]:
                m = int(i) // 60
                if lo <= m < hi and _gate_ok(ctx, int(i), g):
                    out.append((int(i), k, side, f"{tag}:{f}:{x}:{w}" + (f":{g}" if g else ""), ex))
        out.sort(key=lambda r: (r[0], r[1]))
        return [(i, side, t, ex) for i, k, side, t, ex in out]
    return signals
