import pandas as pd
from fnmatch import fnmatch
B=list(pd.read_csv('research/shadow30/books.csv').book)
G={ # agent: (subject, patterns); first match wins, exact names listed before wildcards
1:("Pullback family: gate, bracket and trail versions",["apex_edge","edge_*","spot_pb45*"]),
2:("Opening range and its relatives",["spot_orb45*","orbfade","spot_ft_prem10","mem_brk"]),
3:("12-minute breakout books",["spot_dc12_*"]),
4:("Dual and level-trail books",["spot_dual*","lvl_trail*"]),
5:("t28 books, part 1: entry conditions",["t28_d46","t28_gap","t28_dur20","t28_core","t28_all","t28_req","t28_cheap","t28_cheapK","t28_nohigh"]),
6:("t28 books, part 2: exits and fillers",["t28_*"]),
7:("Leader family, base versions",["c20_8x","c20_9*","RAW"]),
8:("Leader family, exit and pause versions",["fx_*","fr_*","rx_*","tp_*","pgb_*","pm_*","lw_*","st15_*","ts_*","thr_*"]),
9:("Expansion, false-break, channel and noise breakouts, expiry-day book",["sq_expand","rev_fbreak","ch_break","adv_expand","noise_brk","ec_noise_brk","itm_vw","summit_turn"]),
10:("Futures-led episode books",["m1.5*","m2.0*","m2.5*","gap3*","gap5*"]),
11:("Fades and comparison books",["fade*","straddle_spike","futures_only","random_entry","premium_momentum"]),
12:("Order-flow and breadth books n01, n02, n06",["n0*"]),
13:("Transmission, recruit, probability books s01, s03, p02, p05",["s0*","p0*"]),
14:("Accounts, part 1: how they choose among books",["conductor","conductor_sl","conductor_wp60","conductor_d1","conductor_fd","conductor_fo","conductor_xs","conductor_rt","conductor_v1","conductor_candidate","conductor_m","conductor_g*","conductor_f1","conductor_f2","conductor_f3","conductor_f4","conductor_f5","conductor_f6","conductor_ts","conductor_alt"]),
15:("Accounts, part 2: later accounts, Summit, the pair's shadows",["conductor_*","trial_*"]),
16:("Across all books: which days, situations and agreements between books made or lost the money",[])}
who={}
for b in B:
    who[b]=next((n for n,(s,ps) in G.items() if any(fnmatch(b,p) for p in ps)),None)
miss=[b for b in B if who[b] is None]; assert not miss,miss
L=["# Who studies which book. Every book is listed exactly once.",""]
for n,(s,_) in G.items(): x=[b for b in B if who[b]==n]; L.append(f"{n:02d}. {s} ({len(x)}): {' '.join(x)}")
open('research/shadow30/ASSIGN.md','w',encoding='utf8').write("\n".join(L)+f"\n\nTotal {len(B)} books.\n"); print("\n".join(L),len(B))
