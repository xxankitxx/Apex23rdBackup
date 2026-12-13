"""13 Dec: the dashboard's money map (apex/engine/moneymap.py) exactly as the live engine would have shown it at the
entry minute of each of the 257 trades, with the cost book carried through the expiry week as live. Reads tapes'
extracts only; writes out/mm_entry.pkl (full views) and out/mm_entry.parquet (one row of plain numbers a trade)."""
import os, pickle, sys
import numpy as np, pandas as pd
R = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(R)); sys.path.insert(0, ROOT)
from apex import fastlab as FL
from apex.engine import moneymap as MM

T = pd.read_parquet(os.path.join(R, "out", "trades.parquet")).reset_index(drop=True)
T["tid"] = T.index
out, book, since, exp_prev = {}, {}, None, None
for day in FL.days():
    D = FL.load_day(day); L = FL.live_day(D); exp = str(D["expiry"])[:10]
    a = np.load(os.path.join(R, "out", f"aux_{day}.npz"), allow_pickle=True)
    try:
        z = np.load(os.path.join(ROOT, "research", "itm5dec", "out", f"opt_{day}.npz"))
        oi = np.full(L.bid.shape, np.nan)
        for jk, kk in enumerate(z["K"]):
            for cc, rr in enumerate(("CE", "PE")):
                col = L.col.get((int(kk), rr))
                if col is not None:
                    oi[:, col] = FL._ffill0(z["oi"][:len(oi), jk, cc].astype(float))
        L.oi = oi
    except Exception as e:
        print(day, "no feed OI:", e)
    if exp != exp_prev:
        book, since, exp_prev = {}, None, exp
    mm = MM.Live(day, exp, book, since)
    fw = FL._ffill0(D["fwd"]); tr = T[T.day == day]
    want = {}
    for r in tr.itertuples():
        want.setdefault(max(int(r.sec_in) // 60 - 1, 0), []).append(r.tid)      # the last minute closed before the entry
    hist = {}
    for m in range(0, 375):
        i = m * 60 + 60
        k = int(np.searchsorted(a["ct"], i, side="right")) - 1
        if k < 0 or not fw[i] == fw[i]:
            continue
        ch = {str(int(K)): {"call": float(a["coi"][k, j, 0]), "put": float(a["coi"][k, j, 1])} for j, K in enumerate(a["KC"]) if np.isfinite(a["coi"][k, j]).all()}
        v = mm.minute(m, float(fw[i]), ch, MM.quotes_of(L, i), float(i - a["ct"][k]), MM.oi_of(L, i))
        hist[m] = {"F": v["F"], "cp": v["call"]["pnl_cr"], "pp": v["put"]["pnl_cr"], "co": v["call"]["near_oi"], "po": v["put"]["near_oi"],
                   "mp": v["maxpain"], "cw": (v["cwall"] or {}).get("k"), "pw": (v["pwall"] or {}).get("k")}
        for tid in want.get(m, ()):
            out[tid] = {"view": pickle.loads(pickle.dumps(v)), "prev": {d: hist.get(m - d) for d in (5, 15, 30)}}
    book, since = mm.book, mm.book_from
    print(day, exp, "trades", len(tr), "got", sum(1 for t in tr.tid if t in out), flush=True)
pickle.dump({"trades": T, "mm": out}, open(os.path.join(R, "out", "mm_entry.pkl"), "wb"))
rows = []
for r in T.itertuples():
    e = out.get(r.tid)
    if e is None:
        rows.append({"tid": r.tid}); continue
    v = e["view"]; own = "call" if r.side == "CE" else "put"; opp = "put" if own == "call" else "call"
    row = next((x for x in v["rows"] if x["k"] == int(r.strike)), None)
    c = (row or {}).get("c" if r.side == "CE" else "p") or {}
    rows.append({"tid": r.tid, "m": v["m"], "F": v["F"], "maxpain": v["maxpain"], "gap": v["gap"], "slope_cr_100": v["slope_cr_100"], "under": v["under"], "f30": v["f30"],
                 "call_pnl_cr": v["call"]["pnl_cr"], "put_pnl_cr": v["put"]["pnl_cr"], "call_collected_cr": v["call"]["collected_cr"], "put_collected_cr": v["put"]["collected_cr"],
                 "call_oi_chg30": v["call"]["near_oi_chg30"], "put_oi_chg30": v["put"]["near_oi_chg30"], "call_itm_cr": v["call"]["itm_cr"], "put_itm_cr": v["put"]["itm_cr"],
                 "cwall_k": (v["cwall"] or {}).get("k"), "cwall_dist": (v["cwall"] or {}).get("dist"), "pwall_k": (v["pwall"] or {}).get("k"), "pwall_dist": (v["pwall"] or {}).get("dist"),
                 "own_oi": c.get("oi"), "own_d_oi": c.get("d_oi"), "own_cost": c.get("cost"), "own_px": c.get("px"), "own_pnl_cr": c.get("pnl_cr"), "own_be": c.get("be"),
                 "chain_age": v["chain_age"], "book_from": v["book_from"], "n_quoted": v["n_quoted"]})
P = T.merge(pd.DataFrame(rows), on="tid", how="left")
P.to_parquet(os.path.join(R, "out", "mm_entry.parquet"))
print("trades", len(T), "with a view", int(P.F.notna().sum()), "| missing:", P[P.F.isna()][["day", "book", "sec_in"]].to_dict("records")[:8])
