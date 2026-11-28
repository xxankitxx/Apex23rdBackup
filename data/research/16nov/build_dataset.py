"""Build the shared DISCOVERY dataset for the 16 Nov investigation.

Sources: the twelve full-engine replays of the night of 15-16 Nov (data/replay/batch/night15q_<day>, tonight's code,
all 125 books, every trade with its trigger photograph) and the live record of 16 Nov (data/paper/2026-11-16.json).
The six sealed sessions (22, 23, 28, 30 Oct, 2, 5 Nov) are NOT read here.

Writes, next to this file:
  disc/books_by_day.pkl   {day: {book: [trade dicts]}}  for the account simulator (trimmed trades, photograph kept)
  disc/trades.parquet     one row per closed trade, photograph flattened to w_<item> columns
  disc/books.csv          one row per book: family, what kind of book it is
"""
import json
import os
import pickle
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from apex import config  # noqa: E402

REPLAY = ["2026-10-19", "2026-10-21", "2026-10-26", "2026-10-27", "2026-10-29", "2026-11-03", "2026-11-04", "2026-11-06",
          "2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"]
LIVE = ["2026-11-16"]
EXPIRY = {"2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09"}
KEEP = ("key", "strike", "rr", "expiry", "entry", "exit", "t_in", "t_out", "trigger_t", "time_in", "time_out", "ret_pct",
        "pnl_rs", "pnl_pts", "reason", "why", "ep_type", "delta_in", "iv_in", "hold_s", "peak_pts", "worst_pts",
        "entry_bid", "entry_ask", "exit_bid", "exit_ask", "fill_delay_s", "fill_slip", "trigger_ltp", "fut_in", "fut_out",
        "spot_in", "lots", "qty", "src", "dte_in", "late_entry", "stale_exit", "ret_pct_mid", "exit_fill_delay_s", "weather_trig")


def family(name, p):
    if p.get("conductor"):
        return "account"
    c = p.get("council")
    if c:
        if c.startswith("c20_9y_") or name.endswith("_c20_9y"):
            return "c20_twin"
        if c.startswith("c20"):
            return "c20"
        if c.startswith("fade") or c == "orbfade":
            return "fade"
        if c.startswith("thr"):
            return "thrust"
        return "council_other"
    if name in getattr(config, "CONTROLS", ()):
        return "control"
    for pre, fam in (("spot_", "spot"), ("t28", "t28"), ("lvl_", "lvl"), ("edge_", "edge"), ("gap", "v1_grid"), ("m1", "v1_grid"),
                     ("m2", "v1_grid"), ("n0", "gen2_n"), ("p0", "gen2_p"), ("s0", "gen2_s"), ("fade_", "fade_old"),
                     ("straddle", "straddle"), ("apex_", "apex")):
        if name.startswith(pre):
            return fam
    return "other"


def main():
    out = os.path.join(HERE, "disc")
    os.makedirs(out, exist_ok=True)
    bbd, rows = {}, []
    for day in REPLAY + LIVE:
        src = "replay" if day in REPLAY else "live"
        p = (os.path.join(ROOT, "data", "replay", "batch", f"night15q_{day}", "paper", f"{day}.json") if src == "replay"
             else os.path.join(ROOT, "data", "paper", f"{day}.json"))
        books = json.load(open(p, encoding="utf-8"))
        bbd[day] = {}
        for name, b in books.items():
            if not isinstance(b, dict) or "trades" not in b:
                continue
            par = config.VARIANTS.get(name, {})
            fam = family(name, par) if name != "RAW" else "raw"
            trs = []
            for t in b.get("trades") or []:
                if t.get("exit") is None or t.get("entry") is None or t.get("t_in") is None:
                    continue
                tt = {k: t.get(k) for k in KEEP if k in t}
                trs.append(tt)
                w = t.get("weather_trig") or {}
                r = {"day": day, "src": src, "expiry_day": day in EXPIRY, "book": name, "family": fam,
                     "sod_in": (t["t_in"] + 19800) % 86400, "win": (t.get("ret_pct") or 0.0) > 0}
                r.update({k: t.get(k) for k in KEEP if k not in ("weather_trig", "src")})
                r["owner_book"] = t.get("src")
                for k, v in w.items():
                    r["w_" + k] = v
                rows.append(r)
            bbd[day][name] = {"trades": trs, "capital": b.get("capital"), "family": fam}
        print(day, src, "books", len(bbd[day]), "trades", sum(len(v["trades"]) for v in bbd[day].values()), flush=True)
    with open(os.path.join(out, "books_by_day.pkl"), "wb") as fh:
        pickle.dump(bbd, fh, protocol=4)
    df = pd.DataFrame(rows)
    for c in df.columns:                                   # mixed-type photograph items: make them storable
        if df[c].dtype == object:
            vals = df[c].dropna()
            if len(vals) and all(isinstance(v, bool) for v in vals):
                df[c] = df[c].astype("boolean")
            elif len(vals) and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
                df[c] = pd.to_numeric(df[c], errors="coerce")
            else:
                df[c] = df[c].astype("string")
    df.to_parquet(os.path.join(out, "trades.parquet"), index=False)
    meta = []
    for name, par in config.VARIANTS.items():
        meta.append({"book": name, "family": family(name, par), "council": par.get("council"), "account": bool(par.get("conductor")),
                     "shadow_policy": par.get("shadow_policy"), "twin": bool(par.get("twin")), "gen": par.get("gen"),
                     "rules": ",".join(par.get("rules") or ()), "control": name in getattr(config, "CONTROLS", ()),
                     "in_live_pool": name in ("c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"),
                     "params": json.dumps({k: v for k, v in par.items() if k in ("spot_dc", "spot_trail", "tp_pts", "sl_pts", "max_hold_s", "fade_switch", "momentum", "random", "exit_book", "reenter", "fc_exit", "fc_hold", "entry_wait_exp", "cooldown_s", "swing", "trend", "novol")}, default=str)})
    pd.DataFrame(meta).to_csv(os.path.join(out, "books.csv"), index=False)
    print("rows", len(df), "columns", len(df.columns), "photograph columns", sum(1 for c in df.columns if c.startswith("w_")))
    print(df.groupby("family").agg(books=("book", "nunique"), trades=("ret_pct", "size"), win=("win", "mean"), mean_ret=("ret_pct", "mean")).round(3).to_string())


if __name__ == "__main__":
    main()
