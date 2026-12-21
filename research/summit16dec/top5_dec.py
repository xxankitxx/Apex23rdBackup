"""16 Dec: today's five best books, their December day by day (Rs 1 lakh each morning, all-in, no costs),
beside conductor_summit with the volatility rule on and off. Read-only. Idle priority."""
import ctypes, glob, json, os, sys, time
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__)); TODAY = "2026-12-16"; START = 100000.0
def load(d): return json.load(open(os.path.join(ROOT, "data", "paper", d + ".json"), encoding="utf-8"))
def lot(J):
    for x in J.values():
        if isinstance(x, dict):
            for t in x.get("trades") or []:
                if t.get("lots") and t.get("qty"): return int(round(float(t["qty"]) / float(t["lots"])))
def day(tr, LOT):
    pot = START; n = l = 0
    for t in sorted(tr, key=lambda t: t["t_in"]):
        if t.get("adjustment") or t.get("exit") is None: continue
        e, x = float(t["entry"]), float(t["exit"]); lots = int(pot // (e * LOT))
        if e <= 0 or lots < 1: continue
        pnl = lots * LOT * (x - e); pot += pnl; n += 1; l += pnl <= 0
    return round(pot - START), n, l
J = load(TODAY); LOT = lot(J); print("lot", LOT, "| as of", time.strftime("%H:%M:%S"))
today = {b: day(x.get("trades") or [], LOT) + (bool(x.get("pos")),) for b, x in J.items() if isinstance(x, dict) and "trades" in x}
books = {b: v for b, v in today.items() if not b.startswith("conductor")}
rank = sorted(books, key=lambda b: -books[b][0]); top = rank[:5]
print("books today:", len(books), "| accounts:", len(today) - len(books))
print("top 10 today:", [(b,) + books[b] for b in rank[:10]])
days = sorted(os.path.basename(p)[:10] for p in glob.glob(os.path.join(ROOT, "data", "paper", "2026-12-??.json")))
print("december files:", days)
names = top + ["c20_9y", "ts_c20_9y", "conductor", "conductor_four", "conductor_alpha"]
T = {b: {} for b in names}
for d in days:
    Jd = J if d == TODAY else load(d); L = lot(Jd) or LOT
    for b in names:
        x = Jd.get(b)
        T[b][d] = day(x.get("trades") or [], L) if isinstance(x, dict) and "trades" in x else None
O = json.load(open(os.path.join(HERE, "ivoff.json")))
S = {n: {x["day"]: (x["day_rs"], x["trades"], x["lost"]) for x in O[n]["refill"]["days"] if x["day"] >= "2026-12-01"} for n in ("summit", "summit_iv_off")}
json.dump({"asof": time.strftime("%H:%M:%S"), "top": top, "today": {b: books[b] for b in rank[:10]}, "books": T, "summit": S}, open(os.path.join(HERE, "top5_dec.json"), "w"), indent=1)
hdr = ["day"] + [b[:14] for b in names] + ["sum_ON", "sum_OFF"]; print(" | ".join(hdr))
for d in days:
    row = [d[5:]] + [("-" if T[b][d] is None else f"{T[b][d][0]:+,} {T[b][d][1]}/{T[b][d][2]}") for b in names] + [(f"{S[n][d][0]:+,} {S[n][d][1]}/{S[n][d][2]}" if d in S[n] else "-") for n in S]
    print(" | ".join(row))
for b in names:
    v = [T[b][d] for d in days if T[b][d] is not None]; w = [T[b][d] for d in days if T[b][d] is not None and d != TODAY]
    print(f"{b:18s} days {len(v)} | to 15 Dec: Rs {sum(x[0] for x in w):+,} trades {sum(x[1] for x in w)} lost {sum(x[2] for x in w)} up {sum(x[0]>0 for x in w)} down {sum(x[0]<0 for x in w)} worst {min((x[0] for x in w), default=0):+,} best {max((x[0] for x in w), default=0):+,} | incl today Rs {sum(x[0] for x in v):+,}")
for n in S:
    w = list(S[n].values()); print(f"{n:18s} days {len(w)} | to 15 Dec: Rs {sum(x[0] for x in w):+,} trades {sum(x[1] for x in w)} lost {sum(x[2] for x in w)} up {sum(x[0]>0 for x in w)} down {sum(x[0]<0 for x in w)} worst {min(x[0] for x in w):+,} best {max(x[0] for x in w):+,}")
