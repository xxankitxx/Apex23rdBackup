"""16 Dec (owner asked): one-minute bars of NEXT week's contracts on each expiry day, by REST, once, kept on disk, so the
day after expiry has a previous day. Six strikes nearest the money, both sides: about 12 calls an expiry day.
Read-only broker history; paced under the broker's limit; resumable (one small file a call); counts its calls.
    py -3.13 research/setups16dec/backfill.py [--max-calls N] [--only YYYY-MM-DD ...]"""
import os, sys, time, json, datetime as dt, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import hist1s as H
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "out", "nextweek_raw"); os.makedirs(RAW, exist_ok=True)
P = r"D:\ApexOptions\data\research\14nov\work\h1\opt.parquet"; NS = 6
a = sys.argv[1:]; MAXC = int(a[a.index("--max-calls") + 1]) if "--max-calls" in a else 1500
ONLY = a[a.index("--only") + 1:] if "--only" in a else None
X = pd.read_parquet(P, columns=["expiry", "strike", "right", "ts", "c", "day"]); days = sorted(X.day.unique())
jobs = []
for n, d in enumerate(days[:-1]):
    g = X[X.day == d]
    if g.expiry.iloc[0] != d: continue                       # an expiry day
    d1 = days[n + 1]; g1 = X[X.day == d1]; e2 = g1.expiry.iloc[0]
    if e2 == d: continue
    late = g[g.ts >= d + " 15:00:00"].groupby(["strike", "right"]).c.last().unstack()
    if late is None or "call" not in late or "put" not in late or late.dropna().empty: continue
    atm = float((late.call - late.put).abs().dropna().idxmin()); s1 = sorted(g1.strike.unique(), key=lambda s: abs(s - atm))[:NS]
    jobs += [(d, e2, r, float(s)) for s in sorted(s1) for r in ("call", "put")]
if ONLY: jobs = [j for j in jobs if j[0] in ONLY]
todo = [j for j in jobs if not os.path.exists(os.path.join(RAW, f"{j[0]}_{j[1]}_{j[2]}_{int(j[3])}.parquet"))]
print("expiry days", len({j[0] for j in jobs}), "| contracts", len(jobs), "| already on disk", len(jobs) - len(todo), "| calls to make", min(len(todo), MAXC), flush=True)
bz = H.session() if todo else None; made = 0; empty = 0; last = None
for d, e2, r, s in todo:
    if made >= MAXC: break
    if last is not None:
        w = H.PACE_S - (time.monotonic() - last)
        if w > 0: time.sleep(w)
    last = time.monotonic(); H._note_calls(); made += 1; res = None
    for attempt in (1, 2, 3):
        try:
            res = bz.get_historical_data_v2(interval="1minute", from_date=f"{d}T09:15:00.000Z", to_date=f"{d}T15:30:00.000Z", stock_code="NIFTY", exchange_code="NFO",
                                            product_type="options", expiry_date=e2 + "T07:00:00.000Z", right=r, strike_price=str(int(s)))
        except Exception as ex:
            res = {"Success": None, "Error": f"{type(ex).__name__}: {ex}"}
        err = str((res or {}).get("Error") or "").lower()
        if any(k in err for k in ("session", "authenticat", "unauthor")): raise SystemExit("the broker refused the session: " + err[:120])
        if "limit" in err: raise SystemExit("the broker says the call limit is reached: " + err[:120])
        if (res or {}).get("Success") is not None or not err: break
        time.sleep(2.0 * attempt)
    rows = (res or {}).get("Success") or []
    df = pd.DataFrame(rows)
    if len(df):
        df = pd.DataFrame({"expiry": e2, "strike": s, "right": r, "ts": df["datetime"].astype(str).str[:19], "o": pd.to_numeric(df["open"]), "h": pd.to_numeric(df["high"]),
                           "l": pd.to_numeric(df["low"]), "c": pd.to_numeric(df["close"]), "v": pd.to_numeric(df["volume"]), "oi": pd.to_numeric(df.get("open_interest", np.nan)), "day": d})
    else:
        empty += 1; df = pd.DataFrame(columns=["expiry", "strike", "right", "ts", "o", "h", "l", "c", "v", "oi", "day"])
    df.to_parquet(os.path.join(RAW, f"{d}_{e2}_{r}_{int(s)}.parquet"))
    if made <= 3 or made % 100 == 0: print("call", made, d, e2, r, int(s), "rows", len(df), "| err", str((res or {}).get("Error"))[:80], flush=True)
parts = [pd.read_parquet(os.path.join(RAW, f)) for f in sorted(os.listdir(RAW))]; parts = [p for p in parts if len(p)]
if parts:
    A = pd.concat(parts, ignore_index=True); A.to_parquet(os.path.join(HERE, "out", "nextweek.parquet"))
    print("calls made", made, "| empty replies", empty, "| kept", len(A), "rows,", A.day.nunique(), "expiry days,", A.groupby(["day", "strike", "right"]).ngroups, "contracts; median rows a contract", int(A.groupby(["day", "strike", "right"]).size().median()))
else: print("calls made", made, "| nothing came back")
print("broker calls today (all scripts):", json.load(open(os.path.join(H.OUT, "calls.json"))).get(dt.date.today().isoformat()))
