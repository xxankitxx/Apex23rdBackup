"""s02: descriptive tables only (no rule is chosen here). The live account's 103 trades and c20_9y's 88 trades by
clock, calendar and sequence. Split expiry / normal because 61 of 103 account trades are on 4 expiry days."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)

res = lab.account()
A = tlib.acct_table(res)
A.to_pickle(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\acct_table.pkl")
print("account trades", len(A), "photo found for", int(A["w_mins_open"].notna().sum()))
print("check a_mins_open vs w_mins_open max abs diff:", float((A.a_mins_open - A.w_mins_open).abs().max()))

def T(title, df, by):
    print(f"\n-- {title} --"); print(tlib.grp(df, by).to_string())

A["kind"] = np.where(A.expiry, "expiry", "normal")
T("ALL by expiry/normal", A, "kind")
A["hour"] = (A.a_mins_open // 60).astype(int)       # 0 = 09:15-10:15 ...
A["clock"] = pd.cut(A.a_mins_open, [0, 15, 30, 45, 75, 105, 165, 225, 255, 285, 315, 375],
                    labels=["0915-0930", "0930-0945", "0945-1000", "1000-1030", "1030-1100", "1100-1200", "1200-1300", "1300-1330", "1330-1400", "1400-1430", "1430-1530"])
T("clock (all days)", A, "clock")
T("clock x kind", A, ["kind", "clock"])
T("phase_bucket x kind", A, ["kind", "w_phase_bucket"])
A["first45"] = A.a_mins_open < 45
T("first 45 min x kind", A, ["kind", "first45"])
A["lunch"] = (A.a_mins_open >= 165) & (A.a_mins_open < 255)      # 12:00-13:30
T("lunch 12:00-13:30 x kind", A, ["kind", "lunch"])
A["last_hour"] = A.a_mins_open >= 315                              # 14:30 on
A["after1400"] = A.a_mins_open >= 285
T("after 14:00 x kind", A, ["kind", "after1400"])
T("after 14:30 x kind", A, ["kind", "last_hour"])

print("\n==== calendar ====")
T("weekday", A, "w_weekday")
T("dte", A, "w_dte")
T("day_before_expiry (normal days only)", A[~A.expiry], "w_day_before_expiry")
T("after_break", A, ["kind", "w_after_break"])
T("gap_filled", A, ["kind", "w_gap_filled"])
A["gap_with"] = np.sign(A.w_gap_pts)
T("gap direction with the trade (sign of gap_pts)", A, ["kind", "gap_with"])
print("\nper day (account):")
print(A.groupby("day").agg(n=("ret", "size"), wins=("win", "sum"), sum_ret=("ret", "sum"), dte=("w_dte", "first"), wd=("w_weekday", "first"),
                           dbe=("w_day_before_expiry", "first"), brk=("w_after_break", "first"), first_in=("time_in", "first")).to_string())

print("\n==== sequence (the ACCOUNT's own day so far) ====")
A["ord"] = np.where(A.a_n == 0, "1st", np.where(A.a_n == 1, "2nd", np.where(A.a_n == 2, "3rd", "4th+")))
T("order of trade x kind", A, ["kind", "ord"])
T("order of trade (all)", A, "ord")
A["first"] = A.a_n == 0
T("first vs later (all)", A, "first")
T("after a win / after a loss x kind", A[A.a_n > 0], ["kind", "a_last_won"])
T("after a LOSS: same side or opposite, x kind", A[(A.a_n > 0) & (A.a_last_won == False)], ["kind", "a_last_same_side"])
T("after a WIN: same side or opposite, x kind", A[(A.a_n > 0) & (A.a_last_won == True)], ["kind", "a_last_same_side"])
A["streakb"] = A.a_streak.clip(-3, 3)
T("streak (-k losses in a row, +k wins) x kind", A, ["kind", "streakb"])
A["nlossb"] = A.a_n_loss.clip(0, 4)
T("losses so far today x kind", A, ["kind", "nlossb"])
A["losing_day"] = A.a_ret_today < 0
T("3rd+ trade on a day that is DOWN so far, x kind", A[A.a_n >= 2], ["kind", "losing_day"])
A["ret_b"] = pd.cut(A.a_ret_today, [-100, -20, -10, -0.001, 0.001, 10, 30, 1000], labels=["<-20", "-20..-10", "-10..0", "0(first)", "0..10", "10..30", ">30"])
T("day P&L so far x kind", A, ["kind", "ret_b"])
A["since_loss_b"] = pd.cut(A.a_since_last_loss_s, [0, 120, 300, 600, 1800, 1e6], labels=["<2m", "2-5m", "5-10m", "10-30m", ">30m"])
T("time since the account's last LOSS x kind", A, ["kind", "since_loss_b"])
A["since_exit_b"] = pd.cut(A.a_since_last_exit_s, [0, 120, 300, 600, 1800, 1e6], labels=["<2m", "2-5m", "5-10m", "10-30m", ">30m"])
T("time since the account's last EXIT x kind", A, ["kind", "since_exit_b"])
T("last loss same side? (any time earlier today)", A[A.a_n_loss > 0], ["kind", "a_last_loss_same_side"])
T("losses on the SAME side so far", A, ["kind", A.a_n_loss_same_side.clip(0, 3)])

print("\n==== other books' day (photo items all_*) ====")
A["allwin_b"] = pd.cut(A.w_all_win_today, [0, 0.35, 0.45, 0.55, 1.0], include_lowest=True)
T("all_win_today x kind", A, ["kind", "allwin_b"])
T("all_last_same_won x kind", A, ["kind", "w_all_last_same_won"])
T("all_last5_same_win x kind", A, ["kind", "w_all_last5_same_win"])
A["alls_b"] = pd.cut(A.w_all_last_same_s, [0, 30, 120, 600, 1e6], include_lowest=True)
T("all_last_same_s x kind", A, ["kind", "alls_b"])
A["osm_b"] = pd.cut(A.w_open_side_min, [-1e6, 5, 30, 90, 1e6])
T("open_side_min x kind", A, ["kind", "osm_b"])
T("req_first / req_retry_n", A, ["w_req_first", "w_req_retry_n"])
T("event", A, "w_event")

print("\n==== c20_9y own trades (88), book-own state from the photograph ====")
df = lab.trades()
C = df[df.book == "c20_9y"].copy(); C["ret"] = C.ret_pct; C["kind"] = np.where(C.expiry_day, "expiry", "normal")
C["clock"] = pd.cut(C.w_mins_open, [0, 15, 30, 45, 75, 105, 165, 225, 255, 285, 315, 375],
                    labels=["0915-0930", "0930-0945", "0945-1000", "1000-1030", "1030-1100", "1100-1200", "1200-1300", "1300-1330", "1330-1400", "1400-1430", "1430-1530"])
T("c20_9y clock x kind", C, ["kind", "clock"])
T("c20_9y n_today (book)", C, ["kind", C.w_n_today.clip(0, 4)])
T("c20_9y streak (book)", C, ["kind", C.w_streak.clip(-3, 3)])
T("c20_9y n_losses_today", C, ["kind", C.w_n_losses_today.clip(0, 4)])
T("c20_9y last_won x last_same_side", C, ["kind", "w_last_won", "w_last_same_side"])
T("c20_9y day_before_expiry (normal days)", C[C.kind == "normal"], "w_day_before_expiry")
