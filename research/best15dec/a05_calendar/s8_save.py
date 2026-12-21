from ck import *
from s2_helpers import theta_rule, dte_rule
from s4_tod import b_tod, hour_rule
K = ("noise_brk",); L = ("ts_c20_9y",); LK = L + K
allrows = []
for fn in ("res_s2.json", "res_s3.json", "res_s4.json", "res_s5.json"):
    allrows += json.load(open(os.path.join(HERE, fn)))
seen = {}; 
for r in allrows: seen.setdefault(r["name"], r)
rows = [r for r in seen.values() if r["name"] not in ("BG", "four")]
BGR = seen["BG"]; FOUR = seen["four"]
sig = lambda r: (r["lost"], r["trades"], r["all36"])
distinct = {sig(r) for r in rows}
same_as_bg = sum(sig(r) == sig(BGR) for r in rows)
beat = [r for r in rows if r["all36"] > BGR["all36"]]
robust = [r for r in rows if all(r[k] >= BGR[k] for k in ("all36", "live10", "first18", "last18", "no_big", "real")) and sig(r) != sig(BGR)]
print("variants", len(rows), "distinct outcomes", len(distinct), "identical to plain B+G", same_as_bg, "more money than B+G", len(beat), "no worse than B+G on all six money figures", len(robust))
for r in sorted(robust, key=lambda r: -r["real"]): print(line(r))
def fam(prefix_fn, title):
    fr = [r for r in rows if prefix_fn(r["name"])]
    a = max(fr, key=lambda r: r["first18"]); b = max(fr, key=lambda r: r["last18"])
    o = {"family": title, "settings": len(fr), "chosen_on_first18": a["name"], "its_last18": a["last18"], "BG_last18": BGR["last18"],
         "chosen_on_last18": b["name"], "its_first18": b["first18"], "BG_first18": BGR["first18"]}
    print(o); return o
halves = [fam(lambda n: n.startswith("BG+dte>=") and n.endswith("[brk]"), "Breakout off N+ days from expiry"),
          fam(lambda n: n.startswith("BG+theta>") and n.endswith("[lead+brk]"), "Leader+Breakout off when decay slower than a line"),
          fam(lambda n: n.startswith("BG+theta>") and n.endswith("[all]"), "every book off when decay slower than a line"),
          fam(lambda n: n.startswith("B line") and "in the morning" in n, "B line before 11:00"),
          fam(lambda n: n.startswith("B line") and " on d" in n, "B line by days-to-expiry band"),
          fam(lambda n: "rest" in n and " min on " in n, "rest minutes by band")]
best = [
 ("C3_B15_before_11", "Rule G as it is. Filter B: the Leader takes no trade when its option's IV is under 15.0 before 11:00, under 14.53 from 11:00 on.", both(G(), b_tod({"morning": 15.0}))),
 ("C1_breakout_off_6_days_out", "Plain B + G, and the Breakout book takes no trade on days that are 6 days from expiry (the day after expiry day).", both(BK.bg(), dte_rule(6, K))),
 ("C1_C3_together", "Rule G; B line 15.0 before 11:00 and 14.53 after; Breakout takes no trade 6 days from expiry.", both(G(), b_tod({"morning": 15.0}), dte_rule(6, K))),
 ("C2t_slow_decay_leader_breakout", "Plain B + G, and the Leader and the Breakout take no trade when the option's time decay is slower than 0.020 % a minute (theta_pct_min above -0.020; in practice the 6-days-out days).", both(BK.bg(), theta_rule(-0.020, LK))),
 ("C5_leader_no_entry_after_14", "Plain B + G, and the Leader takes no new trade from 14:00.", both(BK.bg(), hour_rule(14, 16, L))),
 ("X_BG_off_on_expiry_days", "CHECK, not a proposal: B + G switched off on the 7 expiry days, on elsewhere.", by_band({"exp": None})),
]
cards = []
for nm, how, rule in best:
    r = row(nm, rule, keep=True); BK.save(HERE, nm, r["_by"], how, r["_ref"]); cards.append({k: v for k, v in r.items() if not k.startswith("_")}); print(line(r))
other = json.load(open(os.path.join(HERE, "res_s7_other_conductors.json")))
summ = {"study": "a05 calendar on top of B + G, 15 Dec 2026", "conductor": "today's four unless stated",
        "counts": {"variants_on_the_four": len(rows), "distinct_outcomes": len(distinct), "identical_to_plain_BG": same_as_bg, "more_money_than_BG": len(beat),
                   "no_worse_than_BG_on_all36_live10_first18_last18_nobig_real": len(robust), "runs_on_other_conductors": len([r for r in other if r["name"] not in ("no rule", "plain B+G")]), "placebo_draws": 90},
        "days_per_band": NB, "days_per_dte": {str(k): sum(DTE[d] == k for d in DAYS) for k in sorted(set(DTE.values()))},
        "baselines": {"four": FOUR, "BG": BGR}, "saved_cards": cards, "half_checks": halves,
        "placebo": {"breakout_off_6_random_other_days": json.load(open(os.path.join(HERE, "placebo1.json"))), "six_random_leader_trades_refused": json.load(open(os.path.join(HERE, "placebo2.json")))},
        "other_conductors": other, "describe": json.load(open(os.path.join(HERE, "describe.json"))),
        "everything_tried": sorted(rows, key=lambda r: -r["all36"])}
json.dump(summ, open(os.path.join(HERE, "summary.json"), "w"), indent=1, default=str)
