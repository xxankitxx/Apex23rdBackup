"""r2_fade_exits FINAL: the finalists (generator files) on the out-of-sample splits, ONCE, in one pass with memoised
pricing (arena.run_day = the harness's P&L). Alongside each finalist: the SAME entries on the champion's ladder
(reference), and random entries on the finalist's ladder and on the champion's ladder (the null), so the exit's
value is separated from the entry's. Every row is logged with arena.record.
    py -3.13 final.py judged window"""
import sys, os, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena, r2fx
import ladders as LD, genlib
from score import row, day_list, THEME

_orig = arena._price; _MEMO = {}


def _price(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _MEMO:
        _MEMO[k] = _orig(D, K, side, mode)
    return _MEMO[k]


arena._price = _price

FIN = json.load(open(os.path.join(HERE, "finalists.json")))     # name -> {"gen": path, "normal": [[s, l]..], "expiry": ..}


def refify(parts):
    return [[s, "CH"] for s, l in parts] if parts else parts


def main(splits):
    gens = {}
    for name, f in FIN.items():
        gens[name] = arena.load_gen(f["gen"])
        gens[name + "|ref"] = genlib.make(refify(f.get("normal")), refify(f.get("expiry")))
    lads = {"normal": {"CH"} | {l for f in FIN.values() for s, l in (f.get("normal") or [])},
            "expiry": {"CH"} | {l for f in FIN.values() for s, l in (f.get("expiry") or [])}}
    C = arena.champion_trades()
    rows = []
    for sp in splits:
        t0 = time.time(); out = []
        for n, d in enumerate(arena.sessions(sp)):
            typ = "expiry" if arena.is_expiry(d) else "normal"
            if typ == "expiry" and not arena.has_wx(d):
                continue
            c = arena.context(d)
            if c is None:
                continue
            _MEMO.clear(); r2fx.prep(c)
            for g, fn in gens.items():
                for t in arena.run_day(c, fn(c) or []):
                    t["g"] = g; out.append(t)
            V = LD.EV if typ == "expiry" else LD.NV
            for ln in lads[typ]:
                for s in LD.random_entries(c, 6):
                    for t in arena.run_day(c, LD.apply(c, [s], V[ln])):
                        t["g"] = f"rnd|{ln}"; out.append(t)
            if n % 10 == 0:
                print(sp, n, d, round(time.time() - t0, 1), len(out), flush=True)
        T = pd.DataFrame(out)
        T.to_parquet(os.path.join(HERE, f"final_{sp}.parquet"))
        for typ in ("normal", "expiry"):
            dd = day_list(sp, typ)
            for g, Tg in T.groupby("g"):
                Tg = Tg.drop(columns=["g"]).reset_index(drop=True)
                if g.startswith("rnd|"):
                    Tt = Tg[Tg.day.isin(dd)]
                    rows.append(dict(idea=g, split=sp, days=typ, trades=len(Tt), per_trade=round(Tt.ret.mean(), 2) if len(Tt) else np.nan,
                                     winners=round(100 * (Tt.ret > 0).mean(), 1) if len(Tt) else np.nan))
                    continue
                r = row(g, sp, typ, Tg, C, dd)
                rows.append(r)
                arena.record(THEME, f"FINAL:{g}:{sp}:{typ}", pd.DataFrame([r]), note=f"final out-of-sample pass, {sp}")
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(HERE, f"final_{'_'.join(splits)}.csv"), index=False)
    with pd.option_context("display.width", 260, "display.max_columns", 40, "display.max_rows", 500):
        cols = ["idea", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
                "champ_day_sum", "pooled_day_sum", "pooled_gain", "gain_t", "half1", "half2"]
        print(R[[c for c in cols if c in R]].to_string(index=False))


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ("judged", "window"))
