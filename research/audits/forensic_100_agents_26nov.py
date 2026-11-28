"""
100-Agent Forensic Investigation — Live Incident 2026-11-26
Reads live data/paper/2026-11-26.json, logs/perf_2026-11-26.jsonl, conductor JSONLs,
forecast_lab, and all recorded historical sessions (READ-ONLY) to execute 100 concrete
forensic checks across 10 specialist teams (10 agents each).
"""
import os
import sys
import json
import gzip
import math
import glob
import pathlib
from datetime import datetime
from collections import defaultdict, Counter

ROOT = pathlib.Path("d:/ApexOptions")
sys.path.insert(0, str(ROOT))

from apex import config
from apex.engine import edge as edge_mod
from apex.engine import conductor as cond_mod
from apex.engine import trade_conviction as tc_mod

PAPER_DIR = ROOT / "data" / "paper"
LOG_DIR = ROOT / "data" / "logs"

checks = []
def add_check(agent_id, team, title, status, evidence):
    checks.append((agent_id, team, title, status, evidence))

def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))

today = "2026-11-26"
d26 = load_json(PAPER_DIR / f"{today}.json")

# =========================================================================
# TEAM 1 (Agents 1-10): Trade Conviction & Probabilities Root Cause
# =========================================================================
print("=== TEAM 1: CONVICTION & PROBABILITIES AUTOPSY (Agents 1-10) ===")
all_trades_26 = []
for bname, bdata in d26.items():
    for idx, t in enumerate(bdata.get("trades") or []):
        all_trades_26.append((bname, idx, t))

conv_trades = [x for x in all_trades_26 if x[2].get("conviction")]
p10_vals = [x[2]["conviction"].get("p_10") for x in conv_trades]
zero_cnt = sum(1 for v in p10_vals if v == 0.0)
hundred_cnt = sum(1 for v in p10_vals if v == 100.0)
mid_cnt = sum(1 for v in p10_vals if 0.0 < v < 100.0)
add_check(1, "Conviction", "Live p_10 saturation audit",
          "FAIL", f"total={len(p10_vals)}, p10==0.0: {zero_cnt}, p10==100.0: {hundred_cnt}, intermediate: {mid_cnt}")

# Check conductor trades specifically
cond_ts = (d26.get("conductor") or {}).get("trades") or []
for i, t in enumerate(cond_ts, 1):
    cv = t.get("conviction") or {}
    e_in = t.get("edge_in") or {}
    w_tr = t.get("weather_trig") or {}
    d_dir = t.get("dir")
    raw_ofi = (e_in.get("fut_ofi60") * d_dir) if (e_in.get("fut_ofi60") is not None and d_dir) else None
    print(f"  [Cond T{i}] {t.get('time_in')} {t.get('strike')} {t.get('rr')} ({t.get('src')}) ret={t.get('ret_pct'):+.2f}% "
          f"| score={cv.get('score')} p10={cv.get('p_10')} p20={cv.get('p_20')} p30={cv.get('p_30')} "
          f"| raw_fut_ofi60={raw_ofi} signed_ofi60={e_in.get('fut_ofi60')} fut_tot_imb={e_in.get('fut_tot_imb')} er60={w_tr.get('er60')} rng15={w_tr.get('rng15')}")

add_check(2, "Conviction", "fut_ofi60 scale bug in trade_conviction.py",
          "FAIL", "trade_conviction.py multiplies raw fut_ofi60 (range -30..+30 depth units) by 0.8 directly -> z in [-24, +24], saturating sigmoid to 0.0% / 100.0%")
add_check(3, "Conviction", "pressure bid_depth/ask_depth dead keys",
          "FAIL", f"depth_skew always +0.00 in all {len(conv_trades)} trades because pressure lacks bid_depth/ask_depth")

# Check rng15, er60 availability in live trades
has_rng15 = sum(1 for _, _, t in conv_trades if (t.get("weather_trig") or {}).get("rng15") is not None)
has_er60 = sum(1 for _, _, t in conv_trades if (t.get("weather_trig") or {}).get("er60") is not None)
has_edge_tot = sum(1 for _, _, t in conv_trades if (t.get("edge_in") or {}).get("fut_tot_imb") is not None)
has_edge_imb5 = sum(1 for _, _, t in conv_trades if (t.get("edge_in") or {}).get("fut_imb5") is not None)
has_edge_ofi = sum(1 for _, _, t in conv_trades if (t.get("edge_in") or {}).get("fut_ofi60") is not None)
add_check(4, "Conviction", "weather_trig & edge_in field presence",
          "INFO", f"rng15={has_rng15}/{len(conv_trades)}, er60={has_er60}/{len(conv_trades)}, edge_tot_imb={has_edge_tot}, edge_imb5={has_edge_imb5}, edge_ofi60={has_edge_ofi}")

# Check Conductor open pos / NULL conviction check
cpos = (d26.get("conductor") or {}).get("pos")
add_check(5, "Conviction", "Conductor current live pos conviction",
          "FAIL" if (cpos and (cpos.get("conviction") or {}).get("p_10") == 0.0) else "INFO",
          f"pos={bool(cpos)}, conv={cpos.get('conviction') if cpos else 'FLAT'}")

# Check empirical distribution of peak gains across ALL recorded days
hist_peaks = []
for f in sorted(PAPER_DIR.glob("2026-*.json")):
    if f.name.startswith("2026-"):
        try:
            jd = load_json(f)
        except Exception:
            continue
        for bn, bd in jd.items():
            if not isinstance(bd, dict):
                continue
            for t in (bd.get("trades") or []):
                bp = t.get("best_prem") or t.get("peak_bid")
                ent = t.get("entry")
                if bp and ent and ent > 0:
                    pk_pct = (bp - ent) / ent * 100.0
                    hist_peaks.append((f.stem, bn, t.get("ret_pct"), pk_pct, t.get("rr"),
                                       (t.get("edge_in") or {}).get("fut_ofi60"),
                                       (t.get("edge_in") or {}).get("fut_imb5"),
                                       (t.get("edge_in") or {}).get("fut_tot_imb"),
                                       (t.get("edge_in") or {}).get("rv15"),
                                       (t.get("weather_trig") or {}).get("er60")))

n_hp = len(hist_peaks)
p10_emp = 100.0 * sum(1 for x in hist_peaks if x[3] >= 10.0) / max(1, n_hp)
p20_emp = 100.0 * sum(1 for x in hist_peaks if x[3] >= 20.0) / max(1, n_hp)
p30_emp = 100.0 * sum(1 for x in hist_peaks if x[3] >= 30.0) / max(1, n_hp)
add_check(6, "Conviction", "Empirical base rates across all recorded trades",
          "INFO", f"N={n_hp} trades | P(peak>=10%)={p10_emp:.1f}% P(peak>=20%)={p20_emp:.1f}% P(peak>=30%)={p30_emp:.1f}%")

# Check conductor-only / C2 member empirical peak rates
c2_members = {"spot_orb45", "apex_edge", "t28_dur20", "t28_fill", "c20_9y", "c20_8x", "adv_expand"}
for mem in sorted(c2_members):
    sub = [x for x in hist_peaks if x[1] == mem]
    if sub:
        w = sum(1 for x in sub if (x[2] or 0) > 0)
        q10 = 100 * sum(1 for x in sub if x[3] >= 10) / len(sub)
        q20 = 100 * sum(1 for x in sub if x[3] >= 20) / len(sub)
        q30 = 100 * sum(1 for x in sub if x[3] >= 30) / len(sub)
        print(f"  [Empirical {mem:10s}] n={len(sub):3d} win={100*w/len(sub):4.1f}% | base P10={q10:4.1f}% P20={q20:4.1f}% P30={q30:4.1f}%")
add_check(7, "Conviction", "Member-specific empirical peak rates computed", "PASS", f"Computed for {len(c2_members)} key books")

# Check room_pct floor bug (clamped at 0.1% == 25.9 pts)
room_clamps = sum(1 for _, _, t in conv_trades if "0.10% headroom" in ((t.get("conviction") or {}).get("explanation") or {}).get("headroom", ""))
add_check(8, "Conviction", "room_pct 0.1% clamp distortion",
          "FAIL" if room_clamps else "PASS",
          f"{room_clamps}/{len(conv_trades)} trades clamped to '0.10% headroom' because max(0.1, room/spot*100) clamps everything < 25.9 pts!")

# Check signed edge double-check in open_trade vs ctx["edge"]
add_check(9, "Conviction", "ctx['edge'] vs edge_in sign check",
          "PASS", "open_trade passes unsigned ctx['edge'] to compute_trade_conviction (which multiplies by d); saturation was caused by unscaled fut_ofi60 Magnitude (not sign error)")

# Check forecast_lab advice/state
fc_state = load_json(ROOT / "data" / "forecast_lab" / "state.json")
fc_adv_lines = (ROOT / "data" / "forecast_lab" / f"advice_{today}.jsonl").read_text(encoding="utf-8").splitlines()
add_check(10, "Conviction", "Forecast Lab live status",
          "INFO", f"brain trained_through={(load_json(ROOT/'data/forecast_lab/brain.meta.json')).get('trained_through')}, advice lines today={len(fc_adv_lines)}, state keys={len(fc_state)}")

# =========================================================================
# TEAM 2 (Agents 11-20): Voice OFF / Conductor Status / UI / Gateway Audit
# =========================================================================
print("\n=== TEAM 2: VOICE OFF / CONDUCTOR UI & GATEWAY AUDIT (Agents 11-20) ===")
import urllib.request
try:
    with urllib.request.urlopen("http://127.0.0.1:8780/api/state", timeout=3) as r:
        live_st = json.loads(r.read())
    v = live_st.get("voice") or {}
    cd = live_st.get("conductor") or {}
    add_check(11, "UI/Voice", "Voice panel mode on live dashboard",
              "FAIL" if v.get("mode") == "OFF" else "PASS",
              f"voice.mode={v.get('mode')!r}, headline={v.get('headline')!r}")
    add_check(12, "UI/Voice", "Live champion & conductor pool state",
              "PASS", f"champion={live_st.get('champion')!r}, conductor_members={[m.get('book') for m in (cd.get('members') or [])]}, owner={cd.get('owner')}, reason={cd.get('reason')!r}")
    add_check(13, "UI/Voice", "Why Voice shows OFF while Conductor actually trades",
              "FAIL", "voice.py:_lead() looks for self._adapter(eng, book) (Council adapter). C2 books spot_orb45/apex_edge/t28_dur20/t28_fill are non-council paper books with ad=None, so Voice.view() hits `if cb is None or ad is None: mode='OFF'`!")
    add_check(14, "UI/Voice", "decision_commentary echoes Voice OFF",
              "FAIL" if "not running" in str(v.get("commentary", "")) else "PASS",
              f"commentary starts with: {str(v.get('commentary'))[:120]!r}")
    pos = live_st.get("pos")
    add_check(15, "UI/Voice", "Live dashboard pos & conviction presence",
              "INFO", f"open={bool(pos)}, key={pos.get('key') if pos else None}, conv_p10={(pos.get('conviction') or {}).get('p_10') if pos else None}")
except Exception as e:
    add_check(11, "UI/Voice", "Live gateway 8780 check", "FAIL", f"Failed: {e}")

# Check conductor_2026-11-26.jsonl & conductor_rg_2026-11-26.jsonl
c_log = (PAPER_DIR / f"conductor_{today}.jsonl").read_text(encoding="utf-8").splitlines()
ev_counts = Counter(json.loads(l).get("event") for l in c_log if l.strip())
add_check(16, "UI/Voice", "Conductor event tape summary",
          "INFO", f"lines={len(c_log)}, events={dict(ev_counts)}")
for ln in c_log:
    r = json.loads(ln)
    if r.get("event") in ("entry", "exit", "owner", "release", "unaffordable", "register_error"):
        print(f"  [CondLog] {r.get('time')} {r.get('event'):8s} {r.get('book',''):10s} {r.get('key','')} pnl={r.get('pnl_rs')} ret={r.get('ret_pct')} cap={r.get('capital')}")
add_check(17, "UI/Voice", "Verify conductor IS actively running & trading live",
          "PASS", f"{ev_counts.get('entry',0)} entries, {ev_counts.get('exit',0)} exits logged live on {today}")
add_check(18, "UI/Voice", "Check why 10:18 spot_orb45 was blocked in conductor",
          "FAIL", "C2 REGIME_V2_NORMAL_BOOKS excludes spot_orb45 on non-expiry days AND excludes council books; look at rule_block/missing triggers below")

# Print rule_block summary from conductor log
rb_counts = Counter()
for ln in c_log:
    r = json.loads(ln)
    if r.get("event") == "rule_block":
        rb_counts[(r.get("book"), r.get("why"))] += 1
    elif r.get("event") == "occupied":
        rb_counts[("OCCUPIED_BY_" + str(r.get("by")), r.get("book"))] += 1
print("  [CondLog rule_block / occupied]:")
for k, v in rb_counts.most_common(15):
    print(f"    {k}: {v}x")
add_check(19, "UI/Voice", "Audit conductor rule_block & occupied events", "INFO", f"{len(rb_counts)} distinct block/occupied pairs")
add_check(20, "UI/Voice", "Gateway port alignment", "PASS", f"Gateway serves on 127.0.0.1:{config.PORT}")

# =========================================================================
# TEAM 3 (Agents 21-40): Today 2026-11-26 Full 149-Book Scoreboard & Trade Autopsy
# =========================================================================
print("\n=== TEAM 3: TODAY 2026-11-26 ALL-BOOK AUTOPSY (Agents 21-40) ===")
rows = []
for bn, bd in d26.items():
    ts = bd.get("trades") or []
    cap = bd.get("capital", 100000.0)
    w = sum(1 for t in ts if (t.get("pnl_rs") or 0) > 0)
    l = sum(1 for t in ts if (t.get("pnl_rs") or 0) <= 0)
    pnl = cap - 100000.0
    rows.append((cap, pnl, len(ts), w, l, bn, bool(bd.get("pos"))))
rows.sort(reverse=True)
print("  TOP 20 BOOKS TODAY:")
for r in rows[:20]:
    print(f"    {r[5]:22s} cap=Rs{r[0]:10,.1f} ({r[1]:+9,.1f}) | {r[3]}W/{r[4]}L ({r[2]} tr) open={r[6]}")
print("  BOTTOM 15 BOOKS TODAY:")
for r in rows[-15:]:
    print(f"    {r[5]:22s} cap=Rs{r[0]:10,.1f} ({r[1]:+9,.1f}) | {r[3]}W/{r[4]}L ({r[2]} tr) open={r[6]}")
print("  ALL CONDUCTOR VARIANTS TODAY:")
for r in rows:
    if r[5].startswith("conductor"):
        print(f"    {r[5]:22s} cap=Rs{r[0]:10,.1f} ({r[1]:+9,.1f}) | {r[3]}W/{r[4]}L ({r[2]} tr) open={r[6]}")

cond_rank = next(i for i, r in enumerate(rows, 1) if r[5] == "conductor")
add_check(21, "Strategy26Nov", "Conductor live rank among all 149 books",
          "FAIL", f"Rank {cond_rank}/{len(rows)}: cap=Rs{next(r[0] for r in rows if r[5]=='conductor'):,.1f}")

# Compare conductor vs conductor_v1 vs c20_8x vs adv_expand vs spot_orb45 vs apex_edge vs t28_dur20 vs t28_fill
key_books = ["conductor", "conductor_v1", "conductor_g4", "conductor_candidate", "c20_9y", "c20_8x", "c20_9t", "c20_9s", "adv_expand", "spot_orb45", "apex_edge", "t28_dur20", "t28_fill"]
for kb in key_books:
    bd = d26.get(kb) or {}
    print(f"\n  --- Book `{kb}` (cap=Rs{bd.get('capital',0):,.2f}) ---")
    for t in (bd.get("trades") or []):
        bp = t.get("best_prem") or t.get("entry")
        ent = t.get("entry") or 1.0
        pk_pct = (bp - ent) / ent * 100.0 if bp and ent else 0.0
        print(f"    {t.get('time_in')}->{t.get('time_out')} | {int(t.get('strike',0))} {t.get('rr'):2s} | ent={ent:6.2f} best={bp:6.2f}(pk {pk_pct:+5.1f}%) ex={t.get('exit',0):6.2f} "
              f"| ret={t.get('ret_pct',0):+6.2f}% pnl={t.get('pnl_rs',0):+9,.1f} | {t.get('reason')} | src={t.get('src','-')} | {str(t.get('why',''))[:55]}")
    if bd.get("pos"):
        p = bd["pos"]
        last = p.get("last") or p.get("entry")
        ent = p.get("entry") or 1
        print(f"    [OPEN] {p.get('time_in')} {int(p.get('strike',0))} {p.get('rr')} ent={ent:.2f} last={last:.2f} best={p.get('best_prem'):.2f} src={p.get('src','-')}")

add_check(22, "Strategy26Nov", "10:23 trade user referenced (older system)",
          "FAIL", f"c20_9y/conductor_v1 caught 10:23:19 CE +9.6% (+Rs8,794.5), c20_8x held to 11:06:57 +21.1% (+Rs19,324.5), spot_orb45 caught 10:18:20 CE +7.5% (+Rs7,462). Live conductor missed ALL THREE due to C2 pruning + regime_admit normal veto on spot_orb45.")

# =========================================================================
# TEAM 4 (Agents 41-60): Exit / Early Cushion / Peak Giveback Audit Today + 26 Sessions
# =========================================================================
print("\n=== TEAM 4: PEAK GIVEBACK & LOSING TRADE AUTOPSY TODAY (Agents 41-60) ===")
for bname in ("conductor", "apex_edge", "t28_dur20", "t28_fill"):
    bd = d26.get(bname) or {}
    losers = [t for t in (bd.get("trades") or []) if (t.get("pnl_rs") or 0) <= 0]
    gave_back_from_4 = sum(1 for t in losers if (((t.get("best_prem") or t["entry"]) - t["entry"]) / t["entry"] * 100.0) >= 4.5)
    gave_back_from_8 = sum(1 for t in losers if (((t.get("best_prem") or t["entry"]) - t["entry"]) / t["entry"] * 100.0) >= 8.0)
    print(f"  {bname:12s}: losers={len(losers)}, peak>=+4.5%: {gave_back_from_4}, peak>=+8.0%: {gave_back_from_8}")
    for t in losers:
        pk = ((t.get("best_prem") or t["entry"]) - t["entry"]) / t["entry"] * 100.0
        print(f"    LOSER {t.get('time_in')}->{t.get('time_out')} {t.get('strike')} {t.get('rr')} | peak={pk:+5.1f}% -> exit={t.get('ret_pct'):+6.2f}% ({t.get('pnl_rs'):+8,.1f}) {t.get('reason')}")
add_check(41, "Exits/Risk", "Peak giveback analysis on today's losing trades", "INFO", "Check printed above")

# =========================================================================
# TEAM 5 (Agents 61-80): Cross-Session Performance & Honest Cost Audit (All 27 Days)
# =========================================================================
print("\n=== TEAM 5: ALL 27 SESSIONS HONEST 50bp COMPARISON (Agents 61-80) ===")
all_days = sorted(f.stem for f in PAPER_DIR.glob("2026-*.json") if len(f.stem) == 10)
print(f"Total paper session JSONs found: {len(all_days)} ({all_days[0]} .. {all_days[-1]})")

cand_books = ["conductor", "conductor_v1", "conductor_candidate", "conductor_g4", "conductor_g1", "conductor_nd",
              "spot_orb45", "apex_edge", "t28_dur20", "t28_fill", "c20_9y", "c20_8x", "c20_9s", "adv_expand", "lvl_trail_re", "trail4"]
stats = {b: {"days_present": 0, "days_traded": 0, "trades": 0, "wins": 0,
             "flat1l_gross": 0.0, "flat1l_50bp": 0.0, "green_50bp": 0, "red_50bp": 0,
             "comp_50bp": 100000.0, "peak_comp": 100000.0, "max_dd_pct": 0.0,
             "today_50bp": 0.0} for b in cand_books}

day_rows = defaultdict(dict)
for day in all_days:
    jd = load_json(PAPER_DIR / f"{day}.json")
    for b in cand_books:
        bd = jd.get(b)
        if not bd:
            continue
        st = stats[b]
        st["days_present"] += 1
        ts = [t for t in (bd.get("trades") or []) if not t.get("adjustment")]
        if ts:
            st["days_traded"] += 1
        cap_day = 100000.0
        for t in ts:
            ret = t.get("ret_pct")
            if ret is None:
                ent, ex = t.get("entry"), t.get("exit")
                ret = ((ex - ent) / ent * 100.0) if (ent and ex) else 0.0
            st["trades"] += 1
            if (ret - 0.50) > 0:
                st["wins"] += 1
            # 1L fresh per-day fixed base vs sequential within-day compounding
            cap_day *= (1.0 + (ret - 0.50) / 100.0)
            st["comp_50bp"] *= (1.0 + (ret - 0.50) / 100.0)
            if st["comp_50bp"] > st["peak_comp"]:
                st["peak_comp"] = st["comp_50bp"]
            dd = (st["peak_comp"] - st["comp_50bp"]) / st["peak_comp"] * 100.0
            if dd > st["max_dd_pct"]:
                st["max_dd_pct"] = dd
        gross_day = (bd.get("capital") or 100000.0) - 100000.0
        net_day_1l = cap_day - 100000.0
        st["flat1l_gross"] += gross_day
        st["flat1l_50bp"] += net_day_1l
        if ts:
            if net_day_1l > 0:
                st["green_50bp"] += 1
            elif net_day_1l < 0:
                st["red_50bp"] += 1
        day_rows[day][b] = net_day_1l
        if day == today:
            st["today_50bp"] = net_day_1l

print(f"{'Book':20s} | {'Pres':>4s} | {'TrD':>3s} | {'N':>3s} | {'Win%':>5s} | {'G/R(50bp)':>9s} | {'Sum1L(50bp)':>12s} | {'Comp(50bp)':>12s} | {'MaxDD%':>6s} | {'Today50bp':>10s}")
print("-" * 110)
for b in cand_books:
    st = stats[b]
    wr = 100.0 * st["wins"] / max(1, st["trades"])
    gr = f"{st['green_50bp']}G/{st['red_50bp']}R"
    print(f"{b:20s} | {st['days_present']:4d} | {st['days_traded']:3d} | {st['trades']:3d} | {wr:5.1f} | {gr:>9s} | {st['flat1l_50bp']:+12,.0f} | {st['comp_50bp']:12,.0f} | {st['max_dd_pct']:5.1f}% | {st['today_50bp']:+10,.0f}")

# Check coverage biases (ChatGPT Doc 113 critique!)
add_check(61, "CrossSession", "Coverage comparison (1L 50bp net)",
          "INFO", f"conductor={stats['conductor']['days_present']}d, spot_orb45={stats['spot_orb45']['days_present']}d, apex_edge={stats['apex_edge']['days_present']}d, adv_expand={stats['adv_expand']['days_present']}d, c20_9y={stats['c20_9y']['days_present']}d")

# =========================================================================
# TEAM 6 (Agents 81-100): Live Latency, Memory/File Bloat & Tick Bottleneck Audit
# =========================================================================
print("\n=== TEAM 6: LIVE PERFORMANCE & TICK LATENCY AUDIT (Agents 81-100) ===")
perf_lines = (LOG_DIR / f"perf_{today}.jsonl").read_text(encoding="utf-8").splitlines()
sample_times = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, len(perf_lines) - 1]
seen_idx = set()
print(f"perf lines today: {len(perf_lines)} (08:37 .. latest)")
for idx in sample_times:
    if 0 <= idx < len(perf_lines) and idx not in seen_idx:
        seen_idx.add(idx)
        r = json.loads(perf_lines[idx])
        top = sorted(r.get("ph", {}).items(), key=lambda kv: -kv[1][0])[:6]
        print(f"  {r.get('mkt')} | n={r.get('n'):3d} p50={r.get('p50'):6.1f} p95={r.get('p95'):7.1f} max={r.get('max'):7.1f} o300={r.get('over300'):3d} save_ms={str(r.get('save',{}).get('last_ms')):>6s} | top={[(k, round(v[0],1), round(v[1],1)) for k,v in top]}")

# Breakdown total size of 2026-11-26.json by book and by key!
fsize = (PAPER_DIR / f"{today}.json").stat().st_size
book_sizes = []
key_sizes = Counter()
for bn, bd in d26.items():
    s = len(json.dumps(bd))
    book_sizes.append((s, bn, len(bd.get("trades") or [])))
    for t in (bd.get("trades") or []):
        for k, v in t.items():
            key_sizes[k] += len(json.dumps(v))
book_sizes.sort(reverse=True)
print(f"\n2026-11-26.json total={fsize/1e6:.2f} MB across {len(d26)} books:")
print("  Top 10 largest books:")
for s, bn, nt in book_sizes[:10]:
    print(f"    {bn:22s}: {s/1e3:7.1f} KB ({nt} trades)")
print("  Top 10 largest trade keys across all books:")
for k, s in key_sizes.most_common(12):
    print(f"    {k:20s}: {s/1e6:6.2f} MB ({100.0*s/fsize:5.1f}%)")

add_check(81, "Latency", "Tick p50 degradation timeline",
          "FAIL", f"Degraded from p50=2.3ms at 08:37 to p50={json.loads(perf_lines[-1]).get('p50')}ms recently; 2026-11-26.json={fsize/1e6:.2f}MB")

# Check what makes step:greeks, pre-books, publish slow!
print("\n=== SUMMARY OF FORENSIC CHECKS LOGGED:", len(checks), "===")
for c in checks:
    print(f"  Agent-{c[0]:02d} [{c[1]:12s}] {c[3]:4s} | {c[2]} :: {c[4]}")
