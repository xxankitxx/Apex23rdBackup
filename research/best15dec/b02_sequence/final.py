import json, os, seqkit as kit, rules as RU, facts as F
AK = kit.AK; T = F.table(); half = set(AK.K.DAYS[:18])
PICK = {"A_leader_puts_stop_14": "Leader takes no PUT trade from 14:00 onward",
        "B_breakout_no_cheaper_reentry": "Breakout does not re-enter the contract the account last traded on that side (same strike) at a price below the account's last selling price",
        "C_stale_after_win_50_90": "No book enters 50 to 90 minutes after the account's last trade closed, when that trade was a winner",
        "combo_AB": "A and B together", "combo_ABC": "A, B and C together", "combo_ABDE": "A, B, plus Breakout off 11:45-13:00 and Pullback off 11:00-12:00"}
V = json.load(open(os.path.join(kit.HERE, "variants.json"))); C = json.load(open(os.path.join(kit.HERE, "coin.json"))); out = {}
for nm, how in PICK.items():
    pred = RU.anyof(*[k for k in RU.R if k[0] in nm[6:]]) if nm.startswith("combo_") else RU.R[nm]
    r = kit.mk(pred, nm); by, ref = AK.run(extra=r); o = AK.score(by, ref); t2 = AK.two(extra=r); AK.save(kit.HERE, nm, by, how, ref)
    b = kit.brief(o); b["how"] = how; b["dec14_15"] = {"lost": t2["lost"], "trades": t2["trades"], "end_rs": t2["end_rs"], "refused": [[x["day"], x["time"], x["book"], x["side"], x["ret_pct"]] for x in t2["refused"]]}
    hit = [x for x in T if pred(x)]
    b["rests_on_alpha_trades"] = len(hit); b["touched_first18_L_W_G"] = [sum(x["cls"] == c and x["day"] in half for x in hit) for c in "LWG"]
    b["touched_last18_L_W_G"] = [sum(x["cls"] == c and x["day"] not in half for x in hit) for c in "LWG"]
    b["touched_trades"] = [[x["day"], round(x["hr"], 2), x["book"], x["side"], round(x["ret"], 1)] for x in hit]
    b["coin_toss"] = {k: v for k, v in C.get(nm, {}).items() if k != "rule"}; out[nm] = b
    print(AK.line(nm, o, t2)); print("   touched", b["touched_first18_L_W_G"], b["touched_last18_L_W_G"], b["touched_trades"]); print("   14-15 refused", b["dec14_15"]["refused"])
run = [k for k, v in V.items() if not v.get("not_run")]
out["_counts"] = {"variants_defined": len(V), "variants_run_on_36_days": len(run), "passed": sum(bool(V[k]["passes"]) for k in run), "passed_strict": sum(bool(V[k].get("strict")) for k in run),
                  "coin_toss_draws": sum(v["draws"] for v in C.values())}
print(out["_counts"]); json.dump(out, open(os.path.join(kit.HERE, "summary.json"), "w"), indent=1)
