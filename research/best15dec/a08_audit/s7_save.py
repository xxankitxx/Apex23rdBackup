import json, numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import s5b_walkfwd as W
from s5b_walkfwd import *
r=lambda x:100*(float(x["exit"])/float(x["entry"])-1)
far=[(BK.FE[(d,"ts_c20_9y",round(float(x["t_in"])))],r(x)) for d in DAYS for x in base[d] if x["src"]=="ts_c20_9y"]
far=[(f["iv"],v) for f,v in far if f["dte"]>=3]; lo=[v for iv,v in far if iv<BK.THR]; hi=[v for iv,v in far if iv>=BK.THR]
iv_far={"leader_trades_3plus_days_from_expiry":len(far),"under_line":{"n":len(lo),"lost":sum(v<=0 for v in lo),"mean_ret_pct":round(float(np.mean(lo)),2)},"over_line":{"n":len(hi),"lost":sum(v<=0 for v in hi),"mean_ret_pct":round(float(np.mean(hi)),2)},"under_line_within_3_days_of_expiry":0}
print(iv_far)
full=dict({d:base[d] for d in DAYS[:9]},**W.wf)
BK.save(A.HERE,"card_walkforward_method",full,"AUDIT, not a proposal. Days 1-9 are today's four; from day 10 the B line (percentile of the Leader's IV) and both rest lengths are chosen each morning from all earlier days only (best money of 280 settings).",W.wfref)
ex=dict({d:base[d] for d in DAYS[:9]},**W.ex15)
BK.save(A.HERE,"card_BG_line_from_earlier_days",ex,"AUDIT. Days 1-9 today's four; from day 10 B + G with 60/30 rests and the B line = 15th percentile of the Leader's IV on earlier days only.",W.ex15ref)
bgby,bgref=build(DAYS,(15,60,30),DAYS)
BK.save(A.HERE,"card_BG_rebuilt_pool_path",bgby,"AUDIT. B + G rebuilt through the engine's pool path (r3kit): the same 233 trades as bkit's simple pool.",bgref)
s2=json.load(open("s2_audit.json")); s4=json.load(open("s4_lodo.json")); s5=json.load(open("s5_refit.json")); s5b=json.load(open("s5b_walkfwd.json")); s6=json.load(open("s6_accounts.json")); s6b=json.load(open("s6b_big_refused.json"))
summary={"angle":"audit of B + G; no new rule proposed","variants_tried":{"new_rules":0,"settings_in_the_refit_grid":280,"placebo_draws":{k:s4[k]["draws"] for k in s4 if k.startswith("placebo")},"accounts":len(s6)},
 "1_audit":{"both_pool_paths_give":3869237074,"ledger_rewalked_independently":3869237074,"ledger_rows_disagreeing":0,"iv_reading_rebuilt_from_seconds_before_signal_only":"205 of 205 Leader paper trades identical","leader_trades_without_a_reading":0,
            "findings":["The B line 14.53 is the 15th percentile of the Leader's IV over ALL 36 days (uses later days); redone from earlier days only it changes little.",
                        "Low IV never happens within 3 days of expiry: filter B only ever acts 3-6 days from expiry.",
                        "Rupee totals come from compounding all the money with no limit on trade size; with 0.5 % a side and Rs 25 lakh a trade the gain is x1.56, not x11.4.",
                        "A refused trade frees the account for later signals of the four books: 8 such trades, 4 lost, worth x1.88 of the x11.4 (two trades: +57 % on 1 Dec, +41 % on 2 Nov)."],
            "decomposition":s2["decomp"],"iv_far_from_expiry":iv_far},
 "2_placebo":{k:s4[k] for k in s4 if k.startswith("placebo")},"3_leave_out":{"one":{"ratio_min":min(x["ratio"] for x in s4["leave_one_out"]),"worst":sorted(s4["leave_one_out"],key=lambda x:x["ratio"])[:5]},"two":s4["leave_two_out"],"best_five_removed":s4["best_five_days_removed"]},
 "4_refit":{"halves":s5,"walk_forward":{k:v for k,v in s5b.items()}},"5_live_and_halves":{k:s4[k] for k in ("live10","first18","last18","no_big","replay26")},"parts":{"B_alone":s4["B_alone"],"G_alone":s4["G_alone"],"four":s4["four"],"BG":s4["BG"]},
 "6_accounts":s6,"6b_big_winners_refused_on_sister_accounts":s6b}
json.dump(summary,open("summary.json","w"),indent=1,default=str); print("saved")
