"""Reproduce the independent profitability audit from local saved data.

Reads existing trade and quote files. Writes only the audit output directory.
Checkpoint overlays retain recorded entries and quantify direct exit effects only.
They are exploratory, and are not account replays or forward tests.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/research/codex_profitability_review"
SOURCES = {}
QUOTE_MANIFEST = []


def source(relative):
    path = ROOT / relative
    SOURCES[str(relative)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return path


def select_account(frame, cooldown=0, priority=None):
    frame = frame.copy()
    priority = priority or {"c20_9x": 0, "fade20": 1, "fade60": 2, "orbfade": 3}
    frame["priority"] = frame.book.map(priority).fillna(99)
    selected = []
    for _, day in frame.sort_values(["day", "i_in", "priority"], kind="stable").groupby("day"):
        free = -1
        for index, row in day.iterrows():
            if row.i_in > free:
                selected.append(index)
                free = row.i_out + cooldown
    return frame.loc[selected].copy()


def metrics(frame, days):
    returns = frame.ret.to_numpy() / 100
    daily = frame.groupby("day").ret.apply(lambda x: 100 * (np.prod(1 + x / 100) - 1))
    daily = daily.reindex(days, fill_value=0)
    integer_daily = {}
    skipped = 0
    for day, group in frame.sort_values(["day", "i_in"]).groupby("day"):
        capital = 100000.0
        for trade in group.itertuples():
            lots = int(capital // (trade.e * 65))
            skipped += int(lots == 0)
            capital += lots * 65 * trade.e * trade.ret / 100
        integer_daily[str(day)] = capital - 100000
    return dict(trades=len(frame), sessions=len(days), active_days=frame.day.nunique(),
                integer65_reset_pnl=sum(integer_daily.values()), integer65_skipped=skipped,
                integer65_worst_day=min(integer_daily.values()),
                win_pct=float(100 * (returns > 0).mean()), mean_trade_pct=float(100 * returns.mean()),
                sum_daily_pct=float(daily.sum()), mean_daily_pct=float(daily.mean()),
                median_daily_pct=float(daily.median()), worst_daily_pct=float(daily.min()),
                positive_days=int((daily > 0).sum()),
                mean_trade_log_pct=float(100 * np.log1p(returns).mean()),
                continuous_100_end=float(100 * np.exp(np.log1p(returns).sum())),
                daily={str(k): float(v) for k, v in daily.items()})


def historical_accounts():
    frame = pd.read_parquet(source("data/research/hist1s/classes_run.parquet"))
    frame = frame[(frame.src == "model chain") & (frame.day < "2026-10-19")].copy()
    days = sorted(frame.day.unique())
    sets = {
        "champion": ["c20_9x"], "stall": ["c20_9y_st15"],
        "fade20": ["fade20"], "fade60": ["fade60"], "orbfade": ["orbfade"],
        "three_fades": ["fade20", "fade60", "orbfade"],
        "champion_plus_fades": ["c20_9x", "fade20", "fade60", "orbfade"],
        "champion_fade60_orb": ["c20_9x", "fade60", "orbfade"],
        "champion_fade60": ["c20_9x", "fade60"],
        "champion_orb": ["c20_9x", "orbfade"],
        "fade60_orb": ["fade60", "orbfade"],
    }
    result, accounts = {}, {}
    for name, books in sets.items():
        for cooldown in (0, 60):
            selected = select_account(frame[frame.book.isin(books)], cooldown)
            key = f"{name}_cooldown{cooldown}"
            accounts[key] = selected
            result[key] = metrics(selected, days)
            result[key]["monthly_trade_points"] = selected.groupby(selected.day.str[:7]).ret.sum().to_dict()
    baseline = accounts["champion_cooldown0"]
    combined = accounts["champion_plus_fades_cooldown0"]
    keys = lambda f: set(zip(f.day, f.i_in, f.side, f.K))
    kept = keys(combined[combined.book == "c20_9x"])
    displaced = baseline[[k not in kept for k in zip(baseline.day, baseline.i_in, baseline.side, baseline.K)]]
    extras = combined[combined.book != "c20_9x"]
    result["combined_attribution"] = dict(displaced_trades=len(displaced),
        displaced_sum_trade_pct=float(displaced.ret.sum()), added_trades=len(extras),
        added_sum_trade_pct=float(extras.ret.sum()), added_by_book=extras.groupby("book").ret.agg(["size", "mean", "sum"]).to_dict("index"))
    a = pd.Series(result["champion_cooldown0"]["daily"])
    b = pd.Series(result["champion_plus_fades_cooldown0"]["daily"])
    delta = (b - a).to_numpy()
    rng = np.random.default_rng(5701)
    boot = rng.choice(delta, (10000, len(delta)), replace=True).mean(axis=1)
    result["combined_paired_daily"] = dict(mean=float(delta.mean()),
        interval90=np.percentile(boot, [5, 95]).tolist(), better=int((delta > 1e-8).sum()), worse=int((delta < -1e-8).sum()),
        best_improvement_day=str((b-a).idxmax()), best_improvement=float((b-a).max()),
        mean_without_best=float(((b-a).sum()-(b-a).max())/(len(delta)-1)))
    result["cost_stress"] = {}
    for name in ("champion_cooldown0", "champion_plus_fades_cooldown0", "three_fades_cooldown0"):
        result["cost_stress"][name] = {}
        for cost in (0, .1, .25, .5):
            selected = accounts[name].copy()
            selected["ret"] -= cost
            result["cost_stress"][name][str(cost)] = metrics(selected, days)
    expiry = pd.read_parquet(source("data/research/hist1s/expiry_class.parquet"))
    expiry = expiry[expiry.day < "2026-10-19"]
    total = pd.concat([baseline, expiry], ignore_index=True)
    result["champion_with_expiry"] = metrics(total, sorted(set(days) | set(expiry.day)))
    return result


def trades():
    base = json.loads(source("data/replay/batch/p44_sim/conductor_sim.json").read_text())["days"]
    reruns = json.loads(source("data/replay/batch/p44_simr/conductor_sim.json").read_text())["days"]
    base.update(reruns)
    rows = []
    for day, record in base.items():
        for i, trade in enumerate(record.get("trades", [])):
            rows.append(dict(trade, day=day, population="replay", trade_id=f"replay/{day}/{i}"))
    for day in ("2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"):
        record = json.loads(source(f"data/paper/{day}.json").read_text())["conductor"]
        for i, trade in enumerate(record["trades"]):
            rows.append(dict(trade, day=day, population="live", trade_id=f"live/{day}/{i}"))
    return rows


def quote_paths(day, contracts):
    pieces = {contract: [] for contract in contracts}
    expiry = None
    for path in sorted((ROOT / "data/research/ds_v2").glob(day + "*.npz")):
        stat = path.stat()
        QUOTE_MANIFEST.append(dict(path=str(path.relative_to(ROOT)), size=stat.st_size, mtime_ns=stat.st_mtime_ns))
        with np.load(path, allow_pickle=False) as data:
            if data["t"].ndim != 1 or not len(data["t"]):
                continue
            if data["opt"].ndim != 4:
                continue
            expiry = str(data["expiry"])
            for strike, side in contracts:
                indices = np.flatnonzero(data["strikes"] == strike)
                if not len(indices):
                    continue
                j, right = int(indices[0]), 0 if side == "CE" else 1
                bid, ask = data["opt"][:, j, right, 0], data["opt"][:, j, right, 1]
                age = data["age"][:, j, right]
                good = (bid > 0) & (ask >= bid) & (age <= 3)
                pieces[strike, side].append(pd.DataFrame(dict(t=data["t"][good], bid=bid[good], age=age[good])))
    out = {}
    for contract, parts in pieces.items():
        if parts:
            out[contract] = pd.concat(parts).sort_values("t", kind="stable").drop_duplicates("t", keep="last")
    return out, expiry


def checkpoints():
    table = pd.DataFrame(trades())
    observations, overlays = [], []
    for day, day_trades in table.groupby("day"):
        paths, expiry = quote_paths(day, set(zip(day_trades.strike, day_trades.rr)))
        print("quotes", day, len(day_trades), flush=True)
        for row in day_trades.to_dict("records"):
            path = paths.get((row["strike"], row["rr"]))
            if path is None:
                continue
            tin, tout, entry = row["t_in"], row["t_out"], row["entry"]
            path = path[(path.t >= tin) & (path.t <= tout)].copy()
            if path.empty:
                continue
            t = path.t.to_numpy()
            bid = path.bid.to_numpy().astype(float)
            ret = 100 * (bid / entry - 1)
            peak = np.maximum.accumulate(ret)
            new_high = np.r_[True, np.diff(peak) > 0]
            last_peak_time = np.maximum.accumulate(np.where(new_high, t, tin))
            common = {k: row.get(k) for k in ("trade_id", "population", "day", "strike", "rr", "entry", "ret_pct", "time_in", "time_out")}
            common.update(expiry=expiry, hold_minutes=(tout-tin)/60,
                          quote_coverage=len(path)/max(tout-tin, 1),
                          max_quote_gap=float(np.diff(np.r_[tin,t,tout]).max()))
            for seconds in (300, 600, 900, 1200):
                target = tin + seconds
                if target >= tout:
                    continue
                before = np.searchsorted(t, target, side="right")-1
                after = np.searchsorted(t, target+1)
                if before < 0 or after >= len(t) or target-t[before] > 3 or t[after]-(target+1) > 5:
                    continue
                observations.append(dict(common, checkpoint_minutes=seconds/60, bid_return=ret[before],
                    peak_return=peak[before], peak_age_minutes=(target-last_peak_time[before])/60,
                    sell_return=ret[after], advantage_vs_original=ret[after]-row["ret_pct"]))
            if expiry == day:
                continue
            age = t-tin
            conditions = {
                "stall10": (age>=600)&(peak<8)&(np.abs(ret)<4),
                "stall15": (age>=900)&(peak<8)&(np.abs(ret)<4),
                "stall20": (age>=1200)&(peak<8)&(np.abs(ret)<4),
                "failure10": (age>=600)&(peak<3)&(ret<=-6),
                "stagnation15": (age>=900)&(t-last_peak_time>=600)&(ret<=0),
                # Exploratory response to the observed sub-15% profit giveback.
                # These thresholds were chosen after viewing the examples.
                "giveback8": (peak>=8)&(ret<=0.5*peak),
                "giveback8_after15": (age>=900)&(peak>=8)&(ret<=0.5*peak),
            }
            for policy, condition in conditions.items():
                hit = np.flatnonzero(condition)
                if not len(hit):
                    continue
                i = int(hit[0]); j = np.searchsorted(t,t[i]+1)
                if j >= len(t) or t[j]-(t[i]+1)>5:
                    continue
                overlays.append(dict(common, policy=policy, decision_hold_minutes=age[i]/60,
                    sell_return=ret[j], advantage_vs_original=ret[j]-row["ret_pct"],
                    minutes_freed=(tout-t[j])/60, peak_at_decision=peak[i]))
    return observations, overlays


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    accounts = historical_accounts()
    observations, overlays = checkpoints()
    pd.DataFrame(observations).to_csv(OUT / "checkpoints.csv", index=False)
    pd.DataFrame(overlays).to_csv(OUT / "exit_overlays.csv", index=False)
    summary = []
    frame = pd.DataFrame(overlays)
    for (population, policy), group in frame.groupby(["population", "policy"]):
        summary.append(dict(population=population, policy=policy, n=len(group), days=group.day.nunique(),
            changed_return_points=float(group.advantage_vs_original.sum()), mean_advantage=float(group.advantage_vs_original.mean()),
            improved=int((group.advantage_vs_original>0).sum()), worsened=int((group.advantage_vs_original<0).sum()),
            original_winners=int((group.ret_pct>0).sum()), minutes_freed=float(group.minutes_freed.sum()),
            max_quote_gap=float(group.max_quote_gap.max())))
    payload = dict(account_assumptions="model-chain saved trades, fractional capital, daily reset or continuous as labelled; costs exploratory",
                   accounts=accounts, exit_overlays=summary, sources=SOURCES,
                   quote_manifest=QUOTE_MANIFEST,
                   limitations=["Quote manifests record size and mtime, not content hashes.",
                     "180 historical normal sessions are the union of sessions with a trade in these saved books, not a full exchange calendar.",
                     "Integer-lot sensitivity uses today's 65-unit lot throughout; it is not historical lot-size reconstruction.",
                     "Exit overlays retain original subsequent trades and are not account replays.",
                     "Live and replay populations overlap in dates and cannot be added as independent evidence."])
    (OUT / "results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
