"""
Preview Server for ApexOptions Dashboard UI (100-Agent Council Demo).
Starts a standalone local server on http://127.0.0.1:8785 to preview the
Advance Holding Conviction HUD and Post-Entry Detailed Explanation Card.
"""
from __future__ import annotations
import asyncio
import datetime
import json
import math
import os
import random
import sys
import time

# Ensure project root is on sys.path
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from fastapi import FastAPI, Response, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
import uvicorn

from apex import config
from apex.engine.trade_conviction import compute_trade_conviction, get_live_holding_status

app = FastAPI(title="ApexOptions UI Preview")

# Mount static directory
STATIC_DIR = config.STATIC_DIR
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
def get_index():
    with open(os.path.join(STATIC_DIR, "index.html"), "r", encoding="utf-8") as f:
        content = f.read()
    return Response(content, media_type="text/html")


# Persistent high-water mark memory for the simulated trade (strictly monotonic)
_SIM_MEMORY = {
    "entry_time_str": "10:15:00",
    "t_in": None,
    "peak_pts": 0.0,
    "best_prem": 142.50,
    "peak_ret": 0.0,
}

class _PreviewBook:
    """28 Nov (docs/118): a stand-in for the pullback book, so the preview shows the real reach card."""
    name = "apex_edge"
    pos = None

    def __init__(self):
        self.p = config.VARIANTS["apex_edge"]
        self.ctl = {"pb_trade": {"rng": 58.0, "f": 0.6}, "ep_type": "SPOT-PULLBACK"}


def build_sample_state(sim_t: float) -> dict:
    now_dt = datetime.datetime.now()
    now_s = now_dt.hour * 3600 + now_dt.minute * 60 + now_dt.second

    if _SIM_MEMORY["t_in"] is None:
        _SIM_MEMORY["t_in"] = now_s - int(sim_t)
        _SIM_MEMORY["entry_time_str"] = (now_dt - datetime.timedelta(seconds=int(sim_t))).strftime("%H:%M:%S")

    entry_px = 142.50
    # Simulate realistic price oscillation with underlying upward drift
    cycle = math.sin(sim_t * 0.35)
    drift = min(42.0, (sim_t * 0.40))
    noise = (random.random() - 0.48) * 1.2
    pts_gain = max(0.0, drift + cycle * 4.5 + noise)
    ltp = round(entry_px + pts_gain, 2)
    ret_pct = round((pts_gain / entry_px) * 100.0, 2)

    # STRICTLY MONOTONIC MEMORY: Once a peak is achieved, it can NEVER decrease
    _SIM_MEMORY["peak_pts"] = max(_SIM_MEMORY["peak_pts"], pts_gain)
    _SIM_MEMORY["best_prem"] = max(_SIM_MEMORY["best_prem"], ltp)
    _SIM_MEMORY["peak_ret"] = max(_SIM_MEMORY["peak_ret"], ret_pct)

    peak_ret = _SIM_MEMORY["peak_ret"]
    best_prem = _SIM_MEMORY["best_prem"]
    peak_pts = _SIM_MEMORY["peak_pts"]

    lots = 25
    qty = lots * 25
    pnl_pts = round(ltp - entry_px, 2)
    pnl_rs = round(pnl_pts * qty, 0)

    # Determine ratchet floor based on peak_ret achieved
    floor_kind = None
    floor_px = None
    if peak_ret >= 20.0:
        floor_kind = "RUNNER_LOCK"
        floor_px = round(entry_px * 1.15, 2)
    elif peak_ret >= 8.0:
        floor_kind = "BREAKEVEN"
        floor_px = round(entry_px * 1.02, 2)
    elif peak_ret >= 4.5:
        floor_kind = "EARLY_CUSHION"
        floor_px = round(entry_px * 1.005, 2)

    sample_ctx = {
        "spot": 23550.0 + pts_gain * 0.8,
        "fut": 23565.0 + pts_gain * 0.85,
        "regime": {"state": "TREND_EXPANSION"},
        "spot_hi": 23680.0,
        "spot_lo": 23450.0,
        "pb_trade": {"rng": 58.0},
        "edge": {"v_min30": 68.0},                    # Nifty's speed over the last 30 min, as the engine records it
        "now_dt": datetime.datetime(2026, 11, 24, 10, 15),   # two days before the sample option's expiry
        "now_s": float(_SIM_MEMORY["t_in"]), "pb": {"ext_t": float(_SIM_MEMORY["t_in"]) - 150.0},   # as at the entry
        "pressure": {"fut_ofi": 0.75, "bid_depth": 68.0, "ask_depth": 32.0},
        "advisors": [],
    }
    sample_opt = {
        "key": "NIFTY26NOV23550CE",
        "id": 10,
        "strike": 23550,
        "rr": "CE",
        "expiry": "2026-11-26",
        "ltp": entry_px,
        "bid": entry_px - 0.2,
        "ask": entry_px + 0.2,
        "delta": 0.53,
        "gamma": 0.0012,
        "theta_min": -0.045,
        "iv": 14.1,
    }
    cv = compute_trade_conviction(sample_ctx, dict(sample_opt, entry=entry_px), _PreviewBook(), "CE pullback")

    pos = {
        "key": "NIFTY26NOV23550CE",
        "id": 10,
        "strike": 23550,
        "rr": "CE",
        "expiry": "2026-11-26",
        "lots": lots,
        "qty": qty,
        "slices": 1,
        "entry": entry_px,
        "entry_bid": entry_px - 0.2,
        "entry_ask": entry_px + 0.2,
        "last": ltp,
        "t_in": _SIM_MEMORY["t_in"],
        "time_in": _SIM_MEMORY["entry_time_str"],
        "dir": 1,
        "spot_in": 23550.0,
        "delta_in": 0.53,
        "iv_in": 14.1,
        "why": "spot breakout R1",
        "pnl_pts": pnl_pts,
        "pnl_rs": pnl_rs,
        "ret_pct": ret_pct,
        "gain_peak_pct": peak_ret,
        "peak_pts": round(peak_pts, 2),
        "best_prem": round(best_prem, 2),
        "hold_s": int(sim_t),
        "conviction": cv,
        "rules": {
            "book": "council",
            "sl_pct": 15.0,
            "sl_px": round(entry_px * 0.85, 2),
            "floor_kind": floor_kind,
            "floor_px": floor_px,
            "peak_pct": peak_ret,
            "peak_bid": round(best_prem, 2),
            "be_arm_pct": 8.0,
            "be_early_arm_pct": 4.5,
        },
        "g": {"delta": round(0.53 + pts_gain * 0.005, 2), "theta_min": -0.85, "iv": 14.4},
    }

    pos["live_status"] = get_live_holding_status(pos, ltp)

    closed_trade_1 = {
        "time_in": "09:32:10",
        "time_out": "09:44:22",
        "rr": "CE",
        "strike": 23500,
        "lots": 20,
        "qty": 500,
        "entry": 115.0,
        "exit": 147.2,
        "pnl_pts": 32.2,
        "pnl_rs": 16100.0,
        "ret_pct": 28.0,
        "hold_s": 732,
        "reason": "TRAIL (locked +25% at 09:42:15)",
        "capital_after": 196100.0,
        "conviction": {
            "tier": "SUPER-RUNNER",
            "badge_class": "cv-super",
            "p_10": 88.0,
            "p_20": 75.0,
            "p_30": 42.0,
            "expected_peak": 29.5,
        },
    }
    closed_trade_2 = {
        "time_in": "10:02:15",
        "time_out": "10:06:40",
        "rr": "PE",
        "strike": 23550,
        "lots": 22,
        "qty": 550,
        "entry": 92.0,
        "exit": 100.5,
        "pnl_pts": 8.5,
        "pnl_rs": 4675.0,
        "ret_pct": 9.2,
        "hold_s": 265,
        "reason": "STALL-LOCK (harvested at stall)",
        "capital_after": 200775.0,
        "conviction": {
            "tier": "IMPULSE-SCALP",
            "badge_class": "cv-scalp",
            "p_10": 42.0,
            "p_20": 5.0,
            "p_30": 0.0,
            "expected_peak": 8.5,
        },
    }

    # 2 Dec: the "what I would do now" card with the side reading, so the preview shows the real layout
    import numpy as _np
    from apex.engine import sidenow as _sn, voice as _voice
    _i = 4200 + int(sim_t) % 600
    _f = _np.full(_i + 1, 25800.0)
    _f[1500:] = 25800.0 - _np.minimum(_np.arange(_i + 1 - 1500) * 0.08, 150.0)
    _now = _sn.read(_i, _f, {"prof": [0.002] * 375, "pc": 25790.0})
    _now.update(expiry=False, record=_sn.record(_now["score"], False),
                buy={"strike": 25650, "rr": "PE", "ask": 212.4, "lots": 7, "cost_rs": 96642, "approx": False} if _now["side"] else None)
    _hold_on = int(sim_t) % 40 < 20
    _h = {"rr": "CE", "strike": 23550, "lots": lots, "entry": entry_px, "bid": ltp, "ret_pct": ret_pct, "peak_pct": peak_ret,
          "since": _SIM_MEMORY["entry_time_str"], "src": "ts_c20_9y", "from": _voice.book_words("ts_c20_9y"),
          "record": ("Checked record, live trades of ts_c20_9y to 2026-12-02: 41 trades, 46 % won, average +1.7 %. "
                     "Forecast says target first 48 %: with 45 % or more, 22 trades, 55 % won, average +3.1 % "
                     "(the other side: 19 trades, 37 % won, average +0.1 %). No reading has always won."),
          "held_s": int(sim_t), "exits": [{"kind": "SL", "label": "premium stop -15 %", "px": round(entry_px * 0.85, 2),
                                           "away_px": round(ltp - entry_px * 0.85, 2)},
                                          {"kind": "TIME", "label": "forced flat", "at": "15:20"}],
          "nearest": None, "level": "HOLD", "stale": None, "floor_arms_pct": 8.0}
    _vhead, _vlines = _voice.Voice._say_hold(dict(_h, conviction=None))
    voice_sample = {"v": 1, "time": now_dt.strftime("%H:%M:%S"), "lead": "ts_c20_9y", "capital": 185000,
                    "day": {"trades": 2, "won": 2, "pnl_rs": 20775}, "now": _now,
                    "recent": [{"time": "10:06", "event": "exit", "book": "spot_orb45", "ret_pct": 9.2}]}
    if _hold_on:
        voice_sample.update(mode="HOLDING", hold=_h, headline=_vhead, lines=_vlines)
    else:
        voice_sample.update(mode="WAITING", headline="I am flat. I need a 40-pt move of the forward in 20 min to a new 20-min high or low.",
                            lines=["The forward has moved -31 pts and sits 4 pts over its low. 20-min range 58 pts."],
                            books=[{"book": b, "ready": True, "veto": None, "text": "ready"}
                                   for b in ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")])
    closed_trade_1["src"], closed_trade_2["src"] = "spot_orb45", "noise_brk"

    return {
        "voice": voice_sample,
        "mode": "PAPER",
        "now": now_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "feed": "LIVE",
        "health": "OK",
        "vix": 13.8,
        "spot": round(23550.0 + pts_gain * 0.8, 1),
        "fut": round(23565.0 + pts_gain * 0.85, 1),
        "champion": "t28_fill",
        "book": {"capital": 185000.0 + pnl_rs, "trades": 3, "wins": 2, "pnl_rs": 20775.0 + pnl_rs, "pnl_pts": 40.7 + pnl_pts},
        "pos": pos,
        "trades": [closed_trade_2, closed_trade_1],
        "events": [
            {"t": (now_dt - datetime.timedelta(seconds=int(sim_t))).strftime("%H:%M:%S"), "k": "ENTRY", "x": f"Bought {lots} lots 23550 CE at {entry_px:.2f} · [SUPER-RUNNER (77%)]"},
            {"t": "10:06:40", "k": "EXIT", "x": "Sold 22 lots 23550 PE at 100.50 (+9.2%) · STALL-LOCK"},
            {"t": "09:44:22", "k": "EXIT", "x": "Sold 20 lots 23500 CE at 147.20 (+28.0%) · TRAIL"},
        ],
        "blackout": {"on": False},
        "regime": {"state": "TREND_EXPANSION"},
        "variants": [
            {"name": "t28_fill", "pnl_rs": 39195.0, "pnl_pts": 58.2, "open": True},
            {"name": "t28_fwd", "pnl_rs": 32400.0, "pnl_pts": 48.5, "open": True},
            {"name": "conductor", "pnl_rs": 28500.0, "pnl_pts": 42.1, "open": True},
        ],
    }


@app.get("/api/instruments")
def get_instruments():
    return {
        "items": [
            {"id": 0, "sym": "NIFTY", "kind": "SPOT", "prec": 1},
            {"id": 1, "sym": "NIFTY-FUT", "kind": "FUT", "prec": 1},
            {"id": 10, "sym": "NIFTY26NOV23550CE", "kind": "OPT", "strike": 23550, "rr": "CE", "expiry": "2026-11-26"},
        ]
    }


_START_TIME = time.time()

@app.get("/api/state")
def get_state():
    sim_t = time.time() - _START_TIME + 25.0
    return build_sample_state(sim_t)


@app.websocket("/ws/state")
async def ws_state(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            sim_t = time.time() - _START_TIME + 25.0
            st = build_sample_state(sim_t)
            await ws.send_text(json.dumps(st))
            await asyncio.sleep(0.25)
    except (WebSocketDisconnect, asyncio.CancelledError):
        pass


@app.websocket("/ws/ticks")
async def ws_ticks(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await asyncio.sleep(1.0)
    except (WebSocketDisconnect, asyncio.CancelledError):
        pass


def run_preview(port: int = 8785):
    print(f"\n=======================================================")
    print(f"APEXOPTIONS UI PREVIEW SERVER RUNNING")
    print(f"Open your browser at: http://127.0.0.1:{port}")
    print(f"=======================================================\n")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8785
    run_preview(port)
