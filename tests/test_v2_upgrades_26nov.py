"""Regression tests for 25 Nov reliability, latency, UI accuracy, and 2026-11-26+ C2 upgrades."""
import datetime
import json
import pathlib
import shutil
import subprocess
import types

import pytest

from apex import config
from apex.engine import conductor, paper, rules, voice
from apex.engine.council import Adapter
from apex.engine.trade_conviction import compute_trade_conviction, get_live_holding_status


def test_config_validate_clean_and_variant_count():
    assert config.validate() == []
    assert len(config.VARIANTS) == 169      # +1 conductor_cp (30 Dec, docs/246); +2 conductor_ee, conductor_e50 (30 Dec, docs/245); +1 conductor_pl (24 Dec, docs/189); +3 conductor_pf, conductor_p4, conductor_pp (23 Dec, docs/187); +1 conductor_s17 (17 Dec, docs/147); +mem_brk (16 Dec); +conductor_cxe (15 Dec); +conductor_c9s (13 Dec); +conductor_cy, conductor_p1 (12 Dec); +noise_brk (2 Dec, shadow)


def test_conviction_no_false_armed_claims_and_honest_plans():
    # Without floor_kind, gain zones must NOT claim armed protection
    pos_open = {"entry": 100.0, "peak_pct": 12.0, "conviction": {"directive": "HOLD"}, "rules": {}}
    st10 = get_live_holding_status(pos_open, 110.0)
    assert "armed" not in st10["status_tag"].lower()
    assert "ratchet armed" not in st10["live_msg"].lower()
    assert "no breakeven floor armed" in st10["live_msg"].lower()

    st22 = get_live_holding_status({"entry": 100.0, "rules": {"floor_kind": None}}, 122.0)
    assert "locked trail" not in st22["live_msg"].lower()
    assert "no strategy floor armed" in st22["live_msg"].lower()

    # Council floor_kind values and floor_px=None safety
    st_be = get_live_holding_status({"entry": 100.0, "rules": {"floor_kind": "BE_LOCK", "floor_px": 102.0}}, 108.0)
    assert st_be["status_tag"].startswith("BREAKEVEN TRIGGER")
    assert "+2.0%" in st_be["status_tag"]

    st_gb = get_live_holding_status({"entry": 100.0, "rules": {"floor_kind": "GIVEBACK", "floor_px": 111.0}}, 115.0)
    assert st_gb["status_tag"] == "GIVEBACK FLOOR ARMED"
    assert st_gb["status_tone"] == "green"

    st_null = get_live_holding_status({"entry": 100.0, "rules": {"floor_kind": "RAMP_LOCK", "floor_px": None}}, 112.0)
    assert "RAMP FLOOR ARMED" in st_null["status_tag"]

    # apex_edge holding plan reflects real -10% stop / +20% target, not fake +4.5%/-15%
    ctx = {
        "spot": 24000.0, "fut": 24020.0, "regime": {"state": "TREND"},
        "spot_hi": 24080.0, "spot_lo": 23940.0,
        "pressure": {"fut_ofi": None, "fut_ofi60": 0.9, "bid_depth": 70.0, "ask_depth": 30.0},
    }
    opt = {"strike": 24000, "rr": "CE", "ltp": 120.0, "delta": 0.52, "iv": 13.0}
    res_pos = compute_trade_conviction(ctx, opt, "apex_edge", "pb spot 24000")
    hp = res_pos["explanation"]["holding_plan"]
    assert "-10.0%" in hp and "+20.0%" in hp
    assert "+4.5%" not in hp and "-15.0%" not in hp

    # fut_ofi60 explicit lookup works and beats stale/missing fut_ofi; 0.0 is respected
    ctx_neg = dict(ctx, pressure={"fut_ofi": None, "fut_ofi60": -0.9, "bid_depth": 70.0, "ask_depth": 30.0})
    res_neg = compute_trade_conviction(ctx_neg, opt, "apex_edge", "pb spot 24000")
    assert res_pos["score"] > res_neg["score"]

    ctx_zero_ofi = dict(ctx, pressure={"fut_ofi": 0.0, "fut_ofi60": 0.9, "bid_depth": 50.0, "ask_depth": 50.0})
    res_zero = compute_trade_conviction(ctx_zero_ofi, opt, "apex_edge", "pb spot 24000")
    assert res_zero["score"] < res_pos["score"]


def test_council_adv_expand_snapshot_rules_arms():
    from apex.engine.council import adv_expand
    s = adv_expand.Strategy()
    D_norm = types.SimpleNamespace(day="2026-11-25", dte0=False, T=[1000.0], best=None)
    s._reset(D_norm)
    ad = object.__new__(Adapter)
    ad.strat = s
    p = {"entry": 100.0, "rr": "CE"}
    r_flat = ad._rules(0, D_norm, p, {"peak_bid": 105.0, "i_in": 0})
    assert r_flat["floor_kind"] is None and r_flat["floor_px"] is None
    assert r_flat["be_arm_pct"] == pytest.approx(9.0)
    assert r_flat["gb_arm_pct"] == pytest.approx(20.0)

    r_be = ad._rules(0, D_norm, p, {"peak_bid": 110.0, "i_in": 0})
    assert r_be["floor_kind"] == "BE_LOCK" and r_be["floor_px"] == pytest.approx(102.0)

    r_gb = ad._rules(0, D_norm, p, {"peak_bid": 121.0, "i_in": 0})
    assert r_gb["floor_kind"] == "GIVEBACK" and r_gb["floor_px"] == pytest.approx(100.0 * (1.0 + 0.55 * 0.21))


def test_er60_zero_not_bypassed_and_c2_date_scoping():
    pool = conductor.load_pool()
    assert conductor.pool_problems(pool) == []

    # 2026-11-25 historical state preserved
    e25 = {e["book"] for e in conductor.active_entries(pool, "2026-11-25")}
    assert e25 == {"c20_9y", "t28_fill", "t28_fwd", "adv_expand"}
    assert conductor.active_guards(pool, "2026-11-25") == [("R-032", 1)]

    # 2026-11-26+ C2 state promoted cleanly
    ents26 = conductor.active_entries(pool, "2026-11-26")
    by_b = {e["book"]: e for e in ents26}
    assert set(by_b) == {"spot_orb45", "apex_edge", "t28_dur20", "t28_fill"}
    assert by_b["t28_fill"]["standing"] == "low"
    assert conductor.active_guards(pool, "2026-11-26") == []

    # er60 == 0.0 is zero-efficiency chop and must be vetoed on breakout books
    veto_0 = conductor.regime_admit(
        "2026-11-25", {"book": "adv_expand"},
        {"expiry": "2026-11-25", "weather_trig": {"er60": 0.0}},
    )
    assert veto_0 is not None and "ER60 0.000 < 0.08" in veto_0

    veto_orb0 = conductor.regime_admit(
        "2026-11-26", {"book": "spot_orb45"},
        {"expiry": "2026-11-26", "weather_trig": {"er60": 0.0}},
    )
    assert veto_orb0 is not None and "ER60 0.000 < 0.08" in veto_orb0

    # C2 routing on 2026-11-26+
    assert conductor.regime_admit("2026-11-26", {"book": "spot_orb45"}, {"expiry": "2026-11-26"}) is None
    assert conductor.regime_admit("2026-11-26", {"book": "t28_dur20"}, {"expiry": "2026-11-26"}) is not None
    assert conductor.regime_admit("2026-11-26", {"book": "apex_edge"}, {"expiry": "2026-12-03"}) is None
    assert conductor.regime_admit("2026-11-26", {"book": "c20_9y"}, {"expiry": "2026-11-26"}) is not None

    # Voice._lead matches C2 on 2026-11-26+
    v = voice.Voice()
    c_obj = types.SimpleNamespace(name=conductor.BOOK, day="2026-11-26", regime_mode=True, members=ents26)
    v._adapter = lambda _eng, b: types.SimpleNamespace(strat=object())
    b_exp, _ = v._lead(types.SimpleNamespace(dte0=True, conductor=c_obj, _council_ad={}), )
    b_norm, _ = v._lead(types.SimpleNamespace(dte0=False, conductor=c_obj, _council_ad={}), )
    assert b_exp == "spot_orb45"
    assert b_norm == "apex_edge"


def test_rules_check_coded_fast_path_parity(monkeypatch):
    from apex.engine import weather as weather_mod

    ctx = {
        "now_dt": datetime.datetime(2026, 11, 25, 11, 0, 0),
        "w0": "2026-12-03",
        "day": {},
        "expiry": "2026-12-03",
        "weather": {"er60": 0.22, "dir60": 1, "breadth_up": 0.25, "breadth_dn": 0.75, "fmv300": -20.0},
    }
    opt = {"rr": "CE"}
    b_r2 = paper.Book("fade_switch_r002", {"rules": ("R-002",)}, "2026-11-25")
    b_r2.ctl["ep_type"] = "SPOT-BREAKOUT"
    b_r32 = paper.Book("champ", {"rules": ("R-032",)}, "2026-11-25")

    full_w = weather_mod.photo(ctx, 1, opt, b_r2)
    exp_r2 = rules.check_rule("R-002", full_w, ctx, "SPOT-BREAKOUT")
    exp_r32 = rules.check_rule("R-032", full_w, ctx, "UNKNOWN")

    # Ensure weather.photo is NOT called on all-CODED checks
    monkeypatch.setattr(weather_mod, "photo", lambda *a, **k: (_ for _ in ()).throw(AssertionError("photo should not be called")))
    assert rules.check(b_r2, ctx, opt) == exp_r2
    assert rules.check(b_r32, ctx, opt) == exp_r32


def test_paper_books_cache_and_write_tmp_bytes(tmp_path):
    old_dir = config.PAPER_DIR
    config.PAPER_DIR = str(tmp_path)
    try:
        b = paper.Book("apex_edge", {"prem_stop": 10.0}, "2026-11-26")
        t = paper.ClosedTrade({"key": "NIFTY|OPT|2026-12-03|24000|CE", "entry": 100.0, "exit": 120.0, "t_in": 1.0, "t_out": 2.0, "pnl_rs": 1000.0})
        b.trades.append(t)
        books = {"apex_edge": b}
        txt1 = paper._books_text(books, "2026-11-26", full=False)
        assert json.loads(txt1)["apex_edge"]["trades"][0]["exit"] == 120.0
        # Mutate trade and ensure cache invalidates immediately
        t["exit"] = 125.0
        txt2 = paper._books_text(books, "2026-11-26", full=False)
        assert json.loads(txt2)["apex_edge"]["trades"][0]["exit"] == 125.0
        chunks = paper._books_chunks(books, "2026-11-26", full=False)
        p_out = str(tmp_path / "out.json")
        tmp_f = paper._write_tmp(p_out, chunks, ".tmp")
        assert json.loads(pathlib.Path(tmp_f).read_text(encoding="utf-8"))["apex_edge"]["trades"][0]["exit"] == 125.0
    finally:
        config.PAPER_DIR = old_dir


def test_app_js_crlf_and_node_ui_behavior():
    p = pathlib.Path("apex/static/app.js")
    raw = p.read_bytes()
    assert raw.count(b"\n") == raw.count(b"\r\n"), "app.js must keep CRLF line endings"

    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")

    src = p.read_text(encoding="utf-8")
    # Extract pure helper functions via vm script without executing DOM init line at bottom
    harness = r"""
const vm = require("vm");
const assert = require("assert");
const fs = require("fs");
let code = fs.readFileSync("apex/static/app.js", "utf8");
code = code.split("// ── main loop")[0] || code.replace(/loadInstruments\(\)\.then[\s\S]*$/m, "");
const mockDom = {};
const sandbox = {
  window: { matchMedia: () => ({ matches: false }) },
  document: { getElementById: () => null, documentElement: {}, body: { classList: { toggle() {} } } },
  location: { host: "localhost:8000" },
  getComputedStyle: () => ({ getPropertyValue: () => "#000000" }),
  WebSocket: class { constructor() {} },
  Intl, Math, Number, String, Array, Object, JSON, Map, Date, Promise, AbortController, performance,
  fetch: async () => ({ json: async () => ({ version: 2, items: [{ id: 10, key: "NIFTY|FUT" }] }) }),
  setTimeout, clearTimeout, setInterval, clearInterval,
  put: () => {},        // 28 Dec: the header strip's writer, defined further down the page than this extract reaches
};
vm.createContext(sandbox);
vm.runInContext(code.slice(0, code.indexOf("function connectTicks()")), sandbox);
// Load lines covering connectTicks + getClientLiveStatus + ratchetMapHtml
const lines = code.split("\r\n");
function extractFn(name) {
  const re = new RegExp(`^(async )?function ${name}\\(`);
  const start = lines.findIndex((l) => re.test(l));
  let depth = 0, out = [];
  for (let i = start; i < lines.length; i++) {
    out.push(lines[i]);
    for (const ch of lines[i]) { if (ch === "{") depth++; if (ch === "}") depth--; }
    if (depth === 0 && i > start) break;
  }
  return out.join("\n");
}
vm.runInContext([
  extractFn("loadInstruments"),
  extractFn("connectTicks"),
  extractFn("getClientLiveStatus"),
  extractFn("ratchetMapHtml"),
].join("\n"), sandbox);

vm.runInContext(`
  const assert = __assert;
  const sNoFl = getClientLiveStatus({ entry: 100, rules: {} }, 110, 10, 10);
  assert(!/armed|locked trail/i.test(sNoFl.tag) && !/ratchet armed|early cushion armed|locked trail/i.test(sNoFl.msg), sNoFl.msg);

  const sBe = getClientLiveStatus({ entry: 100, rules: { floor_kind: "BE_LOCK", floor_px: 102 } }, 109, 9, 9);
  assert(sBe.tag.includes("BREAKEVEN TRIGGER") && sBe.tag.includes("+2.0%"), sBe.tag);

  const rm = ratchetMapHtml({ rules: {} }, { params: { prem_stop: 10, prem_tgt: 20 } });
  assert(rm.includes("Stop −10%") && rm.includes("Target +20%") && !rm.includes("4.5") && !rm.includes("15%"), rm);

  let ticksSeen = [];
  onTick = (r) => ticksSeen.push(r);
  idOf = () => -1;
  INST = { 1: { id: 1, key: "NIFTY|FUT" } };
  REGV = 1;
  last[1] = 24000;
  let wsInst = null;
  WebSocket = class { constructor() { wsInst = this; } };
  connectTicks();
  __done = (async () => {
    wsInst.onmessage({ data: JSON.stringify({ v: 2, r: [[10, 24100, 0, 0, 0, 0, 0, 0, 0]] }) });
    assert.strictEqual(ticksSeen.length, 0, "ticks during REGV transition must queue, not run on stale INST");
    await new Promise((r) => setTimeout(r, 30));
    assert.strictEqual(REGV, 2);
    assert.strictEqual(last[1], undefined, "stale last entry must clear after REGV swap");
    assert.strictEqual(ticksSeen.length, 1, "queued ticks must flush against new INST");
  })();
`, sandbox);
sandbox.__done.catch((e) => { console.error(e); process.exit(1); });
"""
    harness = harness.replace("const sandbox = {\n", "const sandbox = {\n  __assert: assert,\n  console,\n  process,\n  __done: null,\n")
    proc = subprocess.run([node, "-e", harness], capture_output=True, text=True, check=False)
    assert proc.returncode == 0, f"node failed:\nSTDOUT:{proc.stdout}\nSTDERR:{proc.stderr}"


def test_c20_9y_y_upto_parity_and_liveday_cache():
    import numpy as np
    from apex.engine.council import c20_9y

    class FakeDay:
        def __init__(self, n=120):
            self.day = "2026-11-26"
            self.T = np.arange(n, dtype=float)
            self.K = np.array([24000, 24050, 24100])
            self.col = {(24000, "CE"): 0, (24000, "PE"): 1, (24050, "CE"): 2, (24050, "PE"): 3, (24100, "CE"): 4, (24100, "PE"): 5}
            self.fwd = np.full(n, np.nan)
            self.spot = np.full(n, np.nan)
            self.iv = np.full((n, 6), np.nan)
            for i in range(40, n):
                self.fwd[i] = 24020.0 + (i - 40) * 0.8
                self.iv[i, :] = 0.14 + 0.0005 * (i - 40)
            self.fwd[70] = np.nan

        def i_at(self, h, m, s=0):
            return 0

    class FakeLiveDay(FakeDay):
        fwd_fresh = np.zeros(120, dtype=bool)

    class DummyY(c20_9y._YMixin):
        pass

    # Reference uncached values
    d_kit = FakeDay()
    s_kit = DummyY()
    s_kit._y_reset(d_kit)
    s_kit._y_upto(119, d_kit)
    assert np.isnan(s_kit._y_avg[35])
    assert np.isfinite(s_kit._y_avg[70])  # rolling mean carries finite window through 1-sec NaN
    expected_avg_40 = s_kit.IV_SCALE * 0.14
    assert s_kit._y_raw[40] == pytest.approx(expected_avg_40)

    # LiveDay shared cache across two strategies
    d_live = FakeLiveDay()
    a = DummyY(); b = DummyY()
    a._y_reset(d_live); b._y_reset(d_live)
    a._y_upto(119, d_live)
    b._y_upto(119, d_live)
    assert np.allclose(a._y_avg, s_kit._y_avg, equal_nan=True)
    assert b._y_raw is a._y_raw and b._y_avg is a._y_avg and b._y_last == 119


def test_c3_upgrade_scoping_and_orb45_hard_stop_27nov():
    pool = conductor.load_pool()
    assert conductor.pool_problems(pool) == []
    assert config.VARIANTS["spot_orb45"].get("prem_hard_stop") == 10.0     # 1 Dec (owner): 10 %, was 20 %

    # 2026-11-27+ C3 pool retires choppy t28_dur20 / churny t28_fill and unifies protected spot_orb45 + apex_edge
    ents27 = conductor.active_entries(pool, "2026-11-27")
    assert {e["book"] for e in ents27} == {"spot_orb45", "apex_edge"}

    # Normal session (>= 1 DTE) admits spot_orb45 morning breakout & exempts ORB cross-open low er60
    assert conductor.regime_admit(
        "2026-11-27", {"book": "spot_orb45"},
        {"expiry": "2026-12-03", "time_in": "10:18:20", "weather_trig": {"er60": 0.0015, "vwap_z": 1.88}},
    ) is None
    assert conductor.regime_admit("2026-11-27", {"book": "apex_edge"}, {"expiry": "2026-12-03"}) is None
    assert conductor.regime_admit("2026-11-27", {"book": "t28_dur20"}, {"expiry": "2026-12-03"}) is not None
    assert conductor.regime_admit("2026-11-27", {"book": "t28_fill"}, {"expiry": "2026-12-03"}) is not None

    # C3 loss-reduction guards:
    # 1. Afternoon ORB stale after 13:00 and extreme >3.5 sigma blowoff ORB vetoed
    from datetime import datetime
    t_am = datetime(2026, 11, 27, 10, 18, 0, tzinfo=config.IST).timestamp()
    t_pm = datetime(2026, 11, 27, 13, 6, 0, tzinfo=config.IST).timestamp()
    assert conductor.regime_admit(
        "2026-11-27", {"book": "spot_orb45"}, {"expiry": "2026-12-03"}, now_s=t_am,
    ) is None
    veto_pm = conductor.regime_admit(
        "2026-11-27", {"book": "spot_orb45"}, {"expiry": "2026-12-03"}, now_s=t_pm,
    )
    assert veto_pm is None  # Owner forbids time-of-day bans.
    veto_vz = conductor.regime_admit(
        "2026-11-27", {"book": "spot_orb45"},
        {"expiry": "2026-12-03", "weather_trig": {"vwap_z": 5.26}}, now_s=t_am,
    )
    assert veto_vz is not None and "ORB blowoff overextension" in veto_vz

    # 2. apex_edge falling-knife domino guard (dom_z < -1.50) & 15-min post-TARGET cooldown
    veto_knife = conductor.regime_admit(
        "2026-11-27", {"book": "apex_edge"},
        {"expiry": "2026-12-03", "signal_trig": {"z": -1.65}}, now_s=t_am,
    )
    assert veto_knife is not None and "falling knife" in veto_knife
    assert conductor.regime_admit(
        "2026-11-27", {"book": "apex_edge"},
        {"expiry": "2026-12-03", "signal_trig": {"z": -1.20}}, now_s=t_am,
    ) is None
    closed_tgt = [{"t_out": t_am - 400.0, "reason": "TARGET (premium +20.8 %)"}]
    veto_cd = conductor.regime_admit(
        "2026-11-27", {"book": "apex_edge"},
        {"expiry": "2026-12-03"}, closed=closed_tgt, now_s=t_am,
    )
    assert veto_cd is None  # No arbitrary pause after a winning trade.
    assert conductor.regime_admit(
        "2026-11-27", {"book": "apex_edge"},
        {"expiry": "2026-12-03"}, closed=closed_tgt, now_s=t_am + 600.0,
    ) is None
    assert conductor.regime_admit(
        "2026-11-27", {"book": "apex_edge"},
        {"expiry": "2026-12-03"}, closed=[{"t_out": t_am - 120.0, "reason": "STOP (premium -10.1 %)"}], now_s=t_am,
    ) is None

    # Verify spot_orb45 survives -16% dip and triggers 20% hard stop at -21% on real DayState + open_trade
    from apex.engine.daystate import DayState
    t_open = datetime(2026, 11, 27, 9, 15, 0, tzinfo=config.IST).timestamp()
    ds = DayState("2026-11-27", prior={"hi": 26100.0, "lo": 25700.0, "close": 25900.0})
    for k in range(config.OR_WINDOW_S + 5):
        ds.add(t_open + k, 25850.0 + (k % 50), 555 + k // 60)
    now_s = t_open + config.OR_WINDOW_S + 10
    opt = {"id": 5, "key": "NIFTY|OPT|2026-12-03|25900|CE", "strike": 25900.0, "rr": "CE",
           "expiry": "2026-12-03", "ltp": 200.0, "bid": 199.5, "ask": 200.5, "age": 0.1,
           "delta": 0.55, "iv": 14.0, "week": 0, "ltt": None}
    base_ctx = {
        "now_s": now_s,
        "now_dt": datetime.fromtimestamp(now_s, config.IST),
        "w0": "2026-12-03",
        "spot": 25902.0, "fut": 25952.0, "fut_ltp": 25952.0, "fut_mid": 25952.0,
        "spot_age": 0.2, "fut_age": 0.2, "spot_hi": 25902.0, "spot_lo": 25850.0,
        "blackout": {"on": False}, "advisors": {},
        "day_obj": ds, "day": dict(ds.view(), or_done=ds.or_done(now_s), t0=ds.t0),
        "domino": {"dir": 1, "z": 0.0, "r15": 0.0, "S_up": 0.0, "S_dn": 0.0, "sigma15": 5.0, "gap": 0.0},
        "episode": None, "regime": {},
        "by_id": {5: opt}, "by_key": {opt["key"]: opt},
    }
    b = paper.Book("spot_orb45", config.VARIANTS["spot_orb45"], "2026-11-27")
    ok, why = paper.evaluate_entry(b, base_ctx, [])
    assert ok, why
    paper.open_trade(b, base_ctx, dict(opt), why)
    q_wick = dict(opt, ltp=168.0, bid=168.0, ask=169.0, age=0.2)
    wick_ctx = dict(base_ctx, now_s=now_s + 20, now_dt=datetime.fromtimestamp(now_s + 20, config.IST),
                    spot=25895.0, fut=25945.0, fut_ltp=25945.0, fut_mid=25945.0,
                    by_id={5: q_wick}, by_key={opt["key"]: q_wick})
    assert paper.check_exit(b, wick_ctx) is None  # -16% wick does NOT stop out at 20% hard stop
    q_drop = dict(opt, ltp=158.0, bid=158.0, ask=159.0, age=0.2)
    held_ctx = dict(base_ctx, now_s=now_s + 30, now_dt=datetime.fromtimestamp(now_s + 30, config.IST),
                    spot=25890.0, fut=25940.0, fut_ltp=25940.0, fut_mid=25940.0,
                    by_id={5: q_drop}, by_key={opt["key"]: q_drop})
    res = paper.check_exit(b, held_ctx)
    if res is None:
        held_ctx["now_s"] += 0.5
        held_ctx["now_dt"] = datetime.fromtimestamp(held_ctx["now_s"], config.IST)
        res = paper.check_exit(b, held_ctx)
    assert res is not None and "hard stop -10 %" in str(res.get("reason") or "")     # 1 Dec: 10 %, was 20 %


def test_voice_non_council_pool_never_reports_off():
    import time
    from datetime import datetime
    v = voice.Voice()
    cb = paper.Book(conductor.BOOK, config.VARIANTS[conductor.BOOK], "2026-11-27")
    orb_b = paper.Book("spot_orb45", config.VARIANTS["spot_orb45"], "2026-11-27")
    edge_b = paper.Book("apex_edge", config.VARIANTS["apex_edge"], "2026-11-27")
    c_obj = types.SimpleNamespace(
        name=conductor.BOOK, day="2026-11-27", regime_mode=True,
        members=[{"book": "spot_orb45"}, {"book": "apex_edge"}], recent=[], reason="",
    )
    eng = types.SimpleNamespace(
        dte0=False, conductor=c_obj, _council_ad={},
        books={conductor.BOOK: cb, "spot_orb45": orb_b, "apex_edge": edge_b},
    )
    base_dt = datetime(2026, 11, 27, 10, 25, 0, tzinfo=config.IST)
    t0 = base_dt.timestamp()
    # 1. WAITING with _council_ad={}
    out_w = v.view(eng, {"now_s": t0, "now_dt": base_dt, "spot": 25900.0, "fut": 25950.0, "by_key": {}})
    assert out_w["mode"] == "WAITING"
    assert "not running" not in out_w["headline"] and "not running" not in (out_w.get("commentary") or "")
    # 2. ARMED via pullback >= 45%
    out_a = v.view(eng, {
        "now_s": t0 + 2, "now_dt": base_dt, "spot": 25870.0, "fut": 25920.0, "by_key": {},
        "pb": {"ok": True, "rng": 60.0, "d": 1, "hi": 25900.0, "lo": 25840.0},
    })
    assert out_a["mode"] == "ARMED"
    # 3. PENDING via ctl["owner"]
    cb.ctl["owner"] = {"book": "apex_edge", "time": "10:25:05", "why": "pullback zone"}
    out_p = v.view(eng, {"now_s": t0 + 4, "now_dt": base_dt, "spot": 25870.0, "fut": 25920.0, "by_key": {}})
    assert out_p["mode"] == "PENDING"
    # 4. HOLDING via cb.pos
    cb.ctl.pop("owner", None)
    key = "NIFTY|OPT|2026-12-03|25900|CE"
    cb.pos = {"key": key, "strike": 25900.0, "rr": "CE", "dir": 1, "entry": 200.0,
              "best_prem": 220.0, "peak_bid": 220.0, "lots": 5, "qty": 325, "t_in": t0, "time_in": "10:25:05"}
    out_h = v.view(eng, {
        "now_s": t0 + 6, "now_dt": base_dt, "spot": 25910.0, "fut": 25960.0,
        "by_key": {key: {"bid": 215.0, "ask": 216.0, "age": 0.2, "delta": 0.55}},
    })
    assert out_h["mode"] == "HOLDING"


def test_conviction_bounded_on_extreme_fut_ofi60():
    from apex.engine.trade_conviction import compute_trade_conviction
    for raw_ofi in (-30.27, -18.95, 0.0, 18.95, 30.27):
        res = compute_trade_conviction(
            ctx={
                "spot": 25900.0, "fut": 25950.0,
                "weather": {"er60": 0.25, "vwap_z": 1.2, "br30": 0.3},
                "edge": {"fut_ofi60": raw_ofi, "fut_imb5": 0.2, "iv_chg60": 0.0},
            },
            opt={"rr": "CE", "strike": 25900, "ltp": 180.0, "delta": 0.52, "iv": 14.0},
            book="apex_edge",
            reason="pullback entry",
        )
        assert res["p_10"] is res["p_20"] is res["p_30"] is None
        p10, p20, p30 = (res["heuristic_target_scores"][str(k)] for k in (10, 20, 30))
        assert 0.0 < p10 < 100.0
        assert 0.0 < p20 < 100.0
        assert 0.0 < p30 < 100.0
        assert p10 >= p20 >= p30
