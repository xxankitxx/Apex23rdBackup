"""
Heuristic entry score and strategy-policy commentary.
Target probabilities are unavailable until independently calibrated. Local Greek
scenarios explain the movement required for targets without promising a runner.
"""
from __future__ import annotations
import math
from typing import Any, Dict, Optional, Tuple
from apex import config


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        if val is None or math.isnan(val) or math.isinf(val):
            return default
        return float(val)
    except (ValueError, TypeError):
        return default


def _safe_sigmoid(x: float) -> float:
    cx = max(-30.0, min(30.0, float(x)))
    return 1.0 / (1.0 + math.exp(-cx))


def compute_trade_conviction(
    ctx: Dict[str, Any],
    opt: Dict[str, Any],
    book: Any,
    reason: str,
) -> Dict[str, Any]:
    """
    Computes advance target probabilities, conviction tier, holding directive,
    and post-entry detailed explanation immediately upon trade fill.
    """
    px = _safe_float(opt.get("ltp") or opt.get("entry") or opt.get("bid"), 100.0)
    delta = max(0.01, min(0.99, abs(_safe_float(opt.get("delta"), 0.50))))
    iv = _safe_float(opt.get("iv"), 14.0)
    rr = str(opt.get("rr") or "CE").upper()
    d = 1 if rr == "CE" else -1
    book_name = getattr(book, "name", None) or (book if isinstance(book, str) else "")

    spot = _safe_float(ctx.get("spot"), 0.0)
    fut = _safe_float(ctx.get("fut"), spot)
    regime = str((ctx.get("regime") or {}).get("state") or "NORMAL").upper()

    # 1. Structural Headroom Calculation
    room_pts = 0.0
    room_pct = 0.5
    day_obj = ctx.get("day_obj")
    if day_obj is not None and spot > 0:
        try:
            levels = day_obj.ahead(spot, d)
            if levels and len(levels) > 0:
                next_lv, lv_name = levels[0]
                room_pts = abs(next_lv - spot)
                room_pct = max(0.01, (room_pts / spot) * 100.0)  # percentage headroom (avoid 0.1% clamp distortion)
        except Exception:
            room_pts = 45.0
            room_pct = (45.0 / (spot if spot > 0 else 25000.0)) * 100.0
    else:
        # Fallback based on day extremes
        hi = _safe_float(ctx.get("spot_hi") or ctx.get("fut_hi"), spot + 40.0)
        lo = _safe_float(ctx.get("spot_lo") or ctx.get("fut_lo"), spot - 40.0)
        room_pts = max(10.0, (hi - spot) if d > 0 else (spot - lo))
        room_pct = max(0.01, (room_pts / (spot if spot > 0 else 25000.0)) * 100.0)

    # 2. Impulse & Trigger Magnitude
    pb = ctx.get("pb_trade") or ctx.get("pb") or {}
    orb = ctx.get("orb_trade") or {}
    imp_rng = _safe_float(pb.get("rng") or orb.get("rng"), 0.0)
    if imp_rng <= 0:
        # Check signal snapshot
        sig = ctx.get("signal") or {}
        imp_rng = _safe_float(sig.get("impulse_pts") or sig.get("move_pts"), 25.0)

    # 3. Order Flow & Heavyweight Pressure
    pressure = ctx.get("pressure") or ctx.get("edge") or {}
    edge_fb = ctx.get("edge") or {}
    w_fb = ctx.get("weather") or ctx.get("weather_trig") or {}
    raw_flow = None
    flow_key = None
    for _src in (pressure, edge_fb, w_fb):
        for _fk in ("fut_ofi", "fut_ofi60", "ofi", "fut_tot_imb"):
            if _src.get(_fk) is not None:
                raw_flow = _src.get(_fk)
                flow_key = _fk
                break
        if raw_flow is not None:
            break
    flow_imb = _safe_float(raw_flow, 0.0)
    # Cont OFI (fut_ofi60) is measured in top-of-book depth units (~-30..+30); compress smoothly to [-1, +1]
    if flow_key == "fut_ofi60":
        flow_norm = math.tanh(flow_imb / 10.0)
    else:
        flow_norm = max(-1.0, min(1.0, flow_imb))
    flow_aligned = flow_norm if d > 0 else -flow_norm
    if pressure.get("bid_depth") is not None or pressure.get("ask_depth") is not None:
        bid_depth = _safe_float(pressure.get("bid_depth"), 50.0)
        ask_depth = _safe_float(pressure.get("ask_depth"), 50.0)
        raw_skew = (bid_depth - ask_depth) / max(1.0, (bid_depth + ask_depth))
    else:
        raw_skew = _safe_float(
            edge_fb.get("fut_imb5") if edge_fb.get("fut_imb5") is not None else edge_fb.get("fut_tot_imb"),
            0.0,
        )
    depth_skew = max(-1.0, min(1.0, raw_skew if d > 0 else -raw_skew))

    # 4. Hand-written continuous score (not an empirically fitted probability).
    # Incorporates Microstructure Kyle's Lambda proxy (OFI & Depth Skew),
    # Options Surface Gamma Convexity (Gamma ~ 4 * Delta * (1 - Delta)),
    # Hawkes Self-Exciting Cluster Velocity (tanh(Impulse)), and Structural Headroom Runway.
    z = -0.15

    # Structural Headroom Runway (logarithmic saturation)
    z += 1.2 * math.log(1.0 + max(0.0, room_pct) / 0.25)

    # Hawkes Self-Exciting Momentum / Impulse Velocity
    z += 0.8 * math.tanh((imp_rng - 25.0) / 20.0)

    # Options Surface Gamma Convexity: peak at ATM (delta=0.50)
    gamma_proxy = 4.0 * delta * (1.0 - delta)
    z += 1.0 * (gamma_proxy - 0.95)

    # Order Flow Toxicity & Microstructure Pressure (Kyle's Lambda & OFI proxy)
    z += 0.8 * flow_aligned + 0.8 * depth_skew

    # Regime Prior
    if "TREND" in regime or "EXPANSION" in regime or "BREAKOUT" in regime:
        z += 0.5
    elif "CHOP" in regime or "RANGE" in regime or "MEAN_REV" in regime:
        z -= 0.8

    # Noise Infiltration / Chop Damping Penalty
    w = ctx.get("weather") or ctx.get("weather_trig") or {}
    er60 = _safe_float(w.get("er60"), -1.0)
    rng15 = _safe_float(ctx.get("range15") or w.get("rng15"), 50.0)
    if er60 >= 0 and er60 < 0.10:
        z -= 1.0
    elif er60 >= 0.25:
        z += 0.4
    if rng15 < 25.0:
        z -= 0.5

    # Monotonic Sigmoid Activation for Score [0, 100]
    score = 100.0 * _safe_sigmoid(z)
    score = max(5.0, min(95.0, score))

    # 5. Legacy target-score transforms retained for research diagnostics only.
    # Identical positive slope k=1.35 guarantees strict monotonicity: P(>=10%) > P(>=20%) > P(>=30%)
    # with calibrated separation avoiding 0.0%/100.0% saturation.
    k = 1.35
    p_10 = _safe_sigmoid(k * (z - (-0.05)))
    p_20 = _safe_sigmoid(k * (z - 0.70))
    p_30 = _safe_sigmoid(k * (z - 1.50))

    # Continuous Expected Peak (%) via logistic mapping [5.0%, 40.0%]
    exp_peak = 5.0 + 35.0 * _safe_sigmoid(1.5 * (z - 0.3))

    book_name = getattr(book, "name", None) or (book if isinstance(book, str) else "")
    v_cfg = getattr(book, "p", None) or (config.VARIANTS.get(book_name, {}) if hasattr(config, "VARIANTS") else {})
    council_name = v_cfg.get("council")
    is_council = bool(council_name)
    is_adv_expand = ("adv_expand" in book_name) or (council_name == "adv_expand")
    fill_stop = v_cfg.get("fill_stop")
    prem_hard_stop = v_cfg.get("prem_hard_stop")
    prem_stop = v_cfg.get("prem_stop")
    fill_tgt = v_cfg.get("fill_tgt")
    prem_tgt = v_cfg.get("prem_tgt")
    be_early_arm = v_cfg.get("be_early_arm_pct")
    be_early_fl = v_cfg.get("be_early_floor_pct")
    be_arm = v_cfg.get("be_arm_pct")
    be_fl = v_cfg.get("be_floor_pct")
    gt_arm = v_cfg.get("gt_arm_pct")
    gt_keep = v_cfg.get("gt_keep")
    lock_pct = v_cfg.get("lock_pct")
    lock_trail = v_cfg.get("lock_trail_pct")
    spot_trail = v_cfg.get("spot_trail")
    max_hold_s = v_cfg.get("max_hold_s")
    has_be_ladder = bool(be_early_arm is not None or be_arm is not None)

    if is_adv_expand:
        _floor_summary = "Breakeven arms at +9.0% (+2.0% floor) on normal / +15.0% on expiry; giveback at +20.0%."
        _scratch_summary = "Breakeven arms at +9.0% (+2.0% floor) · Giveback arms at +20.0% (55% profit retention)"
    elif has_be_ladder:
        _e_arm = float(be_early_arm if be_early_arm is not None else 4.5)
        _e_fl = float(be_early_fl if be_early_fl is not None else 0.5)
        _b_arm = float(be_arm if be_arm is not None else 8.0)
        _b_fl = float(be_fl if be_fl is not None else 2.0)
        _floor_summary = f"Early cushion locks +{_e_fl:.1f}% at +{_e_arm:.1f}%; breakeven locks +{_b_fl:.1f}% at +{_b_arm:.1f}%."
        _scratch_summary = f"Early cushion arms at +{_e_arm:.1f}% (+{_e_fl:.1f}% floor) · Breakeven arms at +{_b_arm:.1f}% (+{_b_fl:.1f}% floor)"
    elif council_name:
        _floor_summary = f"Governed dynamically by council strategy ({council_name}) rules snapshot."
        _scratch_summary = f"Council rules ({council_name}) enforce dynamic BE / ramp / giveback floors."
    elif prem_stop and prem_tgt:
        _floor_summary = f"Fixed premium stop -{float(prem_stop):.1f}% / target +{float(prem_tgt):.1f}% (no early breakeven ratchet)."
        _scratch_summary = "No early cushion or breakeven ratchet configured; managed by stop/target/hold clock."
    elif gt_arm is not None:
        _keep_pct = int(round(float(gt_keep if gt_keep is not None else 0.8) * 100))
        _floor_summary = f"No early +4.5%/+8% cushion; gain trail arms at +{float(gt_arm):.1f}% ({_keep_pct}% retention)."
        _scratch_summary = f"Gain trail arms at +{float(gt_arm):.1f}% ({_keep_pct}% retention); no +4.5%/+8% scratch ratchet."
    elif lock_pct is not None and float(lock_pct) > 0:
        _floor_summary = f"No early +4.5%/+8% cushion; profit lock activates at +{float(lock_pct):.1f}%."
        _scratch_summary = f"Profit lock at +{float(lock_pct):.1f}% ({float(lock_trail or 10.0):.1f}% trail); no early +4.5% floor."
    else:
        _floor_summary = "No early +4.5%/+8.0% cushion ratchet configured on this book."
        _scratch_summary = "Standard exit logic only (no early +0.5%/+2.0% floor armed by strategy)."

    if score >= 65.0:
        # SUPER-RUNNER TIER (Confirmed expansion with institutional momentum & headroom)
        tier = "SUPER-RUNNER"
        badge = "SUPER-RUNNER CANDIDATE"
        badge_class = "cv-super"
        directive = "HOLD FOR RUNNER (+20% to +30%)"
        guidance_detail = f"Confirmed institutional headroom & order flow. {_floor_summary}"
        scratch_rule = _scratch_summary
        holding_horizon = "10 to 25 minutes (Patience for expansion)"
        trail_elasticity = "Wide Leash (forward trail / runner lock)"

    elif score >= 45.0:
        # TREND EXPANSION TIER (Standard trend lifecycle)
        tier = "TREND-EXPANSION"
        badge = "TREND EXPANSION"
        badge_class = "cv-trend"
        directive = "TRAIL EXPANSION (PER STRATEGY RULES)"
        guidance_detail = f"Follow strategy expansion rules. {_floor_summary}"
        scratch_rule = _scratch_summary
        holding_horizon = "5 to 15 minutes (Standard trend lifecycle)"
        trail_elasticity = "Standard Leash (per book trail rules)"

    elif score >= 28.0:
        # IMPULSE SCALP TIER (Quick impulse capture)
        tier = "IMPULSE-SCALP"
        badge = "IMPULSE SCALP"
        badge_class = "cv-scalp"
        directive = "BOOK EARLY ON STALL (+8% TO +10%)"
        guidance_detail = f"Moderate setup (+8% to +10% expected swing). {_floor_summary}"
        holding_horizon = "2 to 6 minutes (Quick impulse capture)"
        trail_elasticity = "Tight Leash (strict stop / fast stall awareness)"
        scratch_rule = _scratch_summary

    else:
        # STALL RISK TIER (Strict capital defense)
        tier = "STALL-RISK"
        badge = "STALL / SCRATCH RISK"
        badge_class = "cv-risk"
        directive = "DEFEND CAPITAL (LOW HEADROOM)"
        guidance_detail = f"Chop/range risk — tight capital defense. {_floor_summary}"
        holding_horizon = "1 to 4 minutes (Strict capital defense)"
        trail_elasticity = "Ultra-Tight Leash (tight defense per strategy)"
        scratch_rule = _scratch_summary

    # 6. Post-Entry Detailed Multi-Factor Explanation
    clean_why = str(reason or "").replace("spot ", "").replace("pb ", "Pullback ")
    thesis = (
        f"Entered Long {opt.get('strike')} {rr} at ₹{px:.2f}. "
        f"Trigger: {clean_why}. Initial impulse range: {imp_rng:.1f} pts. "
        f"Market regime: {regime}. Option delta: {delta:.2f}."
    )

    headroom = (
        f"Next key structural level is {room_pts:.1f} pts away ({room_pct:.2f}% headroom). "
        f"{'High unobstructed runaway capacity — runway clear for multi-level expansion.' if room_pct >= 0.40 else 'Nearby resistance/support ceiling overhead — expect friction and potential stall.'}"
    )

    order_flow = (
        f"Order flow depth skew is {depth_skew:+.2f} ({'Buyers dominating institutional limit book' if depth_skew > 0.05 else 'Sellers pressing limit book or balanced books' if depth_skew < -0.05 else 'Even liquidity distribution'}). "
        f"Delta momentum is aligned with {rr} direction."
    )

    if fill_stop:
        stop_pct = float(fill_stop)
        stop_desc = f"Filler bracket stop at -{stop_pct:.1f}% (₹{px * (1.0 - stop_pct/100.0):.2f})"
    elif prem_hard_stop and not is_council:      # 13 Dec: council books inherit the number but never run it
        stop_pct = float(prem_hard_stop)
        stop_desc = f"Premium hard stop at -{stop_pct:.1f}% (₹{px * (1.0 - stop_pct/100.0):.2f})"
    elif prem_stop:
        stop_pct = float(prem_stop)
        stop_desc = f"Premium stop at -{stop_pct:.1f}% (₹{px * (1.0 - stop_pct/100.0):.2f})"
    elif is_adv_expand or is_council:
        stop_pct = 15.0
        stop_desc = f"Council premium stop at -{stop_pct:.1f}% (₹{px * 0.85:.2f})"
    elif spot_trail:
        stop_desc = f"Spot trail stop at -{float(spot_trail):.1f} pts (no fixed premium stop)"
    else:
        stop_desc = "Configured book exit / spot-trail defense"

    if fill_tgt:
        tgt_desc = f"Target Strategy: Fixed filler target at +{float(fill_tgt):.1f}% (₹{px * (1.0 + float(fill_tgt)/100.0):.2f})."
    elif prem_tgt:
        hold_note = f" (max hold {int(max_hold_s // 60)} min)" if max_hold_s else ""
        tgt_desc = f"Target Strategy: Fixed premium target at +{float(prem_tgt):.1f}% (₹{px * (1.0 + float(prem_tgt)/100.0):.2f}){hold_note}."
    else:
        tgt_desc = f"Target Strategy: {directive}. Expected peak: ~{exp_peak:.1f}%. Horizon: {holding_horizon}."

    if is_adv_expand:
        holding_plan = (
            f"1. INITIAL RISK: {stop_desc}.\n"
            f"2. BREAKEVEN PROTECTION: At +9.0% gain (₹{px * 1.09:.2f}), floor locks +2.0% (₹{px * 1.02:.2f}) (+15.0% on expiry).\n"
            f"3. RUNNER RETENTION: At +20.0% gain (₹{px * 1.20:.2f}), retains 55% of peak gains (forward trail 35 pts).\n"
            f"4. {tgt_desc}"
        )
    elif has_be_ladder:
        _e_arm = float(be_early_arm if be_early_arm is not None else 4.5)
        _e_fl = float(be_early_fl if be_early_fl is not None else 0.5)
        _b_arm = float(be_arm if be_arm is not None else 8.0)
        _b_fl = float(be_fl if be_fl is not None else 2.0)
        holding_plan = (
            f"1. INITIAL RISK: {stop_desc}.\n"
            f"2. EARLY CUSHION: At +{_e_arm:.1f}% gain (₹{px * (1.0 + _e_arm/100.0):.2f}), floor locks +{_e_fl:.1f}% (₹{px * (1.0 + _e_fl/100.0):.2f}).\n"
            f"3. PROFIT LOCK: At +{_b_arm:.1f}% gain (₹{px * (1.0 + _b_arm/100.0):.2f}), floor ratchets to +{_b_fl:.1f}% (₹{px * (1.0 + _b_fl/100.0):.2f}).\n"
            f"4. {tgt_desc}"
        )
    elif is_council:
        holding_plan = (
            f"1. INITIAL RISK: {stop_desc}.\n"
            f"2. DYNAMIC FLOORS: Council ({council_name}) governs BE / ramp / giveback floors (only active when shown on live rail).\n"
            f"3. {tgt_desc}"
        )
    elif gt_arm is not None:
        _keep_pct = int(round(float(gt_keep if gt_keep is not None else 0.8) * 100))
        holding_plan = (
            f"1. INITIAL RISK: {stop_desc}.\n"
            f"2. GAIN TRAIL: No +4.5%/+8.0% cushion; trail arms at +{float(gt_arm):.1f}% (₹{px * (1.0 + float(gt_arm)/100.0):.2f}) keeping {_keep_pct}% of smoothed peak.\n"
            f"3. {tgt_desc}"
        )
    elif lock_pct is not None and float(lock_pct) > 0:
        holding_plan = (
            f"1. INITIAL RISK: {stop_desc}.\n"
            f"2. PROFIT LOCK: No +4.5%/+8.0% cushion; profit lock activates at +{float(lock_pct):.1f}% ({float(lock_trail or 10.0):.1f}% trail).\n"
            f"3. {tgt_desc}"
        )
    else:
        holding_plan = (
            f"1. INITIAL RISK: {stop_desc}.\n"
            f"2. FLOOR POLICY: No early cushion or breakeven ratchet configured on {book_name or 'this book'}.\n"
            f"3. {tgt_desc}"
        )

    # A monotone hand-written score is not an empirical target probability.
    # Keep its values as explicitly named research diagnostics, never as odds.
    from .premium_plan import premium_plan
    plan = premium_plan(ctx, opt, entry=opt.get("entry") or px)
    if tier == "SUPER-RUNNER":
        tier, badge = "HIGH-SCORE", "HIGH HEURISTIC SCORE"
    directive = "FOLLOW STRATEGY RULES; TARGET REACHABILITY IS CONDITIONAL"
    guidance_detail = plan["commentary"]
    # Replace score-derived target/horizon promises while retaining the actual
    # configured policy description generated above.
    if not fill_tgt and not prem_tgt:
        holding_plan = holding_plan.replace(tgt_desc, "Target reachability: see the conditional Greek scenarios; no calibrated peak forecast is available.")
    # 28 Nov (docs/116): the chance of each target from the market's own speed (apex/engine/reach.py). A first-passage
    # base rate (version 2, docs/118): checked on a year for the pullback bracket and for the opening-range book's own
    # stop and clock; marked unverified for any other entry; None whenever its inputs are missing.
    rc = None
    try:
        from .reach import reach as _reach
        rc = _reach(ctx, opt, opt.get("entry") or px, book)
    except Exception:
        rc = None
    p_out = {"10": None, "20": None, "30": None}
    prob_status = "uncalibrated"
    chips = None
    horizon_txt = "15-minute scenario; actual exit follows strategy policy"
    if rc and rc.get("status") != "unavailable":
        p_out.update({k: rc["p"].get(k) for k in p_out})
        prob_status = rc["status"]
        guidance_detail = rc["commentary"]
        chips = rc.get("chips")
        cls = rc.get("cls") or "ODDS AT ENTRY"
        directive = rc.get("headline") or f"+20 % BEFORE THE STOP: {rc['p']['20']:.0f} IN 100"
        tier = cls.replace(" ", "-")
        badge = f"{cls} AT ENTRY: {rc['p']['20']:.0f} IN 100"
        badge_class = "cv-scalp"                          # one colour: the class is not a statement of risk (docs/118)
        horizon_txt = rc.get("clock_text") or horizon_txt
        trail_elasticity = rc.get("exit_text") or trail_elasticity
    return {
        "score": round(score, 1),
        "tier": tier,
        "badge": badge,
        "badge_class": badge_class,
        "p_10": p_out["10"],
        "p_20": p_out["20"],
        "p_30": p_out["30"],
        "expected_peak": None,
        "probability_status": prob_status,
        "reach": rc,
        "chips": chips,
        "chips_checked": _checked(rc),
        "heuristic_target_scores": {"10": round(p_10 * 100, 1), "20": round(p_20 * 100, 1), "30": round(p_30 * 100, 1)},
        "premium_plan": plan,
        "execution_policy": {"source": book_name, "premium_stop_pct": prem_stop,
                             "premium_target_pct": prem_tgt, "max_hold_s": max_hold_s},
        "directive": directive,
        "guidance_detail": guidance_detail,
        "holding_horizon": horizon_txt,
        "trail_elasticity": trail_elasticity,
        "scratch_rule": scratch_rule,
        "explanation": {
            "thesis": thesis,
            "headroom": headroom,
            "order_flow": order_flow,
            "holding_plan": holding_plan,
        },
    }


def _checked(rc):
    """12 Dec (docs/130): the reach card's chips with the correction counted on every taped trade; None without one"""
    try:
        from . import winchance
        return winchance.checked_chips(winchance.load(), rc)
    except Exception:
        return None


def get_live_holding_status(pos: Dict[str, Any], ltp: float) -> Dict[str, Any]:
    """
    Evaluates real-time state of the open trade against its conviction roadmap.
    Returns live guidance updates for the UI.
    """
    cv = pos.get("conviction") or {}
    tier = cv.get("tier", "TREND-EXPANSION")
    entry = _safe_float(pos.get("entry"), 100.0)
    ret_pct = ((ltp - entry) / entry) * 100.0 if entry > 0 else 0.0
    peak_pct = _safe_float(pos.get("gain_peak_pct") or pos.get("peak_pct"), ret_pct)
    rules = pos.get("rules") or {}
    floor_kind = rules.get("floor_kind")
    floor_px = rules.get("floor_px")
    has_floor_px = floor_px is not None and _safe_float(floor_px, -1.0) >= 0.0
    floor_txt = f"₹{float(floor_px):.2f}" if has_floor_px else "active floor"
    floor_gain = ((float(floor_px) - entry) / entry) * 100.0 if (has_floor_px and entry > 0) else None
    floor_gain_txt = f" ({floor_gain:+.1f}%)" if floor_gain is not None else ""
    sl_pct = _safe_float(rules.get("sl_pct"), 0.0)
    danger_thr = -max(5.0, sl_pct * 0.67) if sl_pct > 0 else -10.0

    status_tag = "FRESH ENTRY"
    status_tone = "neutral"
    # 29 Nov: a reach card is a statement AT ENTRY and already shown above; it is not repeated as the live message
    live_msg = "Holding position." if cv.get("chips") else cv.get("guidance_detail", "Holding position.")

    if floor_kind == "STALL_LOCK":
        status_tag = "STALL DETECTED · HARVEST NOW"
        status_tone = "amber"
        live_msg = f"Momentum stalled at peak {peak_pct:+.1f}%. Floor locked at {floor_txt}{floor_gain_txt}. Harvest remaining profit now!"
    elif floor_kind in ("RUNNER_LOCK", "GIVEBACK"):
        status_tag = "SUPER-RUNNER TRAILING ACTIVE" if floor_kind == "RUNNER_LOCK" else "GIVEBACK FLOOR ARMED"
        status_tone = "green"
        live_msg = f"Profit retention armed! Peak gain: {peak_pct:+.1f}%. Trailing bid floor {floor_txt}{floor_gain_txt}."
    elif floor_kind == "RAMP_LOCK":
        status_tag = f"RAMP FLOOR ARMED{floor_gain_txt}"
        status_tone = "green"
        live_msg = f"Progressive ramp floor active at {floor_txt}{floor_gain_txt} (peak {peak_pct:+.1f}%)."
    elif floor_kind in ("BREAKEVEN", "BE_LOCK", "HALF_LOCK"):
        status_tag = f"BREAKEVEN LOCKED{floor_gain_txt}"
        status_tone = "cyan"
        live_msg = f"Profit floor secured at {floor_txt}{floor_gain_txt}. Holding for further expansion."
    elif floor_kind == "EARLY_CUSHION":
        status_tag = f"EARLY CUSHION ARMED{floor_gain_txt}"
        status_tone = "cyan"
        live_msg = f"Free roll active! Capital protected at {floor_txt}{floor_gain_txt}. Let it run."
    elif floor_kind:
        status_tag = f"{str(floor_kind).replace('_', ' ')} ARMED"
        status_tone = "cyan"
        live_msg = f"Strategy floor active at {floor_txt}{floor_gain_txt}."
    elif ret_pct >= 20.0:
        status_tag = f"IN PROFIT ({ret_pct:+.1f}%)"
        status_tone = "green"
        live_msg = f"Open gain {ret_pct:+.1f}% (peak {peak_pct:+.1f}%). Monitoring — no strategy floor armed."
    elif ret_pct >= 8.0:
        status_tag = f"GAINING ({ret_pct:+.1f}%)"
        status_tone = "cyan"
        live_msg = f"Open gain {ret_pct:+.1f}% (peak {peak_pct:+.1f}%). Monitoring — no breakeven floor armed by strategy."
    elif ret_pct >= 4.5:
        status_tag = f"POSITIVE ({ret_pct:+.1f}%)"
        status_tone = "cyan"
        live_msg = f"Open gain {ret_pct:+.1f}% (peak {peak_pct:+.1f}%). Monitoring — no early cushion armed by strategy."
    elif ret_pct <= danger_thr:
        status_tag = "STOP DANGER ZONE"
        status_tone = "red"
        if sl_pct > 0:
            live_msg = f"Approaching configured stop at -{sl_pct:.1f}%. Loss is currently {ret_pct:+.1f}%."
        else:
            live_msg = f"Drawdown warning: open loss is currently {ret_pct:+.1f}%."

    return {
        "status_tag": status_tag,
        "status_tone": status_tone,
        "live_msg": live_msg,
        "ret_pct": round(ret_pct, 1),
        "peak_pct": round(peak_pct, 1),
    }
