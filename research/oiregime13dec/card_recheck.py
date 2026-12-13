"""13 Dec: the lead's own recount of the five desks' card records. Runs each desk's card.readings over mm_entry.pkl and
compares every bin's count with the desk's card.json. Writes out/card_records.json (my counts, the ones the panel uses)."""
import importlib.util, json, os, pickle, sys
R = os.path.dirname(os.path.abspath(__file__))
D = pickle.load(open(os.path.join(R, "out", "mm_entry.pkl"), "rb"))
T, MM = D["trades"], D["mm"]
out, bad = {}, 0
for desk in ("stat", "futures", "writer", "dealer", "flow"):
    sp = importlib.util.spec_from_file_location("card_" + desk, os.path.join(R, desk, "card.py"))
    mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    cnt, titles, order = {}, {}, []
    for r in T.itertuples():
        e = MM.get(r.tid) or {}
        tr = {"side": r.side, "strike": r.strike, "entry": r.entry, "book": r.book, "day": r.day, "sec_in": r.sec_in,
              "expiry_day": r.expiry_day}
        s = "disc" if str(r.day) <= "2026-11-20" else "held"
        for x in mod.readings(e.get("view") or {}, e.get("prev") or {}, tr):
            if x["id"] not in cnt:
                cnt[x["id"]] = {}; titles[x["id"]] = x["title"]; order.append(x["id"])
            b = cnt[x["id"]].setdefault(str(x["bin"]), {"disc": [0, 0, 0.0], "held": [0, 0, 0.0], "book": {}})
            b[s][0] += 1; b[s][1] += int(r.lost); b[s][2] += float(r.ret_pct)
            bb = b["book"].setdefault(r.book, {"disc": [0, 0, 0.0], "held": [0, 0, 0.0]})
            bb[s][0] += 1; bb[s][1] += int(r.lost); bb[s][2] += float(r.ret_pct)
    J = json.load(open(os.path.join(R, desk, "card.json"), encoding="utf-8"))
    jr = {x["id"]: x for x in J["readings"]}
    for rid in order:
        for b in jr.get(rid, {}).get("bins", []):
            mine = cnt[rid].get(str(b["bin"]), {"disc": [0, 0, 0.0], "held": [0, 0, 0.0]})
            for s in ("disc", "held"):
                ok = (mine[s][0] == b[s]["n"] and mine[s][1] == b[s]["lost"] and abs(mine[s][2] - b[s]["sum"]) < 0.06)
                if not ok:
                    bad += 1; print("DIFF", desk, rid, b["bin"], s, mine[s], b[s])
        jb = {str(b["bin"]) for b in jr.get(rid, {}).get("bins", [])}
        for k in cnt[rid]:
            if k not in jb and k != "None":
                bad += 1; print("BIN NOT IN JSON", desk, rid, k, cnt[rid][k]["disc"], cnt[rid][k]["held"])
        tot = [sum(v[s][0] for v in cnt[rid].values()) for s in ("disc", "held")]
        print(desk, rid, "bins", len(cnt[rid]), "totals", tot, "None:", cnt[rid].get("None", {}).get("disc"), cnt[rid].get("None", {}).get("held"))
    out[desk] = {"title": mod.TITLE, "order": order, "titles": titles, "count": cnt,
                 "labels": {rid: {str(b["bin"]): b["label"] for b in jr[rid]["bins"]} for rid in order if rid in jr},
                 "how": {rid: jr[rid].get("how") for rid in order if rid in jr},
                 "note": {rid: jr[rid].get("note") for rid in order if rid in jr}}
for d in out.values():
    for c in d["count"].values():
        for b in c.values():
            for s in ("disc", "held"):
                b[s][2] = round(b[s][2], 1)
            for bb in b["book"].values():
                for s in ("disc", "held"):
                    bb[s][2] = round(bb[s][2], 1)
json.dump(out, open(os.path.join(R, "out", "card_records.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("differences:", bad)
