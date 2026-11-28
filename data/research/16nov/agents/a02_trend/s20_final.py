"""s20: the numbers quoted in the report for the one lead that clears the brief's bar and for the faults.
(1) `normal day and hmm_p < 0.8`: lab.veto_test on c20_9y and each sibling, the live account, a c20_9y-only account,
    the blocked trades one by one, first against second half of the discovery sessions.
(2) faults: regime_with and adv_regime are labels of the entry mode; items missing before 10:15; all-in asymmetry."""
from common import *

df = load()
y = book(df, "c20_9y")


def block(w):
    return (not w.get("expiry_day")) and w.get("hmm_p") is not None and w["hmm_p"] < 0.8


def admit(trig, m, t, taken, books):
    return "veto: normal day, hmm_p < 0.8" if block(t.get("weather_trig") or {}) else None


def mask(row):
    return (not bool(row["expiry_day"])) and pd.notna(row["w_hmm_p"]) and row["w_hmm_p"] < 0.8


print("(1) VETO: (not w['expiry_day']) and w['hmm_p'] < 0.8   [True = block; a missing item takes the trade]")
for b in lab.LIVE_POOL:
    lab.veto_test(mask, books=[b])
base = lab.account()
new = lab.account(admit=admit)
print("live account, baseline:")
lab.summary(base, show=True)
print("live account, with the veto:")
lab.summary(new, show=True)
lab.compare(new, base)
b1, n1 = lab.account(members=["c20_9y"]), lab.account(members=["c20_9y"], admit=admit)
print("an account that copies c20_9y only, without and with the veto:")
lab.summary(b1, show=True)
lab.summary(n1, show=True)
lab.compare(n1, b1)
print("\nthe account's trades that the veto removes (baseline trades not in the new account) and the trades it takes instead:")
for d in sorted(base):
    old = {(t["src"], t["t_in"]): t for t in base[d]["trades"]}
    nw = {(t["src"], t["t_in"]): t for t in new[d]["trades"]}
    for k in sorted(set(old) - set(nw), key=lambda k: k[1]):
        t = old[k]
        print(f"   {d} removed {t['time_in']} {t['src']:7s} {t['rr']} {t['ret_pct']:+7.2f} %")
    for k in sorted(set(nw) - set(old), key=lambda k: k[1]):
        t = nw[k]
        print(f"   {d} NEW     {t['time_in']} {t['src']:7s} {t['rr']} {t['ret_pct']:+7.2f} %")
yn = y[~y.expiry_day.astype(bool)]
bl = yn[yn.w_hmm_p < 0.8]
print("\nc20_9y's own blocked trades:")
print(bl[["day", "time_in", "rr", "ret_pct", "w_hmm_p", "w_hmm_state", "w_mins_open"]].round(2).to_string(index=False))
for nm, sel in (("sessions to 4 Nov", bl.day <= "2026-11-04"), ("sessions from 6 Nov", bl.day > "2026-11-04")):
    z = bl[sel]
    print(f"   {nm}: {len(z)} blocked, {int((z.ret_pct > 0).sum())}W/{int((z.ret_pct <= 0).sum())}L, sum {z.ret_pct.sum():+.1f}")

print("\n(2) FAULTS")
y2 = y.copy()
y2["mode"] = np.where(y2.expiry_day.astype(bool), "expiry breakout", "normal pullback")
print("regime_with by entry mode (c20_9y):")
print(pd.crosstab(y2["mode"], y2.w_regime_with.astype(str)).to_string())
if "w_adv_regime" in y2.columns:
    print("adv_regime (the engine's regime advisor says veto) by entry mode:")
    print(pd.crosstab(y2["mode"], y2.w_adv_regime.astype(str)).to_string())
    for md, g in y2.groupby("mode"):
        for v, h in g.groupby(g.w_adv_regime.astype(str)):
            print(f"   {md}, adv_regime {v}: {len(h)} trades, {int((h.ret_pct > 0).sum())}W, mean {h.ret_pct.mean():+.2f}")
print("\nitems that do not exist before 10:15 (they need 61 one-minute marks) on c20_9y's 88 trades:")
for it in ("er60", "dir60", "reversals60", "ma_stack", "chop60", "er30", "with_share30", "z20", "ma20_slope", "hh_hl5", "er_day"):
    x = y["w_" + it]
    m = x.isna()
    print(f"   {it:13s} missing on {int(m.sum()):2d} trades; those trades: {int((y.ret_pct[m] > 0).sum())}W, mean {y.ret_pct[m].mean():+6.2f} %, sum {y.ret_pct[m].sum():+7.1f} "
          f"(the rest: mean {y.ret_pct[~m].mean():+6.2f})")
T = pd.read_csv(os.path.join(HERE, "out_s13_account.csv"))
print(f"\nall-in asymmetry: of the {len(T)} vetoes put on the account in s13, {int((T.p_shuffle <= 0.05).sum())} have a book-level shuffle p <= 0.05, "
      f"{int((T.blk_sum < 0).sum())} block trades that lose in sum, but only {int((T.acct_diff > 0).sum())} raise the account's sum "
      f"({int(((T.p_shuffle <= 0.05) & (T.blk_sum < 0) & (T.acct_diff <= 0)).sum())} have p <= 0.05 and a losing blocked sum and still LOWER the account).")
r26 = base["2026-10-26"]
print("26 Oct, the account's trades:", [(t["time_in"], t["src"], round(t["ret_pct"], 1)) for t in r26["trades"]], "day", r26["ret_day_pct"])
