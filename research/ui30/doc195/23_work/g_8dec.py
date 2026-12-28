# Part G: the text about the 8 December call, number by number, from the ledger and the one-second quotes
from lib23 import *
J = json.loads((ROOT / "data/paper/2026-12-08.json").read_bytes())
hits = [(b, t) for b, v in J.items() if isinstance(v, dict) for t in v.get("trades", []) if t.get("key", "").endswith("25900|CE") and abs(t["entry"] - 117.6) < .001]
print("books with this purchase:", sorted({b for b, _ in hits})); b, t = next((x for x in hits if x[0] == "conductor"), hits[0])
import datetime as dt
T0 = float(t["t_in"]); T1 = float(t["t_out"]); q = t["qty"]; tz = dt.timezone(dt.timedelta(hours=5, minutes=30)); hh = lambda x: dt.datetime.fromtimestamp(x, tz).strftime("%H:%M:%S.%f")[:12]
print(b, "in", hh(T0), "out", hh(T1), "paid", t["entry"], "sold", t["exit"], "units", q, "recorded", t.get("pnl_rs")); sr = t.get("sr_in") or {}; print("levels at the purchase:", {k: sr.get(k) for k in ("px", "sup", "res")})
with np.load(PX / "2026-12-08.npz", allow_pickle=False) as z:
    j = list(map(str, z["keys"])).index(t["key"]); A = np.round(z["a"][j].astype(float), 2); ag = z["age"][j]; base = int(z["base"])
l, bd, bq, ak, aq = A.T; ok = (ag == 0) & (bd > 0) & (ak >= bd) & (bq > 0) & (aq > 0) & (ak <= bd * 1.05)
S = np.flatnonzero(ok); S = S[(S > int(T0) - base) & (S < int(T1) - base)]; tt = S + base + 1 - T0
fee = lambda v, n, buy: 1.18 * (20 * math.ceil(n / 1755) + v * .0003563) + v * (.00003 if buy else .0015)
net = (bd[S] - t["entry"]) * q - fee(t["entry"] * q, q, True) - np.array([fee(x * q, q, False) for x in bd[S]])
sup, res = sr["sup"][0][0], sr["res"][0][0]
first = lambda m: (round(float(tt[m][0]), 1), float(bd[S][m][0]), float(ak[S][m][0])) if m.any() else None
print("first ask below", sup, ":", first(ak[S] < sup)); print("first bid above", res, ":", first(bd[S] > res)); m60 = tt <= 60
print("within 60 s: seconds seen", m60.sum(), "| ask below support in", (ak[S][m60] < sup).sum(), "of them, lowest ask", ak[S][m60].min(), "| last second with ask below support", round(float(tt[m60][ak[S][m60] < sup][-1]), 1) if (ak[S][m60] < sup).any() else None, "| highest bid", bd[S][m60].max())
run = 0; best = 0
for x in ak[S][m60] < sup: run = run + 1 if x else 0; best = max(best, run)
print("longest unbroken spell below:", best, "seconds;", "whole quote 2 paise ticks below at the lowest: %.2f under the line" % (sup - ak[S][m60].min()))
k = np.flatnonzero((tt <= 60) & (bq[S] >= q))[-1]; print("last second with the whole quantity on the bid: %.1f s, bid %.2f x %d, net %.0f" % (tt[k], bd[S][k], bq[S][k], net[k])); k = np.flatnonzero(tt <= 60)[-1]; print("last second at all: %.1f s, bid %.2f x %d, net %.0f" % (tt[k], bd[S][k], bq[S][k], net[k]))
out = (t["exit"] - t["entry"]) * q - fee(t["entry"] * q, q, True) - fee(t["exit"] * q, q, False); print("final after these charges: %.2f" % out)
print("after the first bid above the resistance: bids below it again in %d of the next 60 seconds; net at 120 s %.0f, at 300 s %.0f" % ((bd[S][(tt > 64.8) & (tt <= 125)] < res).sum(), net[tt <= 120][-1], net[tt <= 300][-1]), "; worst net %.0f at %.0f s" % (net.min(), tt[net.argmin()]))
