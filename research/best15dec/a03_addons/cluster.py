"""Where do the 94 losers B + G still lets through sit? by book, hour, side, kind of day, and what came just before."""
import json, collections
from a3c import *
by, ref = BK.run(FOUR, BK.bg())
rows = []
for d in K.DAYS:
    tr = by[d]
    for i, x in enumerate(tr):
        b = x["src"]; ret = 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0)
        prev = tr[i - 1] if i else None
        # last losing trade before this one: who, same side?, minutes ago
        pl = None
        for y in reversed(tr[:i]):
            if loss(y): pl = y; break
        f = BK.FE.get((d, b, round(float(x["t_in"])))) or {}
        p, o = fut(d, x["t_in"])
        rows.append(dict(day=d, book=NAME[b], side=x["rr"], hour=int(tod(x["t_in"])), ret=round(ret, 1), lost=bool(loss(x)), big=ret >= 20,
                         expiry=d in BK.EXPIRY, dte=f.get("dte"), with_open=with_open(d, x["t_in"], x["rr"]), move_pts=round(p - o, 0),
                         n_before=i, prev_lost=bool(prev and loss(prev)), prev_book=NAME[prev["src"]] if prev else None,
                         prev_same_side=bool(prev and prev["rr"] == x["rr"]),
                         last_loss_book=NAME[pl["src"]] if pl else None, last_loss_same_side=bool(pl and pl["rr"] == x["rr"]),
                         last_loss_min=round((float(x["t_in"]) - float(pl["t_out"])) / 60.0, 1) if pl else None,
                         last_loss_against=(not with_open(d, pl["t_out"], pl["rr"])) if pl else None,
                         losers_today_before=sum(loss(y) for y in tr[:i]), own_losers_before=sum(loss(y) and y["src"] == b for y in tr[:i]),
                         held_min=round((float(x["t_out"]) - float(x["t_in"])) / 60.0, 1)))
def tab(title, keyf, sel=lambda r: True):
    c = collections.OrderedDict()
    for r in rows:
        if not sel(r): continue
        k = keyf(r); v = c.setdefault(k, [0, 0, 0, 0.0]); v[0] += 1; v[1] += r["lost"]; v[2] += r["big"]; v[3] += r["ret"]
    print("\n" + title); out = {}
    for k in sorted(c, key=str):
        n, l, b, s = c[k]; out[str(k)] = dict(trades=n, lost=l, big=b, avg=round(s / n, 2))
        print(f"  {str(k):44s} trades {n:3d} lost {l:3d} ({100*l/n:3.0f}%) big {b:2d} avg {s/n:+6.2f}%")
    return out
T = {}
T["book"] = tab("by book", lambda r: r["book"])
T["book_side"] = tab("by book, side", lambda r: (r["book"], r["side"]))
T["hour"] = tab("by hour", lambda r: r["hour"])
T["book_hour"] = tab("by book, hour", lambda r: (r["book"], r["hour"]))
T["expiry"] = tab("by book, expiry day?", lambda r: (r["book"], "expiry" if r["expiry"] else "other"))
T["dte"] = tab("by days to expiry", lambda r: None if r["dte"] is None else int(r["dte"]))
T["with_open"] = tab("by book, index on the trade's side of the open?", lambda r: (r["book"], "with" if r["with_open"] else "against"))
T["after_loss"] = tab("by book, previous account trade lost? same side?", lambda r: (r["book"], "prev lost" if r["prev_lost"] else "prev won/none", "same side" if r["prev_same_side"] else "other side"))
T["after_whose"] = tab("by book <- previous trade's book (previous lost)", lambda r: (r["book"], "after", r["prev_book"], "same" if r["prev_same_side"] else "other"), lambda r: r["prev_lost"])
mm = lambda v: "none" if v is None else "<15" if v < 15 else "<30" if v < 30 else "<60" if v < 60 else "60+"
T["last_loss_same_side_min"] = tab("by book, minutes since the last losing trade on the SAME side (any book)", lambda r: (r["book"], mm(r["last_loss_min"]) if r["last_loss_same_side"] else "n/a"))
T["own_losers_before"] = tab("by book, own losers earlier today", lambda r: (r["book"], min(r["own_losers_before"], 3)))
T["losers_today_before"] = tab("by losers earlier today (account)", lambda r: min(r["losers_today_before"], 5))
T["n_before"] = tab("by trade number of the day", lambda r: min(r["n_before"] + 1, 8))
T["against_after_against"] = tab("last loss was against the day's direction; this trade same side?", lambda r: ("last loss against" if r["last_loss_against"] else "last loss with/none", "same" if r["last_loss_same_side"] else "other"))
print("\nlosers", sum(r["lost"] for r in rows), "of", len(rows))
json.dump({"tables": T, "trades": rows}, open(os.path.join(HERE, "cluster.json"), "w"), indent=1, default=str)
