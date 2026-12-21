"""neighbours of the two finds (chosen on the first 18 days: not-fast books; found in hindsight: only after 12:00), the saved files and worked days."""
import lib as L, json, os, time
K = L.K; t0 = time.time()
sc4 = K.evaluate(K.four_days()); assert sc4["all36"]["end_rs"] == 339132844
print("four costs live10", sc4["real_costs_live10"], "costs all", sc4["real_costs"])
L.prep()
grid = [dict(after=x) for x in (11.5, 12.5, 13, 13.5, 14)] + [dict(after=x, timing="exit") for x in (11.5, 12.5, 13, 13.5, 14)]
grid += [dict(after=12, **g) for g in (dict(fast=5), dict(fast=8), dict(wins=1), dict(quiet=30), dict(quiet=60), dict(up=20), dict(up=40), dict(drop=True), dict(n_add=2), dict(fam=True), dict(mint=2), dict(prev=5))]
grid += [dict(fast=3, timing="exit", **g) for g in (dict(wins=1), dict(quiet=30), dict(drop=True), dict(up=20), dict(after=12), dict(fam=True), dict(n_add=2), dict(mint=2))]
grid += [dict(fast=x, timing="exit") for x in (2, 4)]
rows = []
for g in grid:
    r, by, sc = L.run(dict(L.BASE, **g)); r["stage"] = "neighbours"; rows.append(r); print(L.show(r), flush=True)
SAVE = {"A_chosen_on_first18_slow_books_only": (dict(fast=3, timing="exit"), "Today's four stay. One extra book may be added: the shadow book with the highest profit so far today from finished trades, but only books that averaged fewer than 3 trades a day over the earlier taped days. Re-chosen only when the account leaves a trade. Setting chosen as the best of 282 variants on the first 18 days' money."),
        "B_hindsight_only_after_noon": (dict(after=12), "Today's four stay. From 12:00 one extra book may take the money: the shadow book with the highest profit so far today from finished trades (any profit above zero, at least one finished trade), looked up whenever the account holds no trade. NOT chosen on the first 18 days: found by looking at all 36."),
        "C_hindsight_after_noon_exit_timing": (dict(after=12, timing="exit"), "As B, but the extra book is fixed at the account's last exit until its next exit."),
        "D_strict_mix": (dict(up=20, wins=1, fast=8, fam=True, quiet=30), "Today's four stay. Extra book: up 20 % or more today, won its last trade, under 8 trades a day on earlier days, family not already in the account, and none of the four signalled in the last 30 minutes. Fifth of 282 on the first 18 days.")}
for nm, (g, how) in SAVE.items():
    cfg = dict(L.BASE, **g); r, by, sc = L.run(cfg)
    K.save(L.HERE, nm, by, how, extra={"cfg": cfg, **{k: r[k] for k in r if k.startswith("added_")}}); print("saved", nm, L.show(r))
    if nm[0] in "AB":
        f = K.four_days(); key = lambda ts: {(t.get("src"), t["t_in"]) for t in ts}
        print("  day-by-day (live days):")
        for x in sc["day_by_day"]:
            if x["kind"] == "live" or x["day"] in K.BIG:
                print("   ", x["day"], x["kind"], "trades", x["trades"], "lost", x["lost"], "day %", x["day_pct"], "four %", x["four_day_pct"], "four trades", x["four_trades"], "blocked", len(key(f[x["day"]]) - key(by[x["day"]])), {k: v for k, v in x["books"].items() if k not in L.F4})
        print("  added books:", r["added_books"])
        byh = {}
        for row in sc["ledger"]:
            if row["book"] not in L.F4:
                h = row["in"][:2] if row.get("in") else "?"; m = byh.setdefault(h, [0, 0, 0.0]); m[0] += 1; m[1] += row["pnl_rs"] <= 0; m[2] += row["ret_pct"]
        print("  added trades by hour of entry (n, lost, sum ret%):", dict(sorted(byh.items())))
        json.dump({d: [{k: t.get(k) for k in ("src", "time_in", "time_out", "rr", "strike", "entry", "exit", "ret_pct", "reason")} for t in by[d]] for d in K.LIVE}, open(os.path.join(L.HERE, nm + "_live_trades.json"), "w"), indent=1, default=str)
        json.dump({d: [{k: t.get(k) for k in ("src", "time_in", "time_out", "rr", "strike", "entry", "exit", "ret_pct")} for t in f[d]] for d in K.LIVE}, open(os.path.join(L.HERE, "four_live_trades.json"), "w"), indent=1, default=str)
old = json.load(open(os.path.join(L.HERE, "run2.json")))
allrows = old["rows"] + rows
json.dump({"note": "a03: every variant tried (341). cfg: mint = finished trades needed today, up = % up today needed, wins = last N trades won, fast = under N trades a day on earlier days, prev = profitable over previous N days, fam = family not already in the pool, after = hour, quiet = minutes since the four last signalled, n_add = books added, drop = dropped after a losing account trade, timing = flat (looked up whenever no trade is held) / exit (fixed at the account's last exit). added_* = the added books' own trades in the account; four_blocked = the four's own trades that no longer happened.",
           "four": old["four"], "variants": allrows}, open(os.path.join(L.HERE, "summary.json"), "w"), indent=1, default=str)
print("done", round(time.time() - t0), len(allrows))
