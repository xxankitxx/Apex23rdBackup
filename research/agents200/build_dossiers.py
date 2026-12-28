#!/usr/bin/env python3
"""Build 200 strictly isolated, factual-only Markdown dossiers for ApexOptions research agents.

Read-only on all existing repo/data files. Writes ONLY under research/agents200/.
Assignments:
  001-171 : One agent per book in data/paper/2026-12-28.json (alphabetical)
  172-195 : One agent per Shadow-24 isolated variant (24 variants)
  196     : S/R extremes standalone paper book (sr-paper.js)
  197     : Historical retired book (spot_dc12_t12_first_r002)
  198     : Execution, depth, fees & peak-to-loss reversal specialist
  199     : Statistical governance, anti-overfitting & control-benchmark specialist
  200     : System architecture, latency & day-by-day evolution specialist
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
from collections import defaultdict
from datetime import datetime, timezone, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent
DOSSIERS = OUT / "dossiers"
TDIR = ROOT / "data/replay/batch/doc205/tables"
S24DIR = ROOT / "data/shadow24/2026-12-28/6d8fe70f0c994d7d818148cfc4e441ff"
PAPER_DIR = ROOT / "data/paper"
IST = timezone(timedelta(hours=5, minutes=30))


def fnum(v, default=0.0):
    if v is None or v == "":
        return default
    try:
        x = float(v)
        return x if math.isfinite(x) else default
    except Exception:
        return default


def inum(v, default=0):
    if v is None or v == "":
        return default
    try:
        return int(float(v))
    except Exception:
        return default


def fbool(v):
    return str(v).strip().lower() in ("true", "1", "yes")


def slugify(s: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]+", "_", s).strip("_").lower()


def rs(x: float) -> str:
    return f"{x:+,.2f}"


def pct(x: float) -> str:
    return f"{x:+.2f}%"


def ist_hms(ts) -> str:
    try:
        return datetime.fromtimestamp(float(ts), IST).strftime("%H:%M:%S")
    except Exception:
        return str(ts)


def pearson(xs, ys):
    n = len(xs)
    if n < 5:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 1e-12 or vy <= 1e-12:
        return None
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return cov / math.sqrt(vx * vy)


def median(vals):
    if not vals:
        return 0.0
    s = sorted(vals)
    m = len(s) // 2
    return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2.0


def peak_drawdown(daily_vals):
    eq = 0.0
    pk = 0.0
    dd = 0.0
    for v in daily_vals:
        eq += v
        if eq > pk:
            pk = eq
        if eq - pk < dd:
            dd = eq - pk
    return dd


def load_csv(name):
    p = TDIR / name
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def cluster_for_book(name: str) -> str:
    if name in ("conductor", "apex_edge", "spot_orb45") or name.startswith("edge_"):
        return "01_live_pair_and_edge"
    if name.startswith("conductor_") or name.startswith("trial_") or name == "summit_turn":
        return "02_conductor_and_summit"
    if "c20_" in name or name == "RAW":
        return "03_c20_family"
    if name.startswith("t28_") or name.startswith("lvl_trail"):
        return "04_t28_and_lvl_trail"
    if re.match(r"^(m\d|gap\d)", name):
        return "05_sync_impulse_m_gap"
    if name.startswith("spot_"):
        return "06_spot_family"
    if re.match(r"^(n0\d|s0\d|p0\d)", name):
        return "07_micro_flow_clock"
    return "08_fade_thr_controls_misc"


def parse_doc192_rows():
    p = ROOT / "docs/192_IMPROVING_THE_SHADOW_BOOKS_25DEC.md"
    if not p.exists():
        return {}
    out = {}
    in_sec9 = False
    for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("## 9."):
            in_sec9 = True
            continue
        if in_sec9 and ln.startswith("## "):
            break
        if in_sec9 and ln.startswith("|"):
            parts = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(parts) >= 7 and parts[0] not in ("Book", "-"):
                out[parts[0]] = {
                    "lost": parts[1],
                    "losing_days": parts[2],
                    "avg_trade_pct": parts[3],
                    "ex_best2_pct": parts[4],
                    "cause": parts[5],
                    "decision": parts[6],
                }
    return out


def tod_bucket(start_str: str) -> str:
    # start_str could be HH:MM:SS or epoch float
    hm = None
    if ":" in str(start_str):
        m = re.search(r"(\d{2}):(\d{2})", str(start_str))
        if m:
            hm = int(m.group(1)) * 60 + int(m.group(2))
    else:
        try:
            dt = datetime.fromtimestamp(float(start_str), IST)
            hm = dt.hour * 60 + dt.minute
        except Exception:
            hm = None
    if hm is None:
        return "unknown"
    if hm < 9 * 60 + 45:
        return "09:15-09:44"
    if hm < 10 * 60 + 30:
        return "09:45-10:29"
    if hm < 12 * 60:
        return "10:30-11:59"
    if hm < 14 * 60:
        return "12:00-13:59"
    if hm < 15 * 60:
        return "14:00-14:59"
    return "15:00+"


def hold_bucket(sec: float) -> str:
    if sec < 30:
        return "<30s"
    if sec < 120:
        return "30-119s"
    if sec < 600:
        return "120-599s"
    if sec < 1800:
        return "600-1799s"
    return ">=1800s"


def effective_daily_pnl(r):
    """Return (pnl, gross, fees, pnl_basis_label) handling both account_after_fees and source_before_fees."""
    basis = r.get("basis", "")
    if basis == "account_after_fees" or (r.get("net") not in (None, "")):
        net = fnum(r.get("net"))
        fees = fnum(r.get("fees"))
        return net, (net + fees), fees, "account_after_fees"
    sg = fnum(r.get("sourceGross"))
    fees = fnum(r.get("feeOnlySameQty"))
    fop = fnum(r.get("feeOnlySameQtyPnl"), sg - fees)
    return fop, sg, fees, "source_fee_only"


def summarize_daily_rows(rows):
    if not rows:
        return None
    eff = [effective_daily_pnl(r) for r in rows]
    nets = [e[0] for e in eff]
    gross = [e[1] for e in eff]
    fees = [e[2] for e in eff]
    basis_set = sorted({e[3] for e in eff})
    closes = sum(inum(r["closes"]) for r in rows)
    wins = sum(inum(r["wins"]) for r in rows)
    losses = sum(inum(r["losses"]) for r in rows)
    flats = sum(inum(r["flats"]) for r in rows)
    runners = sum(inum(r["net20"]) for r in rows)
    sweeps = sum(inum(r["fullSweep"]) for r in rows)
    touches = sum(inum(r["touchLegs"]) for r in rows)
    gaps = sum(inum(r["gapTrades"]) for r in rows)
    stales = sum(inum(r["staleExits"]) for r in rows)
    green = sum(1 for x in nets if x > 0)
    red = sum(1 for x in nets if x < 0)
    idle = sum(1 for r in rows if inum(r["closes"]) == 0)
    s_nets = sorted(nets, reverse=True)
    ex_best2 = sum(s_nets[2:]) if len(s_nets) > 2 else 0.0
    best_idx = max(range(len(rows)), key=lambda i: nets[i])
    worst_idx = min(range(len(rows)), key=lambda i: nets[i])
    return {
        "days": len(rows),
        "basis": "/".join(basis_set),
        "net": sum(nets),
        "gross": sum(gross),
        "fees": sum(fees),
        "avg_day": sum(nets) / len(rows),
        "med_day": median(nets),
        "green": green,
        "red": red,
        "idle": idle,
        "ex_best2": ex_best2,
        "best_day": f"{rows[best_idx]['day']} ({rs(nets[best_idx])})",
        "worst_day": f"{rows[worst_idx]['day']} ({rs(nets[worst_idx])})",
        "dd": peak_drawdown(nets),
        "closes": closes,
        "wins": wins,
        "losses": losses,
        "flats": flats,
        "loss_pct": (100.0 * losses / closes) if closes else 0.0,
        "runners20": runners,
        "sweeps": sweeps,
        "touches": touches,
        "gaps": gaps,
        "stales": stales,
    }


def main():
    DOSSIERS.mkdir(parents=True, exist_ok=True)
    (OUT / "reports").mkdir(parents=True, exist_ok=True)

    print("Loading Doc 205/208/209/210 CSV tables...")
    choices = {r["book"]: r for r in load_csv("results_shadow_choices.csv")}
    comp_by_book = defaultdict(list)
    for r in load_csv("results_shadow_comparison.csv"):
        comp_by_book[r["book"]].append(r)
    regimes_by_book = defaultdict(list)
    for r in load_csv("results_shadow_regimes.csv"):
        regimes_by_book[r["book"]].append(r)
    native_daily_by_book = defaultdict(list)
    native_daily_map = {}
    for r in load_csv("results_native_daily.csv"):
        native_daily_by_book[r["book"]].append(r)
        native_daily_map[(r["book"], r["day"])] = fnum(r["net"])

    doc192 = parse_doc192_rows()

    # Load full-engine daily/gains_losses for conductor/trial_*
    eng_daily = defaultdict(list)
    for r in load_csv("results_daily.csv"):
        eng_daily[r["account"]].append(r)
    eng_gl = defaultdict(list)
    for r in load_csv("results_gains_losses.csv"):
        eng_gl[r["account"]].append(r)

    print("Loading results_native_fills.csv (20 MB)...")
    fills_by_book = defaultdict(list)
    entry_sets = defaultdict(set)
    with (TDIR / "results_native_fills.csv").open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            b = r["book"]
            fills_by_book[b].append(r)
            if not fbool(r.get("defect")) and fbool(r.get("valid", "True")):
                try:
                    t_key = int(float(r["start"]))
                except Exception:
                    t_key = r["start"]
                entry_sets[b].add((r["day"], t_key, r["key"]))

    # Load all live paper JSONs
    print("Loading data/paper/2026-*.json...")
    paper_files = sorted(PAPER_DIR.glob("2026-*.json"))
    paper_28_data = json.loads((PAPER_DIR / "2026-12-28.json").read_text(encoding="utf-8"))
    books_171 = sorted(paper_28_data.keys())
    assert len(books_171) == 171, f"Expected 171 books, got {len(books_171)}"

    live_paper_by_book = defaultdict(list)  # list of (day, cap, trades)
    r002_history = []
    for pf in paper_files:
        day = pf.stem
        d = json.loads(pf.read_text(encoding="utf-8"))
        for bname, bobj in d.items():
            if not isinstance(bobj, dict):
                continue
            tr = bobj.get("trades", [])
            cap = fnum(bobj.get("capital"), 100000.0)
            if bname == "spot_dc12_t12_first_r002":
                r002_history.append((day, cap, tr))
            if day >= "2026-12-01":
                live_paper_by_book[bname].append((day, cap, tr))

    # Load Shadow 24 data
    print("Loading Shadow 24 28 Dec artifacts...")
    s24_comp = json.loads((S24DIR / "comparison.json").read_text(encoding="utf-8"))
    s24_books = sorted(s24_comp["books"].keys())
    assert len(s24_books) == 24, f"Expected 24 shadow books, got {len(s24_books)}"
    s24_decisions = defaultdict(list)
    with (S24DIR / "decisions.jsonl").open(encoding="utf-8") as fh:
        for ln in fh:
            if ln.strip():
                obj = json.loads(ln)
                s24_decisions[obj["book"]].append(obj)
    s24_trades = defaultdict(lambda: {"native": [], "variant": []})
    with (S24DIR / "trades.jsonl").open(encoding="utf-8") as fh:
        for ln in fh:
            if ln.strip():
                obj = json.loads(ln)
                s24_trades[obj["book"]][obj["side"]].append(obj)

    # Parse Doc 210 table rows (for historical context of each Shadow 24 book)
    doc210_rows = {}
    d210 = ROOT / "docs/210_ISOLATED_SHADOW_BOOK_CHANGES_28DEC.md"
    if d210.exists():
        for ln in d210.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^\|\s*`([^`]+)`\s*\|\s*([TRD])\s*\|(.*)\|$", ln.strip())
            if m:
                doc210_rows[m.group(1)] = ln.strip()

    # Precompute reference daily series for baseline comparison
    all_valid_days = sorted({r["day"] for r in native_daily_by_book["conductor"] if not fbool(r["defect"])})
    cond_series = {r["day"]: effective_daily_pnl(r)[0] for r in native_daily_by_book["conductor"] if not fbool(r["defect"])}
    fut_series = {r["day"]: effective_daily_pnl(r)[0] for r in native_daily_by_book["futures_only"] if not fbool(r["defect"])}
    rnd_series = {r["day"]: effective_daily_pnl(r)[0] for r in native_daily_by_book["random_entry"] if not fbool(r["defect"])}
    cond_avg = sum(cond_series.values()) / len(cond_series) if cond_series else 0.0
    fut_avg = sum(fut_series.values()) / len(fut_series) if fut_series else 0.0
    rnd_avg = sum(rnd_series.values()) / len(rnd_series) if rnd_series else 0.0

    # Precompute top Jaccard entry overlaps among 171 books
    print("Computing entry-set overlaps...")
    overlap_top = {}
    for b in books_171:
        sb = entry_sets[b]
        sims = []
        if sb:
            for o in books_171:
                if o == b:
                    continue
                so = entry_sets[o]
                if not so:
                    continue
                inter = len(sb & so)
                if inter == 0:
                    continue
                jacc = inter / len(sb | so)
                if jacc >= 0.25:
                    sims.append((jacc, inter, len(so), o))
            sims.sort(reverse=True)
        overlap_top[b] = sims[:6]

    manifest = []

    # --- AGENTS 001 to 171 ---
    print("Writing dossiers 001-171...")
    for idx, b in enumerate(books_171, start=1):
        slug = slugify(b)
        fname = f"{idx:03d}_{slug}.md"
        dpath = DOSSIERS / fname
        ch = choices.get(b, {})
        drows = sorted([r for r in native_daily_by_book[b] if fbool(r["valid"])], key=lambda r: r["day"])
        all45 = [r for r in drows if not fbool(r["defect"])]
        early22 = [r for r in all45 if r["day"] <= "2026-11-20"]
        later23 = [r for r in all45 if r["day"] >= "2026-11-23"]
        dec21_24 = [r for r in all45 if "2026-12-21" <= r["day"] <= "2026-12-24"]
        strict = [r for r in all45 if fbool(r["whole"])]
        def19 = [r for r in native_daily_by_book[b] if fbool(r["defect"])]

        s_all = summarize_daily_rows(all45)
        s_e = summarize_daily_rows(early22)
        s_l = summarize_daily_rows(later23)
        s_d = summarize_daily_rows(dec21_24)
        s_st = summarize_daily_rows(strict)

        # Correlation with controls
        my_map = {r["day"]: effective_daily_pnl(r)[0] for r in all45}
        shared_days = [d for d in all_valid_days if d in my_map]
        r_cond = pearson([my_map[d] for d in shared_days], [cond_series[d] for d in shared_days]) if shared_days else None
        r_fut = pearson([my_map[d] for d in shared_days], [fut_series[d] for d in shared_days]) if shared_days else None
        r_rnd = pearson([my_map[d] for d in shared_days], [rnd_series[d] for d in shared_days]) if shared_days else None

        # Trade-level forensics (non-defective valid fills)
        trows = [r for r in fills_by_book[b] if not fbool(r["defect"]) and fbool(r.get("valid", "True"))]
        def fill_pnl(r):
            if r.get("net") not in (None, ""):
                return fnum(r["net"]), fnum(r.get("fees")), "net"
            sg = fnum(r.get("sourceGross"))
            fee = fnum(r.get("feeOnlySameQty"))
            return fnum(r.get("feeOnlySameQtyPnl"), sg - fee), fee, "fee_only"
        by_reason = defaultdict(lambda: [0, 0, 0.0, 0.0])  # cnt, wins, net, fees
        by_side = defaultdict(lambda: [0, 0, 0.0])
        by_tod = defaultdict(lambda: [0, 0, 0.0])
        by_hold = defaultdict(lambda: [0, 0, 0.0])
        by_month = defaultdict(lambda: [0, 0, 0.0, 0.0])
        by_basis = defaultdict(int)
        source_gross_total = 0.0
        fill_net_total = 0.0
        fee_total = 0.0
        fill_mode_set = set()
        for r in trows:
            net, fees, fmode = fill_pnl(r)
            fill_mode_set.add(fmode)
            sg = fnum(r["sourceGross"]) if r.get("sourceGross") not in (None, "") else (net + fees)
            source_gross_total += sg
            fill_net_total += net
            fee_total += fees
            reas = r["reason"] or "(blank)"
            by_reason[reas][0] += 1
            if net > 0:
                by_reason[reas][1] += 1
            by_reason[reas][2] += net
            by_reason[reas][3] += fees
            side = "CE" if "|CE" in r["key"] else ("PE" if "|PE" in r["key"] else r["side"] or "?")
            by_side[side][0] += 1
            if net > 0:
                by_side[side][1] += 1
            by_side[side][2] += net
            tb = tod_bucket(r["start"])
            by_tod[tb][0] += 1
            if net > 0:
                by_tod[tb][1] += 1
            by_tod[tb][2] += net
            hb = hold_bucket(fnum(r["holdSec"]))
            by_hold[hb][0] += 1
            if net > 0:
                by_hold[hb][1] += 1
            by_hold[hb][2] += net
            mo = r["day"][:7]
            by_month[mo][0] += 1
            if net > 0:
                by_month[mo][1] += 1
            by_month[mo][2] += net
            by_month[mo][3] += fees
            by_basis[r["priceBasis"] or "unknown"] += 1

        top_wins = sorted(trows, key=lambda r: fill_pnl(r)[0], reverse=True)[:5]
        top_loss = sorted(trows, key=lambda r: fill_pnl(r)[0])[:5]

        # Dec live paper audit + peak-to-loss reversals
        dec_hist = live_paper_by_book.get(b, [])
        dec_trades_all = []
        peak_pos_loss = 0
        peak5_loss = 0
        peak10_loss = 0
        peak15_loss = 0
        closed_day_rev = 0
        dec_28_info = None
        dec_day_lines = []
        for day, cap, tr in dec_hist:
            day_pnl = cap - 100000.0
            has_net = any(t.get("net_rs") is not None for t in tr)
            pnl_label = "net_rs" if has_net else "pnl_rs(gross)"
            bal = 0.0
            day_pk = 0.0
            for t in tr:
                tp = fnum(t.get("net_rs") if t.get("net_rs") is not None else t.get("pnl_rs"))
                bal += tp
                if bal > day_pk:
                    day_pk = bal
                ent = fnum(t.get("fill_entry") if t.get("fill_entry") is not None else t.get("entry"))
                pk_pts = fnum(t.get("peak_pts"), None)
                pk_pct = (100.0 * pk_pts / ent) if (pk_pts is not None and ent > 0) else None
                if tp < 0 and pk_pts is not None and pk_pts > 0:
                    peak_pos_loss += 1
                    if pk_pct is not None:
                        if pk_pct >= 5:
                            peak5_loss += 1
                        if pk_pct >= 10:
                            peak10_loss += 1
                        if pk_pct >= 15:
                            peak15_loss += 1
                dec_trades_all.append((day, t, tp, pk_pts, pk_pct, pnl_label))
            if day_pk > 0 and day_pnl < 0:
                closed_day_rev += 1
            if day >= "2026-12-16":
                dec_day_lines.append(f"| {day} | {len(tr)} | {rs(day_pnl)} | {rs(day_pk)} | {pnl_label} |")
            if day == "2026-12-28":
                dec_28_info = (cap, day_pnl, day_pk, tr, pnl_label)

        lines = [
            f"# Agent {idx:03d} Evidence Dossier — `{b}`",
            "",
            f"- **Cluster**: `{cluster_for_book(b)}`",
            f"- **Family**: {ch.get('family', 'unknown')}",
            f"- **Code pointer**: `{ch.get('code', 'unknown')}`",
            f"- **Exact mechanic (Doc 209/choices)**: {ch.get('mechanic', 'not listed')}",
            f"- **Prior candidate hypothesis (treat as unverified)**: {ch.get('change', 'none')} | Risk: {ch.get('risk', 'none')} | Check: {ch.get('check', 'none')}",
            f"- **Doc 207/210 selected rule**: `{ch.get('selected') or 'NONE'}` — verdict: `{ch.get('verdict', 'n/a')}`",
        ]
        if b in doc192:
            d9 = doc192[b]
            lines.append(
                f"- **Doc 192 §9 factual baseline (30-sess sweep, 12 Nov–24 Dec)**: lost `{d9['lost']}`, losing days `{d9['losing_days']}`, avg `{d9['avg_trade_pct']}`, ex-best2 `{d9['ex_best2_pct']}`, cause: {d9['cause']}, prior label: `{d9['decision']}`"
            )
        lines.append("")

        # Section 2: 45-day summary
        basis_note = s_all["basis"] if s_all else "unknown"
        lines.append(f"## 1. Native 45-Day Replay Summary (excl. defective 19 Oct; ₹1,00,000 reset/day; basis=`{basis_note}`)")
        if basis_note == "source_fee_only":
            lines.append("> Note: `source_before_fees` books do not carry engine account fill sweeps in `results_native_daily.csv`. Net below = `feeOnlySameQtyPnl` (rule price minus fees, NO depth slippage). Use Section 4 `Base ₹` for depth-modeled baseline!")
        lines.append("")
        lines.append("| Window | Days | Net/FeeOnly ₹ | Gross ₹ | Fees ₹ | Avg/day ₹ | Med/day ₹ | G/R/Idle | Ex-best-2 ₹ | Max DD ₹ | Closes (W/L/F, Loss%) | ≥20% | Sweep/Touch | Best / Worst |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|---|")
        for label, s in [("All 45d", s_all), ("Early 22d (≤20 Nov)", s_e), ("Later 23d (≥23 Nov)", s_l), ("21–24 Dec", s_d), ("Strict whole", s_st)]:
            if s:
                lines.append(
                    f"| {label} | {s['days']} | {rs(s['net'])} | {rs(s['gross'])} | {rs(s['fees'])} | {rs(s['avg_day'])} | {rs(s['med_day'])} | {s['green']}/{s['red']}/{s['idle']} | {rs(s['ex_best2'])} | {rs(s['dd'])} | {s['closes']} ({s['wins']}/{s['losses']}/{s['flats']}, {s['loss_pct']:.1f}%) | {s['runners20']} | {s['sweeps']}/{s['touches']} | {s['best_day']} / {s['worst_day']} |"
                )
        if def19:
            dp = effective_daily_pnl(def19[0])[0]
            lines.append(f"- Defective 19 Oct (excluded above): `{rs(dp)}`, closes `{def19[0]['closes']}`")
        if s_all:
            lines.append(f"- Stale exits: `{s_all['stales']}`, gap trades: `{s_all['gaps']}`; fill-basis counts: `{dict(by_basis)}` (pnl mode: `{sorted(fill_mode_set)}`)")
            lines.append(f"- Gross vs after-fee total (all valid non-defect fills): gross `{rs(source_gross_total)}` → after-fee `{rs(fill_net_total)}` (fees `{rs(fee_total)}`)")
        lines.append("")

        # Benchmark & Clone Overlap
        lines.append("## 2. Control Benchmarks, Correlation & Clone Overlap (Objective Metadata)")
        lines.append(f"- Reference 45d avg/day: `conductor` `{rs(cond_avg)}` (account after fees), `futures_only` `{rs(fut_avg)}` (rule after fees), `random_entry` `{rs(rnd_avg)}` (rule after fees)")
        if s_all:
            lines.append(f"- This book avg/day `{rs(s_all['avg_day'])}` vs `conductor` `{rs(s_all['avg_day'] - cond_avg)}`, vs `futures_only` `{rs(s_all['avg_day'] - fut_avg)}`, vs `random_entry` `{rs(s_all['avg_day'] - rnd_avg)}`")
        lines.append(f"- Daily Pearson corr: vs `conductor` `{'%.3f' % r_cond if r_cond is not None else 'n/a'}`, vs `futures_only` `{'%.3f' % r_fut if r_fut is not None else 'n/a'}`, vs `random_entry` `{'%.3f' % r_rnd if r_rnd is not None else 'n/a'}`")
        ov = overlap_top[b]
        if ov:
            lines.append("- Highest exact-entry `(day, int_sec, key)` Jaccard overlaps (≥25%): " + ", ".join(f"`{o}` ({j*100:.1f}%, {inter}/{len(entry_sets[b])} vs {no})" for j, inter, no, o in ov))
        else:
            lines.append("- Highest exact-entry Jaccard overlaps (≥25%): **none** (distinct entry set among the 171 books)")
        lines.append("")

        # Full-engine account check if applicable
        if b in eng_daily:
            er = [r for r in eng_daily[b] if not fbool(r["knownDefect"])]
            eg = [r for r in eng_gl[b] if fnum(r["surrenderedFromPositivePeak"]) > 0]
            lines.append(f"## 2b. Full-Engine Account Table (Doc 205/208, {len(er)} non-defect days)")
            enet = sum(fnum(r["profit"]) for r in er)
            etr = sum(inum(r["trades"]) for r in er)
            ew = sum(inum(r["wins"]) for r in er)
            el = sum(inum(r["losses"]) for r in er)
            esurr = sum(fnum(r["surrenderedFromPositivePeak"]) for r in eng_gl[b])
            lines.append(f"- Net: `{rs(enet)}`, Trades: `{etr}` (`{ew}W/{el}L`), Fees: `{rs(sum(fnum(r['fees']) for r in er))}`, ≥20%: `{sum(inum(r['runners20']) for r in er)}`")
            lines.append(f"- Total `surrenderedFromPositivePeak` across all days: `{rs(esurr)}` ({len(eg)} days gave back from positive booked peak)")
            lines.append("")

        # Section 3: Trade-level breakdowns
        lines.append("## 3. Trade-Level Forensics (45d non-defect valid fills)")
        lines.append("### Exit Reasons")
        lines.append("| Reason | N | Win% | Net ₹ | Avg/trade ₹ | Fees ₹ |")
        lines.append("|---|---:|---:|---:|---:|---:|")
        for reas, (cnt, w, net, fee) in sorted(by_reason.items(), key=lambda kv: -kv[1][0])[:12]:
            lines.append(f"| `{reas}` | {cnt} | {100*w/cnt:.1f}% | {rs(net)} | {rs(net/cnt)} | {rs(fee)} |")
        lines.append("")

        lines.append("### Regimes (from `results_shadow_regimes.csv`)")
        rrows = sorted(regimes_by_book.get(b, []), key=lambda r: -inum(r["trades"]))
        if rrows:
            lines.append("| Regime | Dates | Trades | W/L | Net ₹ | Ex-best ₹ | ≥20% | Strict Net ₹ |")
            lines.append("|---|---:|---:|---|---:|---:|---:|---:|")
            for rr in rrows:
                lines.append(f"| `{rr['regime']}` | {rr['dates']} | {rr['trades']} | {rr['wins']}/{rr['losses']} | {rs(fnum(rr['net']))} | {rs(fnum(rr['excludingBest']))} | {rr['runners']} | {rs(fnum(rr['strictNet']))} |")
        else:
            lines.append("- No regime table rows.")
        lines.append("")

        lines.append("### CE vs PE · Monthly · Entry Time-of-Day · Hold Duration")
        lines.append("- **Side**: " + (", ".join(f"`{k}`: {c}t, {100*w/c:.0f}%W, {rs(n)}" for k, (c, w, n) in sorted(by_side.items())) or "none"))
        lines.append("- **Month**: " + (", ".join(f"`{k}`: {c}t, {100*w/c:.0f}%W, {rs(n)} (fees {rs(f)})" for k, (c, w, n, f) in sorted(by_month.items())) or "none"))
        lines.append("- **Entry IST**: " + (", ".join(f"`{k}`: {c}t, {100*w/c:.0f}%W, {rs(n)}" for k, (c, w, n) in sorted(by_tod.items())) or "none"))
        lines.append("- **Hold sec**: " + (", ".join(f"`{k}`: {c}t, {100*w/c:.0f}%W, {rs(n)}" for k, (c, w, n) in sorted(by_hold.items(), key=lambda kv: ["<30s","30-119s","120-599s","600-1799s",">=1800s","unknown"].index(kv[0]) if kv[0] in ["<30s","30-119s","120-599s","600-1799s",">=1800s"] else 9)) or "none"))
        lines.append("")

        lines.append("### Top 5 Winners / Top 5 Losers (45d)")
        for lbl, grp in [("Winners", top_wins), ("Losers", top_loss)]:
            lines.append(f"**{lbl}**: " + ("; ".join(f"{r['day']} `{r['key'].split('|')[3]}{r['key'].split('|')[4]}` {r['holdSec']}s `{r['reason']}` `{rs(fill_pnl(r)[0])}`" for r in grp if "|" in r["key"]) or "none"))
        lines.append("")

        # Section 4: Isolated 6-rule test comparison
        lines.append("## 4. Doc 207/209 Isolated Entry-Rule Tests (`results_shadow_comparison.csv`)")
        crows = comp_by_book.get(b, [])
        if crows:
            lines.append("| Rule | Sample | Days | Base ₹ | New ₹ | Δ ₹ | Loss Δ | Red Δ | Lost/Add ≥20% | Stress Δ | Direct ₹ | CashPath ₹ | AvoidedL/RefusedW | ExBest ₹ |")
            lines.append("|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|")
            for cr in sorted(crows, key=lambda r: (r["rule"], r["sample"])):
                if cr["sample"] in ("all", "early", "later", "strict"):
                    lines.append(
                        f"| `{cr['rule']}` | {cr['sample']} | {cr['days']} | {rs(fnum(cr['base']))} | {rs(fnum(cr['net']))} | {rs(fnum(cr['delta']))} | {cr['lossChange']} | {cr['redChange']} | {cr['lost20']}/{cr['added20']} | {rs(fnum(cr['stressDelta']))} | {rs(fnum(cr['direct']))} | {rs(fnum(cr['cashPath']))} | {cr['avoidedLoss']}/{cr['refusedWin']} | {rs(fnum(cr['exBest']))} |"
                    )
        else:
            lines.append("- No isolated rule rows.")
        lines.append("")

        # Section 5: Dec live paper + Peak-to-loss
        lines.append("## 5. December Live Paper Record & Peak-to-Loss Reversals (`data/paper/2026-12-*.json`)")
        lines.append(f"- Dec trades recorded: `{len(dec_trades_all)}` across `{sum(1 for d,c,t in dec_hist if t)}` active days")
        lines.append(f"- Trades with positive `peak_pts > 0` that ended negative: **`{peak_pos_loss}`** (of which `≥+5%`: **`{peak5_loss}`**, `≥+10%`: **`{peak10_loss}`**, `≥+15%`: **`{peak15_loss}`**)")
        lines.append(f"- Closed daily balance went `>0` then ended `<0`: **`{closed_day_rev}`** Dec days")
        if dec_day_lines:
            lines.append("")
            lines.append("| Date | Trades | Close P&L ₹ | Closed Day Peak ₹ | Metric |")
            lines.append("|---|---:|---:|---:|---|")
            lines.extend(dec_day_lines)
        if dec_28_info:
            cap, dpnl, dpk, tr28, plbl = dec_28_info
            lines.append("")
            lines.append(f"### 2026-12-28 Trades ({len(tr28)} closes, day close `{rs(dpnl)}`, closed peak `{rs(dpk)}`, metric `{plbl}`)")
            for t in tr28[:15]:
                tp = fnum(t.get("net_rs") if t.get("net_rs") is not None else t.get("pnl_rs"))
                ent = fnum(t.get("fill_entry") if t.get("fill_entry") is not None else t.get("entry"))
                ex = fnum(t.get("fill_exit") if t.get("fill_exit") is not None else t.get("exit"))
                pk = t.get("peak_pts")
                wp = t.get("worst_pts")
                pk_s = f"{fnum(pk):+.2f} pts ({100*fnum(pk)/ent:+.1f}%)" if pk is not None and ent > 0 else str(pk)
                lines.append(f"- {t.get('time_in','?')}→{t.get('time_out','?')} `{t.get('key','?')}` {ent:.2f}→{ex:.2f} | peak `{pk_s}` worst `{wp}` | `{t.get('reason','?')}` | **{rs(tp)}**")
            if len(tr28) > 15:
                lines.append(f"- ... ({len(tr28)-15} more trades on 28 Dec omitted for dossier brevity)")
        lines.append("")

        dpath.write_text("\n".join(lines), encoding="utf-8")
        manifest.append({
            "agent_id": idx,
            "slug": slug,
            "target": b,
            "kind": "original_book",
            "cluster": cluster_for_book(b),
            "dossier": str(dpath.relative_to(ROOT)).replace("\\", "/"),
            "report": f"research/agents200/reports/{idx:03d}_{slug}.md",
            "code_hint": ch.get("code", ""),
        })

    # --- AGENTS 172 to 195: Shadow 24 isolated variants ---
    print("Writing dossiers 172-195 (Shadow 24 variants)...")
    for off, b in enumerate(s24_books):
        idx = 172 + off
        slug = f"s24_{slugify(b)}"
        fname = f"{idx:03d}_{slug}.md"
        dpath = DOSSIERS / fname
        info = s24_comp["books"][b]
        nat = info["native"]
        var = info["variant"]
        diff = var["net"] - nat["net"]
        decs = s24_decisions.get(b, [])
        dec_counts = defaultdict(int)
        for dec in decs:
            dec_counts[dec["decision"]] += 1
        nt = s24_trades[b]["native"]
        vt = s24_trades[b]["variant"]

        # Exact match key (key, round(t_in, 2), round(t_out, 2))
        def tsig(t):
            return (t["key"], round(fnum(t["t_in"]), 2), round(fnum(t["t_out"]), 2), round(fnum(t["entry"]), 2))
        nset = {tsig(t): t for t in nt}
        vset = {tsig(t): t for t in vt}
        orig_only = [nset[k] for k in nset if k not in vset]
        var_only = [vset[k] for k in vset if k not in nset]
        common = [(nset[k], vset[k]) for k in nset if k in vset]

        lines = [
            f"# Agent {idx:03d} Evidence Dossier — Shadow-24 Variant `{b}`",
            "",
            "- **Cluster**: `09_shadow24_variants`",
            f"- **Isolated rule**: `{info['rule']}` (see `research/audits/doc210/rules.py` and `research/audits/doc210/isolated.py`)",
            f"- **Doc 210 historical line (45d fixed-order, NOT live)**: `{doc210_rows.get(b, 'not found')}`",
            "",
            "## 1. Live 2026-12-28 Paired Comparison (`comparison.json`, after modeled fees)",
            f"- Native: net `{rs(nat['net'])}`, fees `{rs(nat['fees'])}`, trades `{nat['trades']}` (`{nat['wins']}W/{nat['losses']}L`), touch `{nat['touch']}`, unaffordable `{nat['unaffordable']}`, issue `{nat['issue'] or 'none'}`",
            f"- Variant: net `{rs(var['net'])}`, fees `{rs(var['fees'])}`, trades `{var['trades']}` (`{var['wins']}W/{var['losses']}L`), touch `{var['touch']}`, unaffordable `{var['unaffordable']}`, issue `{var['issue'] or 'none'}`",
            f"- **Δ (variant − native)**: **`{rs(diff)}`** | Forecast exit gaps: `{info.get('forecast_exit_gaps', 0)}` | Veto count: `{info.get('veto', 0)}` | Unknown count: `{info.get('unknown', 0)}`",
            f"- Caveat: `forecast_exit_gaps > 0` invalidates Δ comparison (as on `p05_adaptive`).",
            "",
            "## 2. Exact Window Attribution (28 Dec `trades.jsonl`)",
            f"- Matched common windows: `{len(common)}`, net Δ on common: `{rs(sum(fnum(v['net_rs']) - fnum(n['net_rs']) for n, v in common))}`",
            f"- Original-only windows (absent in variant): `{len(orig_only)}`, total net `{rs(sum(fnum(t['net_rs']) for t in orig_only))}`",
            f"- Variant-only replacement windows: `{len(var_only)}`, total net `{rs(sum(fnum(t['net_rs']) for t in var_only))}`",
            "",
            "### Original-Only Trades (skipped/replaced)",
        ]
        for t in orig_only[:12]:
            lines.append(f"- {ist_hms(t['t_in'])}→{ist_hms(t['t_out'])} `{t['key']}` {fnum(t['fill_entry']):.2f}→{fnum(t['fill_exit']):.2f} qty `{t['qty']}` `{t['reason']}` net `{rs(fnum(t['net_rs']))}`")
        if not orig_only:
            lines.append("- None")
        lines.append("### Variant-Only Trades (replacements)")
        for t in var_only[:12]:
            lines.append(f"- {ist_hms(t['t_in'])}→{ist_hms(t['t_out'])} `{t['key']}` {fnum(t['fill_entry']):.2f}→{fnum(t['fill_exit']):.2f} qty `{t['qty']}` `{t['reason']}` net `{rs(fnum(t['net_rs']))}`")
        if not var_only:
            lines.append("- None")
        lines.append("")
        lines.append(f"## 3. Proposal Decisions on 28 Dec (`decisions.jsonl`, total `{len(decs)}`)")
        lines.append(f"- Decision counts: `{dict(dec_counts)}`")
        for dec in [x for x in decs if x["decision"] != "allow"][:20]:
            lines.append(f"- `{dec['decision']}` @ {ist_hms(dec['trigger'])} `{dec['key']}` src=`{dec.get('source')}` regime=`{dec.get('regime')}` dir=`{dec.get('regime_dir')}` fut=`{dec.get('futures')}` quotes=`{str(dec.get('quotes'))[:120]}`")
        lines.append("")
        # Also pull the original book's 45d summary as factual context
        s_orig = summarize_daily_rows([r for r in native_daily_by_book[b] if fbool(r["valid"]) and not fbool(r["defect"])])
        if s_orig:
            lines.append(f"## 4. Original `{b}` 45d Baseline (context only)")
            lines.append(f"- All 45d net `{rs(s_orig['net'])}`, closes `{s_orig['closes']}` (`{s_orig['loss_pct']:.1f}%` loss), G/R/Idle `{s_orig['green']}/{s_orig['red']}/{s_orig['idle']}`, ex-best-2 `{rs(s_orig['ex_best2'])}`")
        lines.append("")
        dpath.write_text("\n".join(lines), encoding="utf-8")
        manifest.append({
            "agent_id": idx,
            "slug": slug,
            "target": f"shadow24:{b}",
            "kind": "shadow24_variant",
            "cluster": "09_shadow24_variants",
            "dossier": str(dpath.relative_to(ROOT)).replace("\\", "/"),
            "report": f"research/agents200/reports/{idx:03d}_{slug}.md",
            "code_hint": "research/audits/doc210/rules.py, research/audits/doc210/isolated.py",
        })

    # --- AGENT 196: S/R Extremes standalone paper book ---
    print("Writing dossiers 196-200...")
    d196 = DOSSIERS / "196_sr_extremes_paper_book.md"
    d196.write_text("\n".join([
        "# Agent 196 Evidence Dossier — Standalone `S/R extremes` Paper Book",
        "",
        "- **Cluster**: `10_standalone_retired_and_crosscut`",
        "- **Code paths**: `apex/static/sr-paper.js`, `apex/static/sr-history.js`, `apex/static/sr-paper-view.js`, `apex/session_evidence.cjs`, `apex/evidence_recorder.py`",
        "- **Key docs to inspect**: `docs/220_LIVE_WATCH_AND_SR_28DEC.md` §2–§3, `docs/221_AUDIT_OF_DOCS_215_TO_220_AND_MENDS_28DEC.md` §1, §3 (#12–#20), §4 (#1–#4)",
        "- **Live status**: ZERO live trading days completed yet (29 Dec is its first real session). Completely isolated inside observer; no live order route.",
        "- **Known facts from Docs 220 & 221**:",
        "  - Normalized S/R score can reach +68 / −62 on <2% coverage (+0.190 / −0.116 of 15 pts).",
        "  - Doc 220's 10 ranks were ALL start-up readings (within 80s of observer start, 1–19% coverage). Doc 221 mended: <20% coverage is no longer ranked; nothing arms until 5 scores stand on a side.",
        "  - Open owner decisions (Doc 221 §4): one burst can fill multiple rank slots (needs spacing rule, e.g. 1 slot/min); unclosed position excluded from day balance; one corrupted journal line disables the book for the day; currently borrows Pullback's stop/target/holding time (-10% stop, +20% target, half-giveback after +10%, 1,800s hold).",
        "  - Uses 15s confirmation (distinct futures print + bid clearing initial ask), 5s pending deadline, whole-lot all-in ₹1,00,000, 5 ask levels, 09:25 start, 14:45 expiry entry end, 15:00 rank freeze.",
        "- **Task**: Audit the full `sr-paper.js` + `sr-history.js` mechanics for structural bugs, adverse selection, thin-coverage distortions, burst capture, exit-rule mismatch, and design an ironclad prospective evaluation rubric before any money or champion weight is ever considered.",
        "",
    ]), encoding="utf-8")
    manifest.append({
        "agent_id": 196, "slug": "sr_extremes_paper_book", "target": "sr_extremes_paper_book",
        "kind": "standalone_paper_book", "cluster": "10_standalone_retired_and_crosscut",
        "dossier": str(d196.relative_to(ROOT)).replace("\\", "/"),
        "report": "research/agents200/reports/196_sr_extremes_paper_book.md",
        "code_hint": "apex/static/sr-paper.js, apex/static/sr-history.js",
    })

    # --- AGENT 197: Retired historical book spot_dc12_t12_first_r002 ---
    d197_lines = [
        "# Agent 197 Evidence Dossier — Historical Retired Book `spot_dc12_t12_first_r002`",
        "",
        "- **Cluster**: `10_standalone_retired_and_crosscut`",
        "- **Status**: Present in earlier `data/paper/2026-*.json` files, ABSENT from `data/paper/2026-12-28.json`.",
        f"- **Sessions found in `data/paper/`**: `{len(r002_history)}`",
        "",
        "| Date | Capital ₹ | P&L (cap-100k) ₹ | Trades |",
        "|---|---:|---:|---:|",
    ]
    for day, cap, tr in r002_history:
        d197_lines.append(f"| {day} | {cap:,.2f} | {rs(cap-100000.0)} | {len(tr)} |")
    d197_lines.extend([
        "",
        "- **Task**: Autopsy why this book existed, how it performed vs `spot_dc12_t12_first` and `spot_dc12_t12_r002`, what drove its retirement/removal, and derive exact retirement & lineage-tracking rules so retiring ~32–97 dead books in future doesn't lose research history or break startup dependencies.",
    ])
    d197 = DOSSIERS / "197_retired_spot_dc12_t12_first_r002.md"
    d197.write_text("\n".join(d197_lines), encoding="utf-8")
    manifest.append({
        "agent_id": 197, "slug": "retired_spot_dc12_t12_first_r002", "target": "spot_dc12_t12_first_r002",
        "kind": "retired_book", "cluster": "10_standalone_retired_and_crosscut",
        "dossier": str(d197.relative_to(ROOT)).replace("\\", "/"),
        "report": "research/agents200/reports/197_retired_spot_dc12_t12_first_r002.md",
        "code_hint": "apex/engine/paper.py",
    })

    # --- AGENT 198: Execution, Depth, Fees & Peak-to-Loss Reversal Specialist ---
    valid_nat_rows = [r for r in sum(native_daily_by_book.values(), []) if not fbool(r["defect"]) and fbool(r["valid"])]
    tot_closes = sum(inum(r["closes"]) for r in valid_nat_rows)
    tot_losses = sum(inum(r["losses"]) for r in valid_nat_rows)
    tot_eff = [effective_daily_pnl(r) for r in valid_nat_rows]
    tot_net = sum(e[0] for e in tot_eff)
    tot_gross = sum(e[1] for e in tot_eff)
    tot_fees = sum(e[2] for e in tot_eff)
    tot_touch = sum(inum(r["touchLegs"]) for r in valid_nat_rows)
    tot_sweep = sum(inum(r["fullSweep"]) for r in valid_nat_rows)
    d198 = DOSSIERS / "198_execution_fees_and_peak_to_loss.md"
    d198.write_text("\n".join([
        "# Agent 198 Evidence Dossier — Execution, Depth, Fees & Peak-to-Loss Reversals",
        "",
        "- **Cluster**: `10_standalone_retired_and_crosscut`",
        f"- **45-day aggregate across all 171 books (overlapping — NOT a portfolio!)**: Closes `{tot_closes:,}`, Losses `{tot_losses:,}` (`{100*tot_losses/max(tot_closes,1):.1f}%`), Rule Gross `{rs(tot_gross)}`, Modeled Fees `{rs(tot_fees)}`, Modeled Net `{rs(tot_net)}`, Sweep-legs `{tot_sweep:,}` vs Touch-legs `{tot_touch:,}`.",
        "- **28 Dec peak-to-loss census (`docs/220 §6`)**:",
        "  - 171 originals (`1,294` closes, `662` losses): `541` positive modeled mark → loss; **`106` ≥+5%**, **`5` ≥+10%**, **`3` ≥+15%** (64 books / 57 distinct windows).",
        "  - 24 Shadow-24 variants (`316` closes, `161` losses): `116` positive mark → loss; **`30` ≥+5%**, `0` ≥+10%, `0` ≥+15% (26 changed windows missing peaks!).",
        "  - Key examples: `conductor_pf` paid ₹124.45 vs rule ₹120.85, peaked ₹143.90 (+15.63%), 3% rule floor ₹124.4755, sold ~₹124.4292 + ₹277.31 fees → −₹293.56. `conductor_d1` +15.01% → −₹2,153.52 under break-even label. `premium_momentum` ₹87.45 → ₹97.35 → ₹86.35 (−₹556.24). Lead `conductor` 10:14 PE paid ₹2.80 over rule ₹110.80 high; 10:19 CE peaked +40.01% and surrendered ₹12,391.16 before exiting ₹173.20.",
        "- **Historical early-exit damage (`docs/208`)**: `E · Trade state` cost `−₹184,589.60` vs pair and added 32 losses (85→117). Doc 209: early sale cost Summit `−₹173,412.16`.",
        "- **New prospective instrumentation**: `research/audits/doc210/net.py` `NetLedger` now records `observed_peaks` (print & full-size bid peaks separately with timestamps & indicative net).",
        "- **Task**: Design an exact funded break-even + giveback-hazard measurement & exit framework (without naïve early-exit runner destruction), accounting for ask slippage, 5-level depth, round-trip NSE fees (`0.03563%` + `0.15%` STT + stamp + GST), and `observed_peaks` validation protocol.",
        "",
    ]), encoding="utf-8")
    manifest.append({
        "agent_id": 198, "slug": "execution_fees_and_peak_to_loss", "target": "execution_and_peak_to_loss",
        "kind": "crosscut_specialist", "cluster": "10_standalone_retired_and_crosscut",
        "dossier": str(d198.relative_to(ROOT)).replace("\\", "/"),
        "report": "research/agents200/reports/198_execution_fees_and_peak_to_loss.md",
        "code_hint": "research/audits/doc210/net.py, apex/engine/paper.py",
    })

    # --- AGENT 199: Statistical Governance, Anti-Overfitting & Controls ---
    rep_lines = (ROOT / "data/learning/report.md").read_text(encoding="utf-8", errors="replace").splitlines()
    head_excerpt = "\n".join(rep_lines[:26])
    ctl_idx = next((i for i, l in enumerate(rep_lines) if l.startswith("## Controls")), None)
    ctl_excerpt = "\n".join(rep_lines[ctl_idx:ctl_idx+10]) if ctl_idx is not None else ""
    d199 = DOSSIERS / "199_statistical_governance_and_controls.md"
    d199.write_text("\n".join([
        "# Agent 199 Evidence Dossier — Statistical Governance, Overfitting & Controls",
        "",
        "- **Cluster**: `10_standalone_retired_and_crosscut`",
        "- **Key facts from `data/learning/report.md` (2026-12-28)**:",
        "```",
        head_excerpt,
        "",
        ctl_excerpt,
        "```",
        "- **Multiple-testing history**:",
        "  - Doc 192: ~1,300 settings tested across 171 books; best indistinguishable from luck (39–53%). 171 books = ~51 entry sets = **~6 independent behaviors**.",
        "  - Doc 209/210: 171×6 = 1,026 book×rule combos scanned on first 22d; 24 survivors had **0/24** positive in both halves, **22/24** losing later 23d, 18 distinct sequences.",
        "  - `research/shadow30/track.py` pre-registered 2 leads: next 150 futures-push trades (30m trend) & next 100 channel-break trades (gamma rent ≥1.5).",
        "  - Champion #6 since 2026-10-17; 47 evening looks since registration (33 on current champion).",
        "  - Doc 192 §6: `random_entry` holds 4 min vs Pullback 13 min (unfair yardstick!). Recommended: 20 matched random purchases same day, side, and exits.",
        "- **Task**: Audit the promotion/demotion/GO/KILL pipeline, SPRT vs betting e-value vs LODO, multiple-testing budgets, clone deduplication, fair matched controls, and design a leak-free sequential testing framework that actually helps the system improve day by day WITHOUT fitting noise.",
        "",
    ]), encoding="utf-8")
    manifest.append({
        "agent_id": 199, "slug": "statistical_governance_and_controls", "target": "statistical_governance",
        "kind": "crosscut_specialist", "cluster": "10_standalone_retired_and_crosscut",
        "dossier": str(d199.relative_to(ROOT)).replace("\\", "/"),
        "report": "research/agents200/reports/199_statistical_governance_and_controls.md",
        "code_hint": "data/learning/report.md, research/shadow30/track.py",
    })

    # --- AGENT 200: System Architecture, Latency & Daily Evolution ---
    d200 = DOSSIERS / "200_architecture_latency_and_evolution.md"
    d200.write_text("\n".join([
        "# Agent 200 Evidence Dossier — System Architecture, Latency & Daily Evolution",
        "",
        "- **Cluster**: `10_standalone_retired_and_crosscut`",
        "- **28 Dec operational facts (`docs/220 §6`, `docs/221 §1, §3, §4`)**:",
        "  - Slowest engine session of last 9 days: median pass **`66 ms`** (vs `34 ms` on 23–24 Dec); `3,368–3,399` passes >300 ms; worst `1,068.26 ms` (thread CPU 781 ms, books 345 ms, pre-books 164 ms, 1s work 161 ms, market 109 ms) at ~355 MHz CPU, 91–93% busy, queue 25–44.",
        "  - Observer restarted ~11× after blocked pipe writes (`4,387` skipped pubs: 4,250 seq gaps + 137 rejected ages).",
        "  - `APEX_SHADOW24=1` and `APEX_THREAD_BOOST=1` set default ON in `run_apex.py:100-101`.",
        "  - Three untested-live components on 29 Dec: rewritten Shadow 24 sender/worker, S/R extremes paper book, observer S/R rank tables.",
        "  - `tests/live_ui219.cjs` cannot run (Playwright missing); 265/266 Python & 73/74 JS pass after Doc 221 mends (vs 6 Python & 5 JS failing prior).",
        "  - Shadow 24 engine restart limit after ~412 closed shadow trades (hand-off slot size).",
        "- **Verified still-open Doc 180 Phase-0 code bugs (checked 28 Dec)**:",
        "  1. `apex/static/insight-model.js:160` — strict `robust = min(p,n)+missing < max(p,n)/3` blocks unanimous 75/0/25.",
        "  2. `apex/static/insight-model.js:95-140` — unapproved grade v2 active (blinks 127× on 23 Dec, <3s each); 3 switches still awaiting owner (`SOLD_BOOKS_COUNT`, `CANCELLED_QUEUE_RULE`, `REPEATED_OI_POLL_REPAIR`).",
        "  3. `apex/greeks.py:174` (`theta_year/365/375`) vs `apex/engine/quantview.py:196` (`theta/YEAR_S*60`) — 3.84× `theta_min` mismatch; `375/1440` hardcoded in `summit_entry.py:324` & `insight-research.js:145`.",
        "  4. `apex/engine/paper.py:2558` — `_BOOK_HEAD_CACHE` keys on `(id(b.p), len(b.p))`.",
        "  5. `apex/option_swings.py:626` — `slot > self.last + 1` resets continuity on 1 skipped second.",
        "  6. `apex/engine/council/summit_turn.py:36,39` stops at `15:20`; `apex/engine/sidewatch_samples.py:99` caps at `22500` (15:30).",
        "  7. `apex/engine/reach.py:244` (`p20 >= 28.0` → `'HIGHER ODDS'`); `apex/engine/trade_conviction.py:426` reads `gain_peak_pct`/`peak_pct`; `apex/static/dashboard-health.js:5` frozen at `build='171.1'`.",
        "  8. Operational note: `secrets/` default profile tracked in private `ApexOptionsLatest` per owner 28 Dec 07:50 instruction (Doc 214).",
        "- **Task**: Design the streamlined architecture, Phase-0 bug closure plan, retirement of redundant books (32 safe now + 65 coupled), latency/thermal hardening, and the exact nightly automated self-improvement pipeline so the system evolves measurably day by day without breaking live trading or overfitting.",
        "",
    ]), encoding="utf-8")
    manifest.append({
        "agent_id": 200, "slug": "architecture_latency_and_evolution", "target": "system_architecture_evolution",
        "kind": "crosscut_specialist", "cluster": "10_standalone_retired_and_crosscut",
        "dossier": str(d200.relative_to(ROOT)).replace("\\", "/"),
        "report": "research/agents200/reports/200_architecture_latency_and_evolution.md",
        "code_hint": "run_apex.py, apex/engine_main.py, apex/engine/paper.py, apex/static/insight-model.js",
    })

    assert len(manifest) == 200, f"Expected 200 agents, got {len(manifest)}"
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    sizes = [pathlib.Path(ROOT / m["dossier"]).stat().st_size for m in manifest]
    print(f"DONE! Created 200 dossiers. Total size: {sum(sizes)/1024:.1f} KB (min {min(sizes)} B, avg {sum(sizes)//200} B, max {max(sizes)} B)")


if __name__ == "__main__":
    main()
