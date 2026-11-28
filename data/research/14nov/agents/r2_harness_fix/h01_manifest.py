"""r2_harness_fix h01: freeze and record the data state the arena scores on (read-only; writes only into this folder).

Per session: split, day type, recorded (REC) or broker-1s, the 1-s future file, minute history (hist_wx or the MYTHOS
copy), the feature file, the strikes the minute history holds, how arena.run_day would price it (realiv / model / skip),
whether arena.evaluate counts it in its day list, file sizes, mtimes and sha1 of the minute-history file. Also checks
the champion cache's .sig against arena.sessions() / has_wx today and counts the cached champion trades per split.

    py -3.13 h01_manifest.py
writes manifest_days.csv, manifest.json
"""
import os, sys, json, hashlib, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, pyarrow.parquet as pq
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))


def split_of(d):
    for k, (a, b) in arena.SPLITS.items():
        if a <= d <= b:
            return k
    return "none"


def sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def main():
    t0 = time.time()
    days = arena.sessions()
    meta = lab1s.meta()
    rows = []
    for d in days:
        m = meta.get(d)
        wx1 = os.path.join(arena.WX, f"{d}.parquet"); wx2 = os.path.join(arena.WX2, f"{d}.parquet")
        wxp = wx1 if os.path.exists(wx1) else (wx2 if os.path.exists(wx2) else "")
        fe = os.path.join(arena.FE, f"{d}.parquet")
        fut = arena._fut_path(d)
        exp = bool(m and m["dte0"])
        rec = d in arena.REC
        r = dict(day=d, split=split_of(d), typ="expiry" if exp else "normal", rec=rec, in_meta=m is not None,
                 vix_ok=bool(m and m.get("vix") is not None), fut1s=bool(fut and os.path.exists(fut)),
                 has_wx=arena.has_wx(d), wx_src=("hist_wx" if wxp == wx1 else ("mythos" if wxp else "")),
                 feat=os.path.exists(fe), dte=(m["dte"] if m else None), basis=(round(m["basis"], 2) if m else None),
                 pc=m.get("pc") if m else None, em=round(m["em"], 1) if m and m.get("em") else None)
        # how run_day prices it, and whether evaluate counts it
        r["price_mode"] = "realiv" if r["has_wx"] else ("model" if not exp else "skip")
        r["in_eval_days"] = bool(m is not None and (not exp or r["has_wx"]) and (rec or r["fut1s"]))
        if wxp:
            what = pq.read_table(wxp, columns=["what"]).column("what").to_pylist()
            u = sorted(set(what))
            ks = sorted({int(x.split(":")[1]) for x in u if x.startswith("opt:")})
            r.update(wx_rows=len(what), wx_keys=len(u), n_strikes=len(ks), k_min=ks[0] if ks else None, k_max=ks[-1] if ks else None,
                     n_eq=sum(x.startswith("eq:") for x in u), n_fut=sum(x.startswith("fut:") for x in u),
                     wx_bytes=os.path.getsize(wxp), wx_mtime=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(wxp))),
                     wx_sha1=sha1(wxp))
            if m is not None:
                c = np.asarray(m["c"], float) - m["basis"]
                r["fwd_open"] = round(float(c[0]), 1); r["fwd_lo"] = round(float(np.nanmin(m["l"]) - m["basis"]), 1)
                r["fwd_hi"] = round(float(np.nanmax(m["h"]) - m["basis"]), 1)
                if ks:
                    # the day's forward range relative to the downloaded strikes (a strike pick outside them is dropped)
                    r["below_kmin"] = round(ks[0] - r["fwd_lo"], 1); r["above_kmax"] = round(r["fwd_hi"] - ks[-1], 1)
        if r["feat"]:
            r["feat_mtime"] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(fe)))
        rows.append(r)
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(HERE, "manifest_days.csv"), index=False)

    sig_file = json.load(open(arena.CHAMP + ".sig"))
    sig_now = [len(days), int(T.has_wx.sum())]
    C = arena.champion_trades()
    C["split"] = C.day.map(split_of)
    summ = dict(
        frozen_at=time.strftime("%Y-%m-%d %H:%M:%S"),
        champion_sig_file=sig_file, champion_sig_now=sig_now, sig_matches=sig_file == sig_now,
        champion_parquet_mtime=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(arena.CHAMP))),
        champion_trades_by_split=C.groupby(["split", "price"]).size().reset_index().rename(columns={0: "n"}).to_dict("records"),
        champion_days_by_split=C.groupby("split").day.nunique().to_dict(),
        n_wx_files=len([p for p in os.listdir(arena.WX) if p.endswith(".parquet")]),
        n_feat_files=len([p for p in os.listdir(arena.FE) if p.endswith(".parquet")]),
        n_mythos_files=len([p for p in os.listdir(arena.WX2) if p.endswith(".parquet")]) if os.path.isdir(arena.WX2) else 0,
        arena_py_mtime=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(arena.__file__))),
        arena_py_sha1=sha1(arena.__file__),
        secs=round(time.time() - t0, 1))
    by = T.groupby(["split", "typ"]).agg(sessions=("day", "size"), rec=("rec", "sum"), fut1s=("fut1s", "sum"), has_wx=("has_wx", "sum"),
                                          feat=("feat", "sum"), in_eval=("in_eval_days", "sum"),
                                          realiv=("price_mode", lambda s: int((s == "realiv").sum())),
                                          model=("price_mode", lambda s: int((s == "model").sum())),
                                          skip=("price_mode", lambda s: int((s == "skip").sum())),
                                          strikes_min=("n_strikes", "min"), strikes_med=("n_strikes", "median"),
                                          days_fwd_below_kmin=("below_kmin", lambda s: int((s > 0).sum())),
                                          days_fwd_above_kmax=("above_kmax", lambda s: int((s > 0).sum()))).reset_index()
    summ["by_split"] = json.loads(by.to_json(orient="records"))
    json.dump(summ, open(os.path.join(HERE, "manifest.json"), "w"), indent=1, default=str)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(by.to_string(index=False))
    print(json.dumps({k: v for k, v in summ.items() if k != "by_split"}, indent=1, default=str))


if __name__ == "__main__":
    main()
