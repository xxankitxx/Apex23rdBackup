"""
ApexOptions — configuration and the NSE calendar.

Everything tunable lives here. The four v1 trigger parameters are in TRIGGER;
the self-learning loop may switch the champion between pre-registered
VARIANTS, but never invents new numbers (see apex/engine/learning.py).
"""
import os
from datetime import date, datetime, timedelta, timezone

from .book_names import name as _book_name       # labels only

IST = timezone(timedelta(hours=5, minutes=30))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# APEX_DATA lets sim / replay runs keep their paper books and learning state
# apart from the live paper account (run_apex.py sets data/sim, data/replay).
DATA_DIR = os.environ.get("APEX_DATA") or os.path.join(ROOT, "data")
TICKS_DIR = os.path.join(ROOT, "data", "ticks")    # recorder output (always the main data dir)
RESEARCH_DIR = os.environ.get("APEX_RESEARCH") or os.path.join(ROOT, "data", "research")   # 10 Nov: durable research datasets and manifests (docs/38 item 10)
PAPER_DIR = os.path.join(DATA_DIR, "paper")        # paper books, trades csv
LEARN_DIR = os.path.join(DATA_DIR, "learning")     # self-learning state + reports
LOG_DIR = os.path.join(DATA_DIR, "logs")
SECRETS_DIR = os.path.join(ROOT, "secrets")        # the default Breeze profile is tracked in this checkout
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
INSTRUMENTS_JSON = os.path.join(DATA_DIR, "instruments.json")
TOKEN_CACHE_JSON = os.path.join(ROOT, "data", "token_cache.json")

for _d in (DATA_DIR, TICKS_DIR, PAPER_DIR, LEARN_DIR, LOG_DIR, SECRETS_DIR):
    os.makedirs(_d, exist_ok=True)

# ── mode ─────────────────────────────────────────────────────────────────────
PAPER_ONLY = True          # v1 never places a broker order. Owner decision 17 Oct 2026.
AUDIO = True               # speaker cues from the engine: champion entry / win / loss, day learned (apex/audio.py)
AUDIO_DRIVE = 3.5         # 6 Dec (owner: louder): soft-clip drive of every cue (1.6 before); higher = louder and harsher

# ── web ──────────────────────────────────────────────────────────────────────
HOST = "127.0.0.1"
PORT = int(os.environ.get("APEX_PORT") or 8780)   # MYTHOS uses 8765. run_apex.py --port N sets APEX_PORT, so several
                                                  # replays / sims can each show a dashboard at the same time

# ── shared memory names ──────────────────────────────────────────────────────
# a run on another port gets its own shared memory, so runs on different ports never collide
SHM_TABLE = "apex_table_v1" + ("" if PORT == 8780 else f"_p{PORT}")
SHM_STATE = "apex_state_v1" + ("" if PORT == 8780 else f"_p{PORT}")
MAX_ROWS = 512
STATE_BYTES = 2 * 1024 * 1024

# ── instrument ───────────────────────────────────────────────────────────────
NIFTY = "NIFTY"
STRIKE_STEP = 50
LOT_SIZE = 65              # verified NSE contract master Oct–Dec 2026; re-check on lot revisions
# NSE/FAOP/77189 (2 Nov 2026). Orders must also be whole lots.
FREEZE_QTY = (1800 // LOT_SIZE) * LOT_SIZE


def freeze_qty(day=None):
    """Largest lot-aligned NIFTY slice. Preserve the October study schedule."""
    if day is not None and "2026-10-05" <= str(day)[:10] < "2026-11-02":
        return (3510 // LOT_SIZE) * LOT_SIZE  # NSE/FAOP/76693
    return FREEZE_QTY


def slices(qty, day=None):
    return -(-qty // freeze_qty(day))


def all_in_lots(cash, price):
    """Whole lots using paise for exact tick-boundary arithmetic."""
    price_paise = round(price * 100)
    if price_paise <= 0:
        return 0
    # Ordinary prices are paise. Preserve higher precision if an adapter
    # supplies an average fill rather than a single tick.
    if abs(price * 100 - price_paise) > 1e-7:
        return int(cash / (price * LOT_SIZE))
    return int(round(cash * 100) // (price_paise * LOT_SIZE))


WEEKLY_BAND = 12           # subscribe weekly ATM ± 12 strikes (both rights)
NEXTWEEK_BAND = 4          # next-week ATM ± 4 strikes
HERO_BAND = 2              # ATM ± 2 = the ten hero contracts (depth)
RECENTER_STRIKES = 4       # extend the bands when spot drifts this far (keeps next-week ±4 usable)
# D-109 (owner, 19 Oct 13:14 — anti-churn, every book; trigger numbers and the 12-pt stop unchanged):
FUT_PRICE_IS_MID = True    # D-110: the engine's Nifty-futures price IS the bid/ask mid (impulse, sigma, episode, guard, exits, trace)
FUT_EXIT_ON_MID = True     # D-109: exits on the mid (redundant under D-110; kept for the replay of pre-D-110 days)
FUT_MID_MAX_SPREAD = 30.0  #   (a wider or one-sided futures quote falls back to the last print)
THESIS_VOID_HOLD_S = 5.0   # "heavyweights flipped against us" must hold this long before it exits
REENTRY_COOLDOWN_S = 60.0  # no new entry in a book for this long after its last exit
MIN_IMPULSE_PTS = 15.0     # the 15-s futures move must also be at least this many points (z alone can be 10 pts in a dead market)
# D-112: standing gates for every non-control book (the learning loop's gates add to these)
BASE_GATES = ("regime",)   # no entry while the regime is WARMING / UNCERTAIN / RANGE / COMPRESSION / EXHAUSTION or the other way
REGIME_BLOCK = ("WARMING", "UNCERTAIN", "RANGE", "COMPRESSION", "EXHAUSTION")   # D-112: states that block entries
# D-113: daily brake per book (control books exempt)
# D-123 (owner, 19 Oct 22:04): the daily brake below was NEVER an owner requirement — D-113 was my proposal in the
# plan, D-117 the council's. All of it is OFF by default (0 / None = no rule). The owner sets a number to turn one on.
DAILY_LOSS_STOP_PCT = 0.0  # OFF. e.g. 15.0 = no new entries once the book is down 15 % on the day
LOSS_STREAK_N = 0          # OFF. e.g. 3 = after 3 consecutive losses ...
LOSS_STREAK_PAUSE_S = 0    # ... pause this long (0 = the rest of the day). Does nothing while LOSS_STREAK_N is 0
MAX_ENTRIES_PER_DAY = 0    # OFF. e.g. 6 = at most 6 entries per book per day
EXPIRY_ENTRY_END = None    # OFF. e.g. (11, 30) = on expiry day no new entries after 11:30
WARM_SAVE_S = 30          # D-120: engine warm state saved this often (live) ...
WARM_MAX_AGE_S = 1800     # ... and restored on a same-day restart if younger than this
KILL_FILE = os.path.join(DATA_DIR, "KILL")   # D-117: create this file to stop new entries in every book
# D-114: the trend variant
TREND_MIN_PTS = 20.0       # the 30-min futures move must be at least this, in the impulse's direction
HERO_FROZEN_S = 120        # D-103: a hero contract with no trade for this long is shown FROZEN
FEED_SYNC_DISPATCH = True  # D-106: websocket messages handled in the read loop (no thread per message)
REPLAY_LOCKSTEP = True     # D-105: replays step the engine once per REPLAY_STEP_S of recorded time
REPLAY_STEP_S = 0.1        #        (live samples every 100 ms); results no longer depend on --speed or CPU load
# T02 (council 5): `run_apex.py replay --fast` — feed and engine in ONE process (apex/replay_fast.py), the same
# lock-step boundaries, no shared-memory hand-shake; the engine skips work that no decision reads: the ≤1/s
# restart-safety book saves (C-11; a replay is never restarted) and fsync. Books, trades, decisions identical.
REPLAY_FAST = os.environ.get("APEX_FAST", "") == "1"
RECENTER_HOLD_S = 30       # D-104: ... and has stayed there this long, in market hours only

# ── session clock (IST) ──────────────────────────────────────────────────────
MARKET_OPEN = (9, 15)
# D-094: NSE equity derivatives traded until 15:40 from 3 Aug 2026 (the Closing Auction Session launch), and the cash
# market ended continuous trading at 15:15 for CAS stocks (every heavyweight).
# 7 Dec 2026, the revised framework (SEBI circular of 15 Oct 2026, NSE circulars of 6 Nov 2026):
#   * cash continuous trading runs to 15:30 for every stock; the auction is 15:30-15:40 (15:30-15:31 reference price
#     and transition, orders 15:31-15:40 with a random close 15:38-15:40), matching 15:40-15:45, post-close 15:50-16:00;
#   * index and stock derivatives trade to 15:45, EXCEPT index contracts on their own expiry day, which stop at 15:30;
#   * expiring contracts settle on the 15:00-15:30 VWAP of the constituents, not on the auction price.
# The constants below are the clock in force now; session_clock(day) gives the clock of any day, so a tape or a trade
# from before 7 Dec is still read on the clock it traded under.
CAS_V2_FROM = date(2026, 12, 7)
MARKET_CLOSE = (15, 45)
EXPIRY_CLOSE = (15, 30)    # an index contract on its own expiry day stops here (was MARKET_CLOSE before 7 Dec)
# Real daytime observations and reserved F&O storage have different lengths.
def _session_minutes(end):
    return (end[0]-MARKET_OPEN[0])*60 + end[1]-MARKET_OPEN[1]


CONTINUOUS_MINUTES = _session_minutes(EXPIRY_CLOSE)
FO_BAR_CAPACITY = _session_minutes(MARKET_CLOSE)

SUPPRESS_UNTIL = (9, 25)   # overnight repricing: synchrony meaningless (G1)
# 7 Nov 2026 (owner): back to the production clock. The 19 Oct Closing Auction Session test (entries
# to 15:29, flatten 15:35) is over; set (15, 29) / (15, 35) and CAS_TEST = True to run it again.
# 6 Dec 2026 (owner): from 7 Dec the stocks trade to 15:30, so entries run to 15:30 and the flatten is 15:40 (the
# derivatives close is 15:45). Sessions before 7 Dec keep 15:15 / 15:25: last_entry(day) / flatten_at(day).
LAST_ENTRY = (15, 30)
FLATTEN_AT = (15, 40)
EXPIRY_FLATTEN = (15, 25)  # a position in a contract on its own expiry day is out by here: it stops trading at 15:30
CAS_TEST = False           # True exactly when LAST_ENTRY reaches into the closing auction (validated below)
# Cash-market Closing Auction Session phases (NSE, CAS stocks — the whole heavyweight basket).
CAS_START = (15, 30)       # 15:30-15:31 reference price (VWAP 15:15-15:30) and transition; orders 15:31-15:40
CAS_MATCH = (15, 40)       # order entry closes (randomly 15:38-15:40); 15:40-15:45 matching
CAS_END = (15, 45)         # 15:45-15:50 transition to the post-close session
_CLOCK_V1 = {"last_entry": (15, 15), "flatten": (15, 25), "close": (15, 40), "expiry_close": (15, 40), "cas_start": (15, 15), "cas_match": (15, 30), "cas_end": (15, 35)}


def session_clock(day=None) -> dict:
    """The exchange clock of a session day: close (derivatives), expiry_close (an index contract on its expiry day),
    cas_start (cash continuous trading ends), cas_match, cas_end. Before 7 Dec 2026 the first auction framework."""
    if isinstance(day, str):
        try:
            day = date.fromisoformat(day[:10])
        except ValueError:
            day = None                           # not a date: the clock in force now
    if isinstance(day, datetime):
        day = day.date()
    if day is not None and day < CAS_V2_FROM:
        return dict(_CLOCK_V1)
    return {"last_entry": LAST_ENTRY, "flatten": FLATTEN_AT, "close": MARKET_CLOSE, "expiry_close": EXPIRY_CLOSE, "cas_start": CAS_START, "cas_match": CAS_MATCH,
            "cas_end": CAS_END}


ZERO_DTE_FLATTEN = (15, 0) # 0DTE flat by 15:00 unless delta >= 0.9 (I-7)
ZERO_DTE_NO_ENTRY = (14, 45)
ZERO_DTE_NEXTWEEK_FROM = (13, 0)
# Owner, 19 Oct 13:06 (D-108): on expiry day trade the EXPIRING weekly, never next week's / the monthly.
# Entries stop at ZERO_DTE_NO_ENTRY (14:45) and positions are flat by ZERO_DTE_FLATTEN (15:00).
# (D-021 had "after 13:00 prefer next week"; set True to bring that back.)
ZERO_DTE_USE_NEXTWEEK = False

# ── paper capital ────────────────────────────────────────────────────────────
START_CAPITAL = 100_000.0  # fresh every trading day [OWNER]
# Owner 17 Oct: paper trading — slippage and charges ignored. Fills at LTP, gross P&L.
# Bid/ask at fill are still recorded so a net view can be computed later.
FILL_AT = "ltp"
# 23 Dec 2026 (owner: "Start Phase 0", docs/179 F-01 and F-18). From this session a Conductor ACCOUNT (the live one and
# every shadow and comparison account) books its own whole quantity at order-book prices, less charges, and its capital
# compounds on that (apex/engine/truefill.py). The source books keep the 17 Oct rule above: their signals, stops and
# exits are unchanged. Earlier sessions replay as they were recorded.
TRUE_FILLS_FROM = "2026-12-23"
# D-126 (council 5 T01, confirmed by the lead on the 19 Oct tape): a fill is priced on the FIRST print of the option that
# arrives AFTER the trigger, never on the print that was already on the screen when spot moved (that print predates the
# move: it made the paper buy too cheap and the paper sell too dear — 19 Oct read ₹4.69 L this way and ₹1.79 L honestly).
# Still LTP (owner), only the timing changes. An entry waits at most ENTRY_FILL_MAX_S for a print, then lapses.
FILL_NEXT_PRINT = True
ENTRY_FILL_MAX_S = 3.0
# 15 Nov (owner: "Yes, change it"; docs/64 section 6.6): the 3 s above is the time the OPTION has to print, not the time
# the ENGINE has to look. On 9 Nov the engine's own step took 3 to 7 s, every look came after the window, and 36 entries
# were dropped although each option had printed within a second of its trigger. A look that comes late BECAUSE THE
# ENGINE'S OWN STEP WAS SLOW (a step gap of paper.ENGINE_STALL_S, 1 s, or more while the entry waited) now still fills
# when the option has printed since the trigger: at the price then on the screen, tagged late_entry, and only up to
# this many seconds after the trigger (the limit an exit already waits, EXIT_DEFER_MAX_S). With an engine that keeps
# up nothing changes: the entry lapses after ENTRY_FILL_MAX_S as before (16 Nov review, paper.try_fill_entry).
ENTRY_LATE_LOOK_MAX_S = 10.0
# 16 Nov (docs/65): the owner's standing rule, at the ACCOUNT. The live account buys at the money or in the money only.
# The c20 books choose such strikes themselves; from 17 Nov the pool also holds books of other families, some of which
# aim at |delta| 0.46 on normal days, so the account refuses any pool trigger whose option's |delta| at the trigger is
# known and below this line. Unknown delta: not refused (a missing measurement never costs a trade).
CONDUCTOR_MIN_DELTA = 0.52

# ── v1 trigger (D-033): four tunables ────────────────────────────────────────
TRIGGER = {
    "m_star": 2.0,     # futures 15-s impulse z-score threshold
    "s_star": 0.50,    # weighted basket synchrony threshold
    "L_star": 3.0,     # not-late: futures move since onset <= L* x sigma15
    "d_star": 12.0,    # stop distance in Nifty-futures points (also the trail width; 1R)
}
IV_RISE_CAP = 1.5      # vol points since onset (frozen, not tuned — G2/G7)
ONSET_Z = 1.0          # |z| at which an episode starts
EPISODE_END_Z = 0.5    # episode ends after |z| < this for EPISODE_END_SEC
EPISODE_END_SEC = 30.0
RECRUIT_Z = 1.0        # a stock counts toward synchrony at |z_i| >= this
ACTIVITY_MIN = 1.2     # ...and volume >= this x its own baseline (once warm)
SIGMA_HALF_LIFE_S = 20 * 60
SIGMA15_SEED = 4.0     # Nifty pts; used until the 20-min scale warms up
SIGMA15_FLOOR = 5.0    # D-111: sigma15 never below this (was 0.5): in the lunch lull it shrank to 3-5 pts and a
                       # 10-pt wiggle read z = 2 (17 of 19 afternoon entries on 19 Oct were +1..+10 pt "impulses")
WARMUP_S = 10 * 60

# Pre-registered variants for the self-learning loop (registered 17 Oct 2026).
# Every variant trades its own virtual paper book in parallel on the same data;
# the champion's book is the one shown as "the" paper account.
VARIANTS = {
    f"m{m}_s{s}": {"m_star": m, "s_star": s, "L_star": 3.0, "d_star": 12.0}
    for m in (1.5, 2.0, 2.5) for s in (0.4, 0.5, 0.6)
}
# Owner's purest domino idea (17 Oct): enter when the heavyweight BASKET implies a move the
# futures have not yet made — gap = basket-implied pts − futures pts ≥ gap_star, with synchrony.
VARIANTS["gap3_s0.4"] = {"m_star": 1.0, "s_star": 0.4, "L_star": 3.0, "d_star": 12.0, "gap_star": 3.0}
VARIANTS["gap5_s0.4"] = {"m_star": 1.0, "s_star": 0.4, "L_star": 3.0, "d_star": 12.0, "gap_star": 5.0}
# Fifth exit as a variant: leave when the sellers on the HELD contract refill (orders and
# quantity) while futures stall — "force on the contract you hold".
VARIANTS["m2.0_s0.5_bookexit"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "exit_book": True}
# Owner's straddle observation (17 Oct, evening): when the fixed-strike ATM straddle spikes above
# its theta decay, buy the leg that carries the spike (its delta is rising). One trade per spike,
# entered within SPIKE_ENTRY_MAX_AGE_S of the spike's start; the usual four exits apply.
VARIANTS["straddle_spike"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "spike": True}
# CONTROL books (D-065, external review F3/F6): pre-registered NULLS. They trade every session
# with the usual four exits but can NEVER become champion; the report compares the champion
# against each. If the champion cannot beat them, the trigger has not shown an edge.
#   futures_only     : the champion's trigger with the basket removed (s* = 0) -> does the basket add anything?
#   random_entry     : random times in the entry window, side from the futures 1-min move -> do entries beat chance?
#   premium_momentum : buy a straddle leg on its RAW 5-min rise (no theta path) -> does the theta model add anything?
VARIANTS["futures_only"] = {"m_star": 2.0, "s_star": 0.0, "L_star": 3.0, "d_star": 12.0, "s_exit": 0.5}  # s_exit: same THESIS-VOID exit as the champion
VARIANTS["random_entry"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "random": True}
VARIANTS["premium_momentum"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "momentum": True}
CONTROLS = ("futures_only", "random_entry", "premium_momentum")
# Owner decision O-1 (18 Oct 2026): the trigger keeps its nearest-strike ATM IV; this variant is the
# champion's trigger with the frozen 1.5-pt IV cap applied to IV interpolated at the forward between the
# two bracketing strikes (no jump when the nearest strike changes, no artificial rise on down-moves).
VARIANTS["m2.0_s0.5_ivinterp"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "iv_interp": True}
# D-100 (council of 19 Oct, 6 members independently): the per-stock volume test (each heavyweight's
# 15-s volume >= ACTIVITY_MIN x its own mean) is what keeps synchrony low on real data — at the 86
# impulse decisions of 19 Oct mean S was 0.40 without it and 0.16 with it (15-s volume is heavy-
# tailed: the mean sits 1.4-2.3x the median). The champion keeps it; this pre-registered book runs
# the champion's four frozen numbers with S measured without the volume test, so the data decides.
VARIANTS["m2.0_s0.5_novol"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "novol": True}
# D-114 (plan after 19 Oct): the champion's four numbers plus "only with the 30-min futures direction".
# 19 Oct afternoon: 9 of 9 counter-trend call buys lost; the 2 winners were puts with the drift.
VARIANTS["m2.0_s0.5_trend"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "trend": True}
# D-116 (council 4, 19 Oct evening): Nifty SPOT breakout of its previous 12-min range, 12-pt SPOT trail,
# one trade per swing; no regime gate, no cool-down, no 3-loss pause (the -15 % daily stop still applies).
# m28 proposed it; m30 red-teamed it: profitable on the full day in every +-20 % cell (N 10-14 min, D 10-14),
# still profitable from a 09:35 start and with the best 3 trades removed, beats 96-99 % of random-entry and
# random-direction runs; its afternoon edge is NOT proven (4/9 neighbours lose the PM). m_star..d_star are
# placeholders the shared code reads; this book's entry and exit use only spot_dc / spot_trail.
SPOT_DC_S = 720            # D-116 look-back of the spot range (12 min)
# D-127 (owner, 20 Oct 19:22: "the trailing has to be improved once a considerable profit is observed"; council 5 T01,
# 213 rules / 645 runs): once the option is LOCK_PCT over entry the lock arms; from then on the trade exits if the premium
# falls LOCK_TRAIL_PCT from its best. The 12-pt spot trail keeps running. 19 Oct (honest fills): +18-21 % on the day, every
# +-20 % neighbour (15-22 / 8-12) at least as good, no winner cut short, 3 PM trades changed, all improved. Tighter than
# ~8 % collapses into noise. OWNER NUMBERS to confirm. 0 = off. `spot_dc12_t12_nolock` runs beside as the old rule.
LOCK_PCT = 18.0
LOCK_TRAIL_PCT = 10.0
# D-131 (owner, 21 Oct 15:41: "it would take trades when the price has already run ... it would come out so soon in a cheap
# manner"; council 6, 10 members, 21 Oct tape + 19 Oct tape): the first-touch entry bought the first second of a break. On 21 Oct
# (6 DTE, a chop-down drift) 48 % of those entries never moved 8 pts and every entry paid about 2.3 premium points for buying
# right after the burst; the 12-pt exit itself did its job (give-back 3-6 %). RETEST entry (council-6 M06): a break is only
# ARMED at the level it broke; the book buys when spot has run RETEST_EXT_PTS beyond the level AND then comes back to within
# RETEST_TOL_PTS of it (the level held), cancels if the level is lost by RETEST_FAIL_PTS or after RETEST_WINDOW_S. The exit,
# the lock and the swing rule are untouched. Simulated on both tapes (LTP, lock on): 19 Oct +88k -> +173k (15 trades),
# 21 Oct -29k -> +22k (19 trades); beats random thinning of the old entries on both days; BUT: two days, 34 trades, the gain is
# morning-only and it skips ~half the trades incl. most clean runners. The old rule keeps running beside it as
# `spot_dc12_t12_first`. OWNER NUMBERS (5 / 2 / 3 / 300) to confirm. 0 = off (first touch, as before).
RETEST_EXT_PTS = 5.0
RETEST_TOL_PTS = 2.0
RETEST_FAIL_PTS = 3.0
RETEST_WINDOW_S = 300
# D-132 (council 6 M10): the vendor index feed freezes ~15:15 and prints garbage from 15:20 on every day seen (19 and 21 Oct:
# +501 pts, basis -486 against a normal -13..+39). Receipt time kept looking fresh, so the D-124 staleness nets never fired.
SPOT_BASIS_MAX = 80.0       # spot is INVALID when |future - spot - its 30-min median basis| exceeds this
SPOT_BASIS_REF = 20.0       # basis used until 60 valid seconds are held
SPOT_BASIS_SEED_S = 300.0   # 3 Dec: with fewer than 60 valid seconds, the reference is the median spread seen over this window ...
SPOT_BASIS_SEED_SPREAD = 30.0   # ... when its 10th-90th percentile spread is within this many points (steady, so not a wild print)
SPOT_FLAT_S = 20.0          # ... or when the spot value has not changed for this long while the future moved SPOT_FLAT_FUT_PTS
SPOT_FLAT_FUT_PTS = 6.0
_SPOT = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "lock_pct": LOCK_PCT, "lock_trail_pct": LOCK_TRAIL_PCT,
         "spot_dc": SPOT_DC_S, "spot_trail": 12.0, "swing": True, "cooldown_s": 0, "no_streak_pause": True,
         "no_trade_cap": True, "retest_ext": RETEST_EXT_PTS, "retest_tol": RETEST_TOL_PTS, "retest_fail": RETEST_FAIL_PTS,
         "retest_window_s": RETEST_WINDOW_S}
VARIANTS["spot_dc12_t12"] = dict(_SPOT, expiry_window_exempt=True)    # R2 + D-131 retest entry; its _1130 twin carries the cut
VARIANTS["spot_dc12_t12_first"] = dict(_SPOT, expiry_window_exempt=True, retest_ext=0.0, retest_tol=0.0, retest_fail=0.0,
                                       retest_window_s=0)             # D-131 twin: the old first-touch entry
VARIANTS["spot_dc12_t12_1130"] = dict(_SPOT, spot_expiry_end=(11, 30))   # m28 'R3': expiry day entries end 11:30
VARIANTS["spot_dc12_t12_nolock"] = dict(_SPOT, expiry_window_exempt=True, lock_pct=0.0, lock_trail_pct=0.0)   # D-127 twin: no lock
# D-134 (owner, 21 Oct 18:23: "way too many trades and not holding them ... the same mistake again and again ... it enters
# when the rally is already over"; council 7, 8 members, ideas from public code: smart-money-concepts structure/OTE
# retracement, Supertrend, chandelier/ATR exits, choppiness gates, option-chain lead): the PULLBACK book (member C06).
# An IMPULSE is a 45-min spot window whose high-low range is >= PB_MIN_RANGE; its direction is whichever extreme came last.
# Buy ONLY when spot has pulled back into 50-78 % of the impulse (and never went deeper than 80 %), once per impulse.
# Stop = the impulse origin; target = the impulse extreme + 1.0 x its size; the D-127 lock stays; entries end 14:45,
# flat 15:00. All-in lots, LTP, no brake, no cap: the trade count is small because impulses are few.
# Council simulator (both tapes, LTP / ask-bid): 19 Oct 5 trades +124k / +131k, 21 Oct 4 trades +59k / +56k; every
# number within +-20 % positive on both days; cliff only below a 30-min window. Honest: the entry is not better timed;
# the profit is the structural stop that holds through 30-75-pt bounces + one shot per impulse; 9 trades is anecdote.
PB_WINDOW_S = 2700
_PB = dict(_SPOT, expiry_window_exempt=True, swing=False, retest_ext=0.0, retest_tol=0.0, retest_fail=0.0, retest_window_s=0,
           entry_mode="pullback", pb_min_range=60.0, pb_zone_lo=0.50, pb_zone_hi=0.78, pb_zone_slack=0.02, pb_ext=1.0,
           pb_min_age_s=30, pb_entry_end=(14, 45), pb_flatten=(15, 0))
VARIANTS["spot_pb45"] = dict(_PB)
# D-137 (external reviews, 21 Oct: "dual mode by days-to-expiry"): shadow. Expiry day (0 DTE) trades the D-131 retest
# breakout with its 12-pt trail (19 Oct engine replay +131k vs the pullback's +79k); every other day trades the pullback.
# Chosen with ONE day of each kind (council 7 C08 warning). D-140: CHAMPION since 21 Oct (owner: "implement the best
# solution"). Engine replay: 19 Oct 17 trades +₹1,31,193; 21 Oct 4 trades +₹55,426 (pullback alone: +78,647 / +55,426).
VARIANTS["spot_dual"] = dict(_PB, dte0_retest=True, swing=True, retest_ext=RETEST_EXT_PTS, retest_tol=RETEST_TOL_PTS,
                             retest_fail=RETEST_FAIL_PTS, retest_window_s=RETEST_WINDOW_S)
# D-141 (owner, 22 Oct 16:02, after the champion lost -52,084 live on its first unseen day; council 9, 20 members, every
# rule judged leave-one-day-out on 19 / 21 / 22 Oct): the DAY STATE (apex/engine/daystate.py) — session extremes, RANGE
# MODE, opening range, prior-day levels.
RANGE_MIN_LEG_PTS = 100.0   # T04: range mode needs a day leg of at least this many spot points ...
RANGE_GIVEBACK = 0.618      # ... and spot having given back this fraction of it; off at the next new session extreme
OR_WINDOW_S = 2700          # T08: the opening range is 09:15 to 10:00
# Champion (D-141): spot_dual + range mode. The pullback half stops ENTERING while the day is in range mode (exits
# unchanged); the expiry-day retest half is exempt. Sim, all three days, LTP / ask-in-bid-out: 19 Oct +134.4k / +121.2k,
# 21 Oct +59.3k / +55.5k (the gate never fires on either trend day), 22 Oct +2.5k / +3.4k (was -29.2k / -40.9k; live
# -52.1k). The gate's own two numbers give the same result in 26 of 30 cells. Honest: on 22 Oct it makes the day FLAT,
# not profitable, and it cannot save an entry made before the trend's end is known (22 Oct 11:33 CE).
VARIANTS["spot_dual_rg"] = dict(VARIANTS["spot_dual"], range_gate=True)
# D-142: CHAMPION since 22 Oct. Engine replay (honest fills, all-in), the only book of the family positive on all three
# recorded days: 19 Oct +1,36,594 (18 trades), 21 Oct +36,312 (5), 22 Oct +1,199 (4) — live 22 Oct the old champion lost
# -52,084 (replay -53,046). Costs a trend day some profit (21 Oct: +36k vs +55k without booking). spot_dual_rg (range mode
# only: +1,31,193 / +55,426 / -14,878) and spot_dual (+1,31,193 / +55,426 / -53,046) keep running as shadows.
# Other shadows from council 9 (each positive on 3 of 3 held-out days at LTP in its team's test; NOT champions):
# T02/T10 — book at a level the trade cannot break: levels ahead are fixed at entry (prior-day H/L/C, day extremes, opening
# range, round 100s); when the best spot came within lvl_near of the next level without breaking it by more than lvl_brk and
# spot then gives back lvl_rej, BOOK. 22 Oct's live 7 trades: +19.6k instead of -52.1k; costs trend days (21 Oct -21k).
VARIANTS["spot_dual_lvl"] = dict(VARIANTS["spot_dual_rg"], lvl_book=True, lvl_near=5.0, lvl_rej=10.0, lvl_brk=5.0)
# T06 — the ChatGPT "premium-outcome lab": the 12-min first touch with a fixed +10 % / -10 % premium exit (no spot trail,
# no lock): 19 / 21 / 22 Oct +26k / +20k / +39k LTP, +29k / +18k / +24k ask-bid.
VARIANTS["spot_ft_prem10"] = dict(VARIANTS["spot_dc12_t12_first"], prem_tgt=10.0, prem_stop=10.0, lock_pct=0.0,
                                  lock_trail_pct=0.0)
# T08 — opening-range breakout (Crabel / OpenAlgo / Zarattini ORB, CPR-pivot booking; ideas only): range 09:15-10:00, first
# break -> buy; stop when spot crosses back through the opposite edge; book at the first classic level >= orb_gap beyond
# entry; lock on; one trade per direction; entries to 14:45, flat 15:00. +18.7k / +17.3k / +9.9k, one trade a day.
# 1 Dec (owner: "change the spot_orb45's stop from -20% to 10%"): the premium hard stop is 10 %, was 20 % since 27 Nov.
# Offline on the recorded trades (research/winners/orb_stop.py, docs/121 section 9): 9 losers are cut from about -20 %
# to about -10 %, and 7 trades that dipped past -10 % and then won become stops. The V4 account: +1,964.8 against
# +2,038.4 on 28 days, +612.4 against +690.8 on the 17 live days; one day (17 Nov) is more than the whole difference.
# The reach card is checked for a 20 % stop only, so it shows this book's card as a guide from now on.
VARIANTS["spot_orb45"] = dict(_PB, entry_mode="orb", orb_gap=15.0, prem_hard_stop=10.0)
# D-118 (council 4) shadow books beside the champion — evidence, not candidates yet:
VARIANTS["m2.0_s0.5_d20"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 20.0}          # m01/m25/m30: wider stop
VARIANTS["m2.0_s0.5_tvfast"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0,       # m02: thesis-void on S
                                "s_exit": 0.30, "tv_novol": True, "tv_hold_s": 1.0}               #   without the volume test
# D-121 (council 4, m14 'P1 vol switch'): shadow book. A 15-s move of >= imp_pts on the futures mid; if the
# futures moved >= range_follow pts high-to-low in the last 15 min, FOLLOW it, otherwise FADE it (buy the
# other side). Exit: bracket on the futures mid, +tp_pts / -sl_pts, or max_hold_s. 60-s cool-down.
# Harness on 19 Oct: FULL 55 trades ₹2.14L, AM ₹1.54L, PM ₹1.40L; profitable at thr 10 in 27/27 grid cells
# but LOSES at thr 8 and at 1-pt slippage -> FRAGILE. Runs as evidence only; no gates but the daily brake.
VARIANTS["fade_switch"] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0,
                           "fade_switch": True, "imp_pts": 10.0, "range_follow": 60.0,
                           "tp_pts": 12.0, "sl_pts": 12.0, "max_hold_s": 180, "cooldown_s": 60,
                           "no_streak_pause": True, "no_trade_cap": True, "expiry_window_exempt": True}
# ── 9 Nov: SECOND-GENERATION shadow books (docs/36 brief, docs/37; apex/engine/gen2.py) ──────────────────────────────
# Owner: "substantially different shadow books, rather than more variants of the existing books". Each book reads its
# own signal from gen2 (never another book's trigger): N01 absorption -> reversal / release, N02 transient-impact
# relaxation, N06 leadership transfer, and one matched control per mechanism (the same price confirmation alone, flow
# imbalance alone, plain 30-s mean reversion, breadth alone). Thresholds live in gen2.P, frozen 9 Nov BEFORE any
# evaluation. Shadow only: none is in the Conductor pool, none can be champion. tp/sl/max_hold here are the fallback
# bracket after a restart (the signal carries its own).
GEN2_BOOKS = {"n01_absorb": "n01_rev", "n01_release": "n01_rel", "n01_ctl_price": "ctl_price", "n01_ctl_flow": "ctl_flow",
              "n02_relax": "n02_relax", "n02_ctl_mr": "ctl_mr", "n06_lead": "n06_lead", "n06_ctl_breadth": "ctl_breadth",
              "n01_ctl_price_ind": "ctl_price_ind"}     # 10 Nov (docs/38 O6): price only, outside the flow model gate
for _n, _g in GEN2_BOOKS.items():
    VARIANTS[_n] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "gen": _g,
                    "tp_pts": 12.0, "sl_pts": 10.0, "max_hold_s": 300, "cooldown_s": 60,
                    "no_streak_pause": True, "no_trade_cap": True, "expiry_window_exempt": True}
# ── 10 Nov: THIRD batch of shadow books (docs/38 section 7, docs/39; apex/engine/gen3.py) ───────────────────────────
# S01 cash-futures transmission with its two controls (cash basket alone, stock-futures basket alone) and S03 breadth
# recruitment (a redesign of N06; its control is the frozen n06_ctl_breadth). Thresholds live in gen3.P, frozen 10 Nov
# from the signal side only. Shadow only: none is in the Conductor pool, none can be champion.
GEN3_BOOKS = {"s01_transmit": "s01_trans", "s01_ctl_cash": "s01_ctl_cash", "s01_ctl_sfut": "s01_ctl_sfut",
              "s03_recruit": "s03_recruit"}
for _n, _g in GEN3_BOOKS.items():
    VARIANTS[_n] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "gen": _g,
                    "tp_pts": 12.0, "sl_pts": 10.0, "max_hold_s": 300 if _g == "s03_recruit" else 120, "cooldown_s": 60,
                    "no_streak_pause": True, "no_trade_cap": True, "expiry_window_exempt": True}
# ── 10 Nov (docs/40 section 7, docs/41): prediction-driven shadow books (apex/engine/pred.py, apex/predict) ─────────
# p02_clock enters on the forecast edge of a frozen artefact; p02_ctl_mom is its momentum control on the same sampler
# and the same exit; p05_adaptive uses the edge after the matured-only intraday calibrator. Exit: +5 % / -5 % of the
# entry premium, 300 s, or the forecast edge of the held contract falling to the artefact's exit line.
# Shadow only: none is in the Conductor pool, none can be champion. The artefact was fitted on all 15 recorded
# sessions, so those sessions are discovery material for these books.
PRED_BOOKS = {"p02_clock": "p02_clock", "p02_top1": "p02_top1", "p02_ctl_mom": "p02_ctl_mom", "p05_adaptive": "p05_adaptive"}
for _n, _g in PRED_BOOKS.items():
    VARIANTS[_n] = {"m_star": 2.0, "s_star": 0.5, "L_star": 3.0, "d_star": 12.0, "gen": _g,
                    "tp_pts": 1e9, "sl_pts": 1e9, "max_hold_s": 300, "cooldown_s": 60,
                    "no_streak_pause": True, "no_trade_cap": True, "expiry_window_exempt": True}
PREDICT_MODEL = os.path.join(ROOT, "apex", "predict", "model_v2.json")   # frozen artefact; no fitting at run time
PREDICT_RANGES = os.path.join(ROOT, "apex", "predict", "ranges_v2.json")  # frozen premium-range artefact (a record only)
# 11 Nov (docs/46 finding 4): which artefact the engine's forecaster loads. "chronological": the newest artefact of
# apex/predict/registry.json fitted on EARLIER sessions only (validated); none -> the forecaster is silent that
# session. "discovery": the fixed file PREDICT_MODEL whatever it has seen (experiments; labelled in_sample).
PREDICT_MODE = os.environ.get("APEX_PREDICT_MODE") or "chronological"
RANDOM_ENTRIES_PER_DAY = 6.0     # Poisson mean; ~ the expected champion rate (re-check after 10 sessions)
# ── 27 Oct: BUYER EDGE (docs/18_BUYER_EDGE.md) ───────────────────────────────────────────────────────────────────────
# Six live sessions (19-27 Oct, 106 trades) showed: (1) the entries have NO directional edge — option mid-to-mid moves
# summed to ~0 over all 106 trades; (2) the 12-pt spot trail exits inside the option's own noise (median 30-min
# excursion +-13 % of premium), so winners were cut at +5-7 % and losers ran to the trail; (3) the losing days were
# the days the option was dear against Nifty's own movement (27 Oct: ATM IV 28-36 % vs realised 8-12 %).
# Three changes, each from options theory first and then checked leave-one-day-out on the 104 recorded entries:
#   gt_min      buy only when 0.5 x gamma x realised variance/min >= gt_min x |theta/min| (theta is the rent for gamma)
#   bracket     premium stop -prem_stop %, target +prem_tgt %, out after max_hold_s (no spot trail, no lock, no level book)
#   day stop    stop entries at -day_stop_pct % on the day (shadow books only). Sizing is always all-in (owner's rule).
# Same 104 entries: actual exits -0.6 %/trade, 1 green day of 6; gate + bracket +3.5 %/trade, 5 green of 6, worst
# leave-one-day-out +3.0 %. IN-SAMPLE, 6 DAYS: a hypothesis to confirm on unseen sessions, not a proven edge.
EDGE_GT_MIN = 0.5
EDGE_STOP_PCT = 10.0
EDGE_TGT_PCT = 20.0
EDGE_MAX_HOLD_S = 1800
EDGE_DAY_STOP_PCT = 20.0     # no new entries once the book is down this much on the day
_EDGE_EXIT = dict(prem_stop=EDGE_STOP_PCT, prem_tgt=EDGE_TGT_PCT, max_hold_s=EDGE_MAX_HOLD_S, lock_pct=0.0,
                  lock_trail_pct=0.0, lvl_book=False)
_EDGE_RISK = dict(day_stop_pct=EDGE_DAY_STOP_PCT)
VARIANTS["apex_edge"] = dict(VARIANTS["spot_dual_lvl"], gt_min=EDGE_GT_MIN, **_EDGE_EXIT, **_EDGE_RISK)
VARIANTS["apex_edge"]["day_stop_pct"] = 0.0  # 28 Nov owner: no loss-based halt in the active source book.
# 1 Dec (docs/119 4a, docs/120): the account's entry refusals that are switched off, and from which session day.
# Names as in conductor.regime_admit: "vwap" (extreme adverse VWAP dispersion), "blowoff" (opening-range blow-off),
# "knife" (falling knife). To put both back: REGIME_VETO_OFF = ().
REGIME_VETO_OFF = ("vwap", "blowoff")
REGIME_VETO_OFF_FROM = "2026-12-01"
# 1 Dec night (owner: "Apply it live"): after the leader's losing trade the account skips the leader's next entry on
# the same side (conductor.regime_admit). The session day it starts; "9999-12-31" switches it off.
REGIME_SAME_SIDE_FROM = "2026-12-02"
# 2 Dec evening (owner: "Yes, add it"): noise_brk is the account's fourth book from this day (conductor.v4_books).
# Off: "9999-12-31".
REGIME_NOISE_FROM = "2026-12-03"
# 15 Dec evening (owner: "Add conductor_summit as my live account. Move all the others to shadow accounts"; docs/146):
# from this session day the live account ("conductor") trades as conductor_summit (apex/engine/summit.py): the four
# books + the filler spot_pb45, the account's own admission, fourteen more rules. The account as it was until 15 Dec
# runs on as the shadow conductor_four; conductor_alpha (docs/142) is a shadow too.
# Off: "9999-12-31" (the live account is conductor_four's twin again from the next start).
# APEX_SUMMIT_FROM lets a replay of an older tape run the summit account as its live account.
SUMMIT_FROM = os.environ.get("APEX_SUMMIT_FROM") or "2026-12-16"
# 16 Dec, 13:40 (owner: "Switch it off"): rules of the LIVE summit account that are off, each from its session day.
# iv_line (the Leader refused when its option's volatility is under 15.0): on the first live day volatility sat near
# 13.4 all session, so the rule kept the Leader out of the account entirely; it refused a +17.4 % and a -6.5 % trade.
# Earlier days, the study (research/summit16dec/parity.py) and conductor_alpha keep the rule: they are records.
# 17 Dec: dated 17 Dec, not 16 Dec. On 16 Dec the rule was live until 13:40 and refused both Leader signals of the
# day; none came after 13:40. Dated the 16th, an offline twin of that day takes the 12:01 put and no longer matches
# the live book. Names must be rules of the account (summit.SUMMIT_RULES or "late_take"): the day's first log warns.
SUMMIT_RULES_OFF = {"iv_line": "2026-12-17"}
# 17 Dec evening (owner: "Don't add the volatility rule at all. Make that conductor live which has the least number of
# loss trades and least number of losing days but maximum profits"; docs/147, research/rest17dec/pick.py): of 150
# accounts without the volatility rule on 40 taped days, the pick is the live account plus two things, from 18 Dec:
#  1. rest_brk: the Breakout book gives the account no trade for 60 minutes after the account lost in a Breakout trade.
#  2. the level-rejection check (no re-entry on a side within 5 index points of a losing trade's level for 45 min)
#     works for every book except the Leader, as every study assumed; until 17 Dec it reached only the Opening range.
# Taped days, hindsight: 62 lost of 215 (was 64 of 219), 34 days up / 6 down (same), worst day -22 % (was -37 %),
# sum of day results +3581 % (was +3666 %). The owner means to leave it unchanged for 15-20 sessions.
# Off: date either one "9999-12-31". The account as it traded on 17 Dec runs on as the shadow conductor_s17.
SUMMIT_RULES_ON = {"rest_brk": "2026-12-18"}
SUMMIT_LEVEL_ALL_FROM = "2026-12-18"
# shadows that separate the three effects (all-in, like the books they are compared with):
VARIANTS["edge_gate_only"] = dict(VARIANTS["spot_dual_lvl"], gt_min=EDGE_GT_MIN)
VARIANTS["edge_bracket_only"] = dict(VARIANTS["spot_dual_lvl"], **_EDGE_EXIT)
VARIANTS["edge_breakout"] = dict(VARIANTS["spot_dc12_t12"], gt_min=EDGE_GT_MIN, **_EDGE_EXIT, **_EDGE_RISK)
# 27 Oct evening (owner: "you are giving away way too much from the peak"): a hard premium stop and a gain trail on
# the 30-s average premium, on top of edge_gate_only's exits. Tested on the replay's 55 real entries walked over the
# recorded option prices (~900 rules): tight trails on raw prints LOST (+103 % vs +303 % summed: they cut the +70 %
# runners on noise); a -10 % hard stop gave +323 % (22 Oct turns green); + this trail +331 %. Time exits lost.
GT_HARD_STOP = 10.0
GT_ARM_PCT, GT_KEEP, GT_SMOOTH_S = 20.0, 0.8, 30.0
VARIANTS["edge_gate_trail"] = dict(VARIANTS["edge_gate_only"], prem_hard_stop=GT_HARD_STOP, gt_arm_pct=GT_ARM_PCT,
                                   gt_keep=GT_KEEP, gt_smooth_s=GT_SMOOTH_S)
VARIANTS["lvl_trail"] = dict(VARIANTS["spot_dual_lvl"], prem_hard_stop=GT_HARD_STOP, gt_arm_pct=GT_ARM_PCT,
                             gt_keep=GT_KEEP, gt_smooth_s=GT_SMOOTH_S)      # the same exits without the gate
# 27 Oct night (owner): no entry gate; re-enter after a trailing exit only cheaper (or one strike further OTM), and only
# on a stronger trigger within 10 min; on expiry day hold at most 10 min (recorded prices: +5 k over the two expiries).
VARIANTS["lvl_trail_re"] = dict(VARIANTS["lvl_trail"], reentry=True, reentry_fast_s=600, reentry_cheap_s=1800,
                                dte0_max_hold_s=600, reentry_stop=True)
# reentry_stop (28 Oct): the stronger-trigger rule also for 10 min after a STOP (no price rule). Replay 20261027-221837:
# the only same-direction re-entry within 10 min of a stop had the stronger trigger (19 Oct 12:08, +28 %), so the six
# days are unchanged; the rule after ANY exit (lvl_trail_rx) blocked two winners after profit bookings (-17 k).
# 27 Oct night (owner): the stronger-trigger rule after ANY exit, not only a trailing one; and a breakeven guard:
# 26 Oct lost two trades that had been +14-15 % to the -10 % stop. Twins isolate each change.
VARIANTS["lvl_trail_rx"] = dict(VARIANTS["lvl_trail_re"], reentry_any=True)
VARIANTS["lvl_trail_rx_c10"] = dict(VARIANTS["lvl_trail_rx"], reentry_cheap_s=600)      # cheaper rule for 10 min only
VARIANTS["lvl_trail_rx_be"] = dict(VARIANTS["lvl_trail_rx"], be_arm_pct=8.0, be_floor_pct=2.0)
VARIANTS["lvl_trail_be"] = dict(VARIANTS["lvl_trail"], be_arm_pct=8.0, be_floor_pct=2.0)
# 28 Oct (owner: "do whatever it takes to make every day more profitable"): lvl_trail_re, the only book green on all six
# replayed days 19-27 Oct (+3.87 L; lvl_trail +3.71 L 5/6; spot_dual_lvl +3.48 L 4/6; edge_gate_trail +2.41 L).
# 28 Oct evening (15-member review, scratchpad team/NN/verdict.md): one test book per surviving idea, and combinations.
_T28 = VARIANTS["lvl_trail_re"]
VARIANTS["t28_d46"] = dict(_T28, delta_target=0.46)                 # 04: strike |delta| ~0.46 on non-expiry days
VARIANTS["t28_gap"] = dict(_T28, pb_gap_block_s=120)                # 01: no pullback measured across a data gap
VARIANTS["t28_dur20"] = dict(_T28, pb_min_impulse_s=1200)           # 05: impulse must take >= 20 min
VARIANTS["t28_ts"] = dict(_T28, ts_min_s=240, ts_prog_pct=2.0)      # 06: out at 4 min if never +2 %
VARIANTS["t28_fill"] = dict(_T28, rt_fill=True, fill_tgt=10.0, fill_stop=7.0,
                            be_early_arm_pct=4.5, be_early_floor_pct=0.5,
                            be_arm_pct=8.0, be_floor_pct=2.0, stall_time_s=120, stall_lock_pct=0.55)   # 15: retest filler +10/-7; sweet-spot trail
VARIANTS["t28_core"] = dict(VARIANTS["t28_core"], rt_fill=True, fill_tgt=10.0, fill_stop=7.0) if "t28_core" in locals() else dict(_T28, delta_target=0.46, pb_gap_block_s=120, pb_min_impulse_s=1200)
VARIANTS["t28_core_fill"] = dict(VARIANTS["t28_core"], rt_fill=True, fill_tgt=10.0, fill_stop=7.0)
VARIANTS["t28_all"] = dict(VARIANTS["t28_core_fill"], ts_min_s=240, ts_prog_pct=2.0)
VARIANTS["t28_d46_fill"] = dict(_T28, delta_target=0.46, rt_fill=True, fill_tgt=10.0, fill_stop=7.0)
VARIANTS["t28_gap_ts"] = dict(_T28, pb_gap_block_s=120, ts_min_s=240, ts_prog_pct=2.0)   # owner 28 Oct: gap + time stop
# 28 Oct night, round 2 (owner's burst / order-flow / OI / greeks ideas; scratchpad team/R2_NN/verdict.md). Shadows only:
_G = dict(_T28, pb_gap_block_s=120)                                  # = t28_gap
VARIANTS["t28_ivfall"] = dict(_G, iv_fall_rel15=-2.0)               # R2-03: skip if the contract's IV fell >= 2 % in 15 min
VARIANTS["t28_bidpile"] = dict(_G, skip_bid_pile=True, bid_pile_lookback_s=30, bid_pile_max=0.007)   # R2-06: late chase
VARIANTS["t28_st20"] = dict(_G, spot_trail=20.0)                    # R2-05: wider spot trail (expiry-day retest trades)
# 29 Oct night, round 3 (owner: keep the champion's entries, buy only when a little cheap and not about to break down;
# no scoring). Two hard checks survived (scratchpad team/R3_NN/verdict.md):
VARIANTS["t28_nohigh"] = dict(_G, entry_hi5_veto_pct=2.0)           # R3-01: pullback didn't cheapen the option
VARIANTS["t28_req"] = dict(_G, req_move_veto=True, req_move_k=1.0)  # R3-03 / PCE 11.3: +10 % needs > 15-min range
VARIANTS["t28_cheap"] = dict(_G, entry_hi5_veto_pct=2.0, req_move_veto=True, req_move_k=1.0)   # both
# R4-01 (owner's CHEAPNESS spec A7 + A10.2): on expiry day buy the eligible strike (ATM .. 2 ITM, |delta| >= 0.52)
# whose premium lags the forward's move of the last 60 s most. A chooser, never a ban.
VARIANTS["t28_cheapK"] = dict(_G, cheap_strike="lag", cheap_anchor_s=60, cheap_dte0_only=True)
# 29 Oct midday (owner: "add the three shadow books ... champion unchanged"). Shadows only, for live evidence:
# t28_fwd   the champion's rules on the put-call-parity forward of the nearest weekly instead of Nifty spot (19 Oct
#           study: R^2 for option moves -- future 0.45, spot 0.66, parity forward 0.94). The forward is shifted by its
#           30-min median gap to spot so the spot-unit levels (prior day, round 100s) stay valid.
# t28_mh15  the champion + out after 15 min (owner: "big moves last 10-15 minutes"; R2-05: -Rs 1.42 L on 7 days)
# t28_tt8   the champion + a tight trail: arms at +8 % (30-s average), keeps 70 % of the best gain (R2-05: tighter trails lost)
VARIANTS["t28_fwd"] = dict(_G, spot_src="fwd", be_early_arm_pct=4.5, be_early_floor_pct=0.5, be_arm_pct=8.0, be_floor_pct=2.0, stall_time_s=120, stall_lock_pct=0.55)
VARIANTS["t28_mh15"] = dict(_G, max_hold_s=900)
VARIANTS["t28_tt8"] = dict(_G, gt_arm_pct=8.0, gt_keep=0.7)
# 29 Oct (owner: "Yes, promote t28_cheap to champion"): t28_gap + the two entry checks (not at the 5-min high on
# pullback/retest entries; the +10 % move must fit the 15-min spot range). Replay batch 20261029-0109*, real fills:
# +Rs 4.59 L vs t28_gap +3.73 L over 7 days, no day worse (19 Oct +47k, 27 Oct +21k, 28 Oct +18k), 55 trades vs 62.
# 28 Oct evening (owner: "Promote t28_gap to champion"): the only book >= lvl_trail_re on all 7 replayed days at real
# fills (+Rs 34k: 23 Oct +26k, 28 Oct +8k, the rest identical).
# 29 Oct 11:40 (owner: "Switch the champion back to t28_gap now and keep t28_cheap running as a shadow book"):
# live, t28_cheap skipped both of the day's signals (10:58 CE, 11:14 PE) on the required-move check by ~3 pts each.
# 30 Oct (D-145): council strategy books — the exact class tested in the kit, run by apex/engine/council.Adapter
VARIANTS["c20_8x"] = dict(_G, council="c20_8x")      # c20_08 + round-8 autopsy (docs/19_C20_8X_STRATEGY_SPEC.md)
VARIANTS["c20_9x"] = dict(_G, council="c20_9x")      # c20_8x + round-9 fixes and gains (docs/20_C20_9X_STRATEGY_SPEC.md)
VARIANTS["c20_9t"] = dict(_G, council="c20_9t")      # 31 Oct (owner): c20_9x + rent trail; shadow only (1 Nov: 8-day replay +3.89 L vs c20_9x +9.30 L)
VARIANTS["c20_9v"] = dict(_G, council="c20_9v")      # 1 Nov (owner): C9 council V2 = c20_9x + LVL_BOOK + PGB on normal days; shadow (D-148)
VARIANTS["c20_9e"] = dict(_G, council="c20_9e")      # 3 Nov (owner): c20_9x + expiry give-back trail (arm +5 pts, give 6 pts); shadow (docs/21 §4)
VARIANTS["c20_9h"] = dict(_G, council="c20_9h")      # 3 Nov: c20_9x + half-of-peak floor after +15 % on expiry days; shadow (docs/21 §4)
VARIANTS["c20_9s"] = dict(_G, council="c20_9s")      # 3 Nov night (owner): c20_9x + stale-impulse pullback veto (normal days, 660 s); shadow (docs/22)
VARIANTS["c20_9y"] = dict(_G, council="c20_9y")      # 4 Nov night (owner): c20_9x + IV-rich and OI-wall entry vetoes from the 20-member panel C12; shadow (docs/23)
# 7 Nov (owner, Conductor stage 5): the RESTRICTED books of the hand-written rules frozen 7 Nov (docs/31,
# apex/rules/register.json): each family's representative with one rule switched on (apex/engine/rules.py), traded
# beside its free book from Mon 9 Nov. Name = representative + "_r00N". Shadow books only; nothing else changes.
RESTRICTED = {
    "R-002": ("spot_dc12_t12", "spot_pb45", "spot_orb45", "m1.5_s0.4", "gap3_s0.4",
              "fade_switch", "c20_9x"),
    # spot_pb45_r003 switched off 8 Nov (owner): a pullback enters after minutes against the trend, so 5-min
    # breadth our way is never >= 60 % there (14-day replay: 0 of 57 entries, max 57 %). Status "off" in status.jsonl.
    # spot_dc12_t12_first_r002 switched off 14 Nov (owner: "Yes, do all of that", docs/59 section 5): 3.1 ms a step
    # on 12 Nov live, a quarter of the whole book phase; outside the pool, so no Conductor trade changes.
    "R-003": ("spot_dc12_t12_first", "spot_orb45", "m1.5_s0.4", "gap3_s0.4"),
    "R-004": ("c20_9x",),
    "R-005": ("spot_orb45",),
}
for _rid, _reps in RESTRICTED.items():
    for _rep in _reps:
        VARIANTS[f"{_rep}_r{_rid[2:]}"] = dict(VARIANTS[_rep], rules=(_rid,))

# 8 Nov (owner): the Conductor's account (apex/engine/conductor.py, docs/28 §7). It mirrors the pool books
# (apex/rules/pool.json: book + rule pairs, dated) — one account, one position, first eligible trigger takes it.
# raw_of: the book RAW (and the gate: books) copy when the Conductor is champion — RAW stays c20_9x's ungated twin.
VARIANTS["conductor"] = dict(_G, conductor=True, raw_of="c20_9x")

# 10 Nov (docs/40 section 7 P03 / P04, docs/41): two matched-entry twins of c20_9y. Same strategy class, same entries
# while both are flat. fx exits early when, after an observed gain of 5 %, the forecast edge of the held contract has
# fallen to the artefact's exit line. fr holds through the strategy's own SELL while the position is in profit and the
# forecast edge is at or above the entry line. twin=True: not counted among "books firing" or "the books around" an
# older book, and the name does not start with c20, so the family counts of the frozen rules are unchanged.
# Registered LAST: the book order is the same-tick tiebreak order and must not move for the older books.
VARIANTS["fx_c20_9y"] = dict(_G, council="c20_9y", twin=True, fc_exit=True)
VARIANTS["fr_c20_9y"] = dict(_G, council="c20_9y", twin=True, fc_hold=True)
# 11 Nov (docs/49, owner: "book higher and re-enter if the conviction to run is still strong"): two more twins of c20_9y
# driven by the frozen hold / re-entry models of apex/predict/hold.py (apex/engine/holdtwin.py). Shadow only.
# hx_c20_9y (hold_exit=True) is NOT added: on leave-one-day-out every line that sells early lost 8.8 to 31 lakh, so
# the honest line never acts (docs/49 section 7). The code stays for a better model.
VARIANTS["rx_c20_9y"] = dict(_G, council="c20_9y", twin=True, reenter=True)
# 13 Nov (owner: "Yes, both", the 20-analyst study docs/research/13nov, master plan tier 1): two exit twins of c20_9y,
# shadow only, judged forward under the 7-test standard. tp: expiry-day take-profit at +60 %; pgb: c20_9v's premium
# give-back exit alone on normal days. Registered LAST (the same-tick order of the older books must not move).
VARIANTS["tp_c20_9y"] = dict(_G, council="c20_9y_tp60", twin=True)
VARIANTS["pgb_c20_9y"] = dict(_G, council="c20_9y_pgb", twin=True)
VARIANTS["pm_c20_9y"] = dict(_G, council="c20_9y_pm", twin=True)       # 13 Nov: no expiry entry from 13:30 (R18)
# 13 Nov (master plan tier 2): two SHADOW Conductors, same pool and priority, their own all-in accounts. Never the
# champion (CHAMPION_OWNER names "conductor"); scored forward as ONE hypothesis (loss memory, R17 and R20).
VARIANTS["conductor_sl"] = dict(_G, conductor=True, shadow_policy="sidelock", twin=True, raw_of="c20_9x")
VARIANTS["conductor_wp60"] = dict(_G, conductor=True, shadow_policy="whipsaw", twin=True, raw_of="c20_9x")
# 14 Nov (owner: "a more profitable and more trade-taking system"; docs/57, apex/fastlab.py): the champion's edge sits
# on expiry day and the session before it; on that session a thrust of the sister indices or of the heavyweights is a
# buy. Shadow only, registered LAST: two thrust books (they trade only when one session is left before expiry), the
# 15-minute stall exit twin, and a shadow Conductor whose own account pools the live pool plus the thrust books.
VARIANTS["thr_sis"] = dict(_G, council="thr_sis", twin=True)
VARIANTS["thr_hw"] = dict(_G, council="thr_hw", twin=True)
VARIANTS["st15_c20_9y"] = dict(_G, council="c20_9y_st15", twin=True)
VARIANTS["conductor_d1"] = dict(_G, conductor=True, shadow_policy="prexp", twin=True, raw_of="c20_9x")
# 14 Nov night (owner: "Build the fade shadow"; docs/58, the four-year test): buying AGAINST a stretched move is the only
# family positive both before 2025 and on 2025-2026. A lean, not an edge: shadow only, registered LAST.
VARIANTS["fade20"] = dict(_G, council="fade20", twin=True)
VARIANTS["fade60"] = dict(_G, council="fade60", twin=True)
VARIANTS["conductor_fd"] = dict(_G, conductor=True, shadow_policy="fade", twin=True, raw_of="c20_9x")
# 14 Nov night (docs/58): on four years the fades ALONE beat the pullback pattern and pooling them with it dilutes
# them. conductor_fo: a shadow account whose pool is fade20 + fade60 only. orbfade: the opening-range fade, weakest of
# the three on real option bars, a shadow book in no pool.
VARIANTS["orbfade"] = dict(_G, council="orbfade", twin=True)
VARIANTS["conductor_fo"] = dict(_G, conductor=True, shadow_policy="fadeonly", twin=True, raw_of="c20_9x")
# 14 Nov (owner: "Yes, do all of that", docs/59 decision 11): the 60-minute fade on EXPIRY days, the one expiry entry
# that held on a year of real option seconds (28 trades, 57 % winners, +7.6 % a trade). Shadow only, in no pool.
VARIANTS["fade60x"] = dict(_G, council="fade60x", twin=True)
# 15 Nov (owner: "Yes, build the shadow"; docs/60 section 7): the expiry-style switch. fade3x = the three fades on
# expiry days (45-minute clock); conductor_xs = a shadow account with the live pool on normal days and, on expiry days,
# the pool or fade3x alone, whichever did better over the last 6 expiry days (data/learning/expiry_switch.json).
# Shadow only, registered LAST.
VARIANTS["fade3x"] = dict(_G, council="fade3x", twin=True)
VARIANTS["conductor_xs"] = dict(_G, conductor=True, shadow_policy="xswitch", twin=True, raw_of="c20_9x")
# 15 Nov (owner: "Yes, start"; docs/63 section 6.2, docs/64): conductor_rt = a shadow account with the live pool and
# the rent-trail book c20_9t FIRST on a same-tick tie (apex/engine/conductor.py FIRST_BOOK). The live account's exits
# are those of the book that wins the tie, which was c20_9y on 18 of 22 live trades. Shadow only, registered LAST.
VARIANTS["conductor_rt"] = dict(_G, conductor=True, shadow_policy="rtfirst", twin=True, raw_of="c20_9x")
# 15 Nov (owner: "Yes, build it"; docs/64 section 6): lw_c20_9y = c20_9y whose entry waits up to 10 s for a print on the
# option's own expiry day (3 s on every other day, as every book). On 9 Nov the live account chose 48 entries and 36
# lapsed; the recorded ticks show all 36 options had a fresh row within 1 s, and the engine first LOOKED 3.0 to 7.4 s
# after the trigger (its own step was that slow), past the window. A fill later than ENTRY_FILL_MAX_S is tagged
# late_entry. Since ENTRY_LATE_LOOK_MAX_S (the same evening) every book keeps an entry the ENGINE looked at late, so
# this twin now differs only when the OPTION is quiet: its first print comes later than the 3 s window. Shadow twin,
# in no pool, registered LAST.
VARIANTS["lw_c20_9y"] = dict(_G, council="c20_9y", twin=True, entry_wait_exp=10.0)
# 16 Nov (owner: "more shadows part of the live system", docs/65): the live account now checks the photograph and
# pools more books (apex/rules/pool.json rows dated 17 Nov on). conductor_v1 = the account as it traded until 16 Nov
# (the five c20 books, every trigger taken), kept as a shadow so each evening shows old against new. Registered LAST.
VARIANTS["conductor_v1"] = dict(_G, conductor=True, shadow_policy="v1", twin=True, raw_of="c20_9x")
VARIANTS["conductor_candidate"] = dict(_G, conductor=True, shadow_policy="candidate", twin=True, raw_of="c20_9x")
# 16 Nov (docs/65): ts_c20_9y = c20_9y with both tested exit changes (expiry days: take profit at +60 %, as tp_c20_9y;
# normal days: the 15-minute stall exit, as st15_c20_9y). A shadow book: the live account's leader from 17 Nov is
# st15_c20_9y (apex/rules/pool.json); conductor_ts below is the live pool led by this book instead.
VARIANTS["ts_c20_9y"] = dict(_G, council="c20_9y_ts", twin=True)
# conductor_m = the live pool's MAIN family alone (tier 1), no fillers and so no take-over: each evening shows what
# the fillers added or cost. Shadow account.
VARIANTS["conductor_m"] = dict(_G, conductor=True, shadow_policy="main", twin=True, raw_of="c20_9x")
# The guard accounts (apex/engine/conductor.py GUARDS): the live pool with one more photograph rule on the main family.
# g1 room to the nearest level on normal days (R-023), g2 room to the day's extreme (R-024), g3 no put after VIX fell
# (R-025), g4 the premium has been quiet (R-026). Shadow only. (g5, R-027, was withdrawn the same evening: its item is
# not the same live as in a replay, docs/65 section 2c.)
for _g in ("g1", "g2", "g3", "g4"):
    VARIANTS["conductor_" + _g] = dict(_G, conductor=True, shadow_policy=_g, twin=True, raw_of="c20_9x")
# The shadow fillers (apex/engine/conductor.py SHADOW_FILLERS): the live pool plus one more idle-time book behind its
# own rule. f1 the quiet breakout retest near expiry (spot_dc12_t12, R-028), f2 the opening-range fade when the account
# has been idle 30 minutes (orbfade, R-029), f3 the live filler's sister book t28_fill on the VWAP side (R-022),
# f4 the 30-second fade while range mode is on (n02_ctl_mr, R-030), f5 the forecast's top 1 % edge (p02_top1, no rule),
# f6 the relaxation fade from 13:30 (n02_relax, R-031).
for _g in ("f1", "f2", "f3", "f4", "f5", "f6"):
    VARIANTS["conductor_" + _g] = dict(_G, conductor=True, shadow_policy=_g, twin=True, raw_of="c20_9x")
# conductor_ts = the live pool led by ts_c20_9y (the +60 % take-profit on expiry days) instead of st15_c20_9y. It
# differs from the live account on expiry days only. Shadow account.
VARIANTS["conductor_ts"] = dict(_G, conductor=True, shadow_policy="ts", twin=True, raw_of="c20_9x")
# conductor_alt = the live pool under the other of the two leaders (st15_c20_9y / c20_9y): the stall exit against the
# plain exits, on every normal day, whichever of them is live. Shadow account.
VARIANTS["conductor_alt"] = dict(_G, conductor=True, shadow_policy="alt", twin=True, raw_of="c20_9x")
# 16 Nov (owner: "you have kept me stuck in these pullback-only trades"; docs/65 section 3.3). NEW ENTRY STYLES written
# and tested by the investigating agents that evening, each ported into apex/engine/council and checked by a second
# agent (trade for trade equal to the research class on the 12 fast-simulator sessions, no look-ahead, timed). None is
# good enough in-sample for the live account, so each is a shadow book with its own shadow filler account:
#   sq_expand   a tight 15-minute box broken in the direction the day has taken (both kinds of day)
#   rev_fbreak  the failed break of the day's high or low (normal days only)
# conductor_f7 / f8 = the live pool plus that book as one more filler. twin=True keeps a shadow book out of the "books
# firing" counts of the photograph. Registered LAST.
VARIANTS["sq_expand"] = dict(_G, council="sq_expand", twin=True)
VARIANTS["rev_fbreak"] = dict(_G, council="rev_fbreak", twin=True)
VARIANTS["ch_break"] = dict(_G, council="ch_break", twin=True)  # 18 Nov: repaired freshness gate; shadow only, no pool membership
VARIANTS["adv_expand"] = dict(_G, council="adv_expand", twin=True)  # 22 Nov: Advance Expansion Index engine (DOC 85/86)
for _g in ("f7", "f8"):
    VARIANTS["conductor_" + _g] = dict(_G, conductor=True, shadow_policy=_g, twin=True, raw_of="c20_9x")
# 20 Nov review (docs/69): independent normal-session account, t28_fwd / t28_fill.
# Existing signals and exits, one all-in position, no forced champion takeover.
# Selected retrospective evidence only; observe forward, never auto-promote.
VARIANTS["conductor_nd"] = dict(_G, conductor=True, shadow_policy="normal_duo", twin=True, raw_of="c20_9x")
# 20 Nov (owner: "maximize profit and minimize loss"): the regime-decoupled conductor.
# Decouples the strategy by market regime: on 0-DTE expiry days runs the proven c20 breakout pool
# (+331.16 % on expiry days); on normal sessions (>= 1 DTE) runs t28_fwd + t28_fill (+186.07 %, 7/7 green days).
# Backtest across all 15 taped sessions with trades: +659.07 % return, 14 of 15 days profitable.
# Turns 20 Nov from a -31.55 % loss into a +48.45 % profit (+Rs 48,454.25).
VARIANTS["conductor_rg"] = dict(_G, conductor=True, shadow_policy="regime", twin=True, raw_of="c20_9x")
# 5 Dec (owner: "Yes, build both"): conductor_av = the live account, except that the leader's trigger is taken only
# when its entry sits 0 to 40 points beside the supportive five-day AVWAP (apex/engine/avwap.py). A shadow account:
# its record builds beside the real one and it never trades the real account. Two years of real option prices
# favour this band; the recorded days do not (docs: research/tapes3dec/out/avwap_real.txt).
VARIANTS["conductor_av"] = dict(_G, conductor=True, shadow_policy="avwap", twin=True, raw_of="c20_9x")
# 12 Dec (owner: "Yes, set them up"; docs/128): two shadow accounts, each the live account with one difference
# (apex/engine/conductor.py REGIME_SHADOW): conductor_cy has plain c20_9y as the leader, conductor_p1 adds the forecast
# book p02_top1. Their records build beside the real one; they never trade the real account.
VARIANTS["conductor_cy"] = dict(_G, conductor=True, shadow_policy="cy", twin=True, raw_of="c20_9x")
VARIANTS["conductor_p1"] = dict(_G, conductor=True, shadow_policy="p1", twin=True, raw_of="c20_9x")
# 12 Dec (owner: "Yes, build both"; docs/129): conductor_fl = the live account plus the switch to the leader's
# opposite signal while a non-leader trade is held under its entry (conductor.FLIP_POLICY, flip_ok). Shadow only.
VARIANTS["conductor_fl"] = dict(_G, conductor=True, shadow_policy="fl", twin=True, raw_of="c20_9x")
# 13 Dec (owner: "Yes, add the shadow"; docs/132): conductor_c9s = the live account with c20_9s in the leader's place
# (conductor.REGIME_SHADOW "c9s"). Shadow only: its record builds beside the real one.
VARIANTS["conductor_c9s"] = dict(_G, conductor=True, shadow_policy="c9s", twin=True, raw_of="c20_9x")
# 15 Dec (owner: "Yes, add shadow A"; docs/135): conductor_cxe = the live account with the leader's place chosen by the
# kind of day: the live leader on an expiry day, c20_9s on every other day (conductor.REGIME_SHADOW "cxe"). Shadow only.
VARIANTS["conductor_cxe"] = dict(_G, conductor=True, shadow_policy="cxe", twin=True, raw_of="c20_9x")
# 15 Dec evening (owner: "Move all the others to shadow accounts"; docs/146): conductor_four = the live account exactly
# as it traded until 15 Dec (the four books under regime_admit; conductor.REGIME_SHADOW "four"). conductor_alpha = the
# four + the filler under the six rules of docs/142 (apex/engine/summit.py ALPHA_RULES). Shadows: their records build
# beside the live account's, which is conductor_summit from SUMMIT_FROM.
VARIANTS["conductor_four"] = dict(_G, conductor=True, shadow_policy="four", twin=True, raw_of="c20_9x")
VARIANTS["conductor_alpha"] = dict(_G, conductor=True, shadow_policy="alpha", twin=True, raw_of="c20_9x")
# 17 Dec evening: the Breakout rest and the level check for every book went LIVE from 18 Dec (SUMMIT_RULES_ON,
# SUMMIT_LEVEL_ALL_FROM above). conductor_s17 = the live account exactly as it traded on 17 Dec (neither change; the
# volatility rule off), a shadow, so the two changes are measured on live days (apex/engine/summit.py "s17").
VARIANTS["conductor_s17"] = dict(_G, conductor=True, shadow_policy="s17", twin=True, raw_of="c20_9x")
# 23 Dec evening (owner: "change the live conductor"; docs/187, research/live23dec): from PAIR_FROM the live account
# ("conductor") is a plain follower of two books, Pullback (apex_edge) first and Opening range (spot_orb45) second.
# Nothing else and no refusals; each trade leaves when its source book's own trade leaves. Live records only: the
# account as it was lost on 17 of 30 days, this pair alone on 9. A day before PAIR_FROM is unchanged in every respect.
# Off: PAIR_FROM = "9999-12-31". APEX_PAIR_FROM lets a test or a replay move the day.
PAIR_FROM = os.environ.get("APEX_PAIR_FROM") or "2026-12-24"
PAIR_BOOKS = ("apex_edge", "spot_orb45")                 # the same-step order: the first one wins
PAIR_P4_BOOKS = PAIR_BOOKS + ("ts_c20_9y", "noise_brk")  # conductor_p4: the pair, then the Leader, then the Breakout
PAIR_P4_MAX_LOSSES = 2          # conductor_p4: a book gives no more trades that day after this many losing account trades
PAIR_FLOOR_ARM_PCT = 10.0       # conductor_pf: once the option has been this far over the entry ...
PAIR_FLOOR_PCT = 3.0            # ... the account sells when its bid is back at this much over the entry or less
PAIR_LATE_PCT = 0.5             # conductor_pl: no Opening-range trade once Nifty is this far (%) from its open in the trade's direction
# Shadow accounts beside the pair, each with its own paper capital and true-fill accounting, none of them the champion:
#   conductor_pf  the pair plus the early profit floor above
#   conductor_p4  the pair, then ts_c20_9y and noise_brk; each of the four rests after its own second losing trade
#   conductor_pp  the pair with Opening-range trades managed on Pullback's premium plan (+20 % / -10 % / 30 minutes)
#   conductor_pl  the pair without late Opening-range trades (24 Dec, owner: "Build the shadow"; docs/189: two earlier
#                 years, read at the signal as the engine does, 79 such trades of 537, 53 lost, -3.6 % a trade; on the live
#                 record the refused trades made money, so it stays a shadow. research/live24dec/agents/11.md)
#   conductor_y23 the live account exactly as it traded on 23 Dec (live launcher only: it needs the Summit inputs;
#                 registered below, with the trial accounts)
for _account in ("pf", "p4", "pp", "pl"):
    VARIANTS["conductor_" + _account] = dict(_G, conductor=True, shadow_policy=_account, twin=True, raw_of="c20_9x")
# 30 Dec (owner: "Build the shadow"; docs/245): two paper accounts that trade only on an expiry session and on the
# session before it. Each takes the day's first Pullback or Opening range trade, ignores that book's own exit, and sells
# when the whole position returns EVE_TARGET_PCT % after charges; else it is out by EXPIRY_FLATTEN (15:25). One trade a
# day. conductor_ee has no stop; conductor_e50 also sells EVE_STOP_PCT % under the price paid. Recorded days: 188 of 213
# won, and most losers without the stop lost half the money or all of it. A lead, not proven; shadows only.
EVE_FROM = "2026-12-31"
EVE_SHADOWS = ("conductor_ee", "conductor_e50")
EVE_TARGET_PCT = 10.0
EVE_STOP_PCT = 50.0
for _account in ("ee", "e50"):
    VARIANTS["conductor_" + _account] = dict(_G, conductor=True, shadow_policy=_account, twin=True, raw_of="c20_9x")
# 30 Dec (owner: "Build the shadow"; docs/246): conductor_cp, "climb out, then protect". It buys what the live pair buys.
# The sale is chosen at the purchase from the account's own day: at CLIMB_GOOD_DAY_PCT % or more, sell at
# CLIMB_PROTECT_PCT % after charges; below zero, at the smallest CLIMB_TARGETS_PCT that lifts the day to CLIMB_BACK_PCT %;
# otherwise the book's own exit. That exit always counts, and so does a stop CLIMB_STOP_PCT % under the price paid.
# Fewer losing days than the pair on all three sets of days tested; more money is not proven. Shadow only.
CLIMB_FROM = "2026-12-31"
CLIMB_SHADOWS = ("conductor_cp",)
CLIMB_GOOD_DAY_PCT, CLIMB_PROTECT_PCT = 5.0, 8.0
CLIMB_TARGETS_PCT, CLIMB_BACK_PCT = (5.0, 8.0, 10.0, 15.0), 1.0
CLIMB_STOP_PCT = 10.0
VARIANTS["conductor_cp"] = dict(_G, conductor=True, shadow_policy="cp", twin=True, raw_of="c20_9x")
# 16 Dec (owner: "Build shadow book"; research/setups16dec): mem_brk = the owner's memory break. An option that fell 30 %
# or more in the previous session and closes one of today's first five minutes back over that fall's top on 5 x volume
# is bought; stop -10 %, +10 % locked once +15 % is touched, out after 60 minutes; one trade a day
# (apex/engine/council/mem_brk.py; levels from data/learning/fall_levels.json, research/conductor/fall_levels.py).
# Two years of real minute bars: 88 days, +6.9 % a trade, but 2026 H1 lost and the 40 recorded days were 6 up 7 down.
# Shadow only, in no pool.
VARIANTS["mem_brk"] = dict(_G, council="mem_brk", twin=True)
# 30 Dec (owner: "Then you have not built it properly"): mem_day = the same setup as the owner described it, all day: falls
# of today and the last three sessions, bought 10 % over the top on 3 x the fall's volume, the same exit, no trade limit
# (apex/engine/council/mem_day.py). On 48 recorded days it lost 96 of 154 trades. Shadow only, in no pool.
VARIANTS["mem_day"] = dict(_G, council="mem_day", twin=True)
# 5 Dec (owner: "Yes, build it"; research/itm5dec): itm_vw = on expiry days, buy with the in-the-money call, the
# in-the-money put and the future when all three sit on one side of their own VWAP (apex/engine/council/itm_vw.py).
# 101 expiry days of real option minute bars: +1.05 % a trade, both halves up, 71 % of trades lost; it loses on normal
# sessions, so it trades expiry days only. Shadow only, in no pool.
VARIANTS["itm_vw"] = dict(_G, council="itm_vw", twin=True)
# 12 Dec (owner: "Yes, build both"; docs/129): ec_noise_brk = noise_brk that also sells a trade 7 % under its entry
# inside its first 3 minutes (apex/engine/council/noise_brk_ec.py). A shadow sister book; the account copies noise_brk.
VARIANTS["ec_noise_brk"] = dict(_G, council="noise_brk_ec", twin=True)
# 2 Dec (owner: "Yes, build shadow"; research/published, memory published-strategies-test-1dec): noise_brk = the
# noise-area breakout (Zarattini, Aziz, Barbon 2024) as an option buy, normal days only. On 372 sessions of real
# option minute bars it made +0.76 % a trade (both halves up); on the 29 recorded sessions about zero. Shadow only,
# in no pool, registered LAST. Its band comes from data/learning/noise_band.json (research/conductor/noise_band.py).
VARIANTS["noise_brk"] = dict(_G, council="noise_brk", twin=True)

# The live launcher selects Entry + Plan + Pressure. Isolated research workers
# choose their own controls. Membership and the 115-book crowd are unchanged.
SUMMIT_LIVE_PARALLEL = (os.environ.get("APEX_SUMMIT_LIVE") == "entry_plan_pressure"
                        and "APEX_SUMMIT_FEATURES" not in os.environ
                        and "APEX_SUMMIT_COMPARISON" not in os.environ)
SUMMIT_LIVE_BOOKS = ("conductor", "trial_summit", "trial_plan_pressure", "trial_entry")
SUMMIT_ENTRY_COMPARISON = os.environ.get("APEX_SUMMIT_COMPARISON") == "entry"
SUMMIT_COMPARISON = SUMMIT_ENTRY_COMPARISON or os.environ.get("APEX_SUMMIT_COMPARISON") == "1"
SUMMIT_FEATURES = "entry_plan_pressure" if SUMMIT_LIVE_PARALLEL else os.environ.get("APEX_SUMMIT_FEATURES", "")
SUMMIT_TRIALS = ("clock", "plan", "pressure", "clock_plan", "clock_pressure",
                 "plan_pressure", "clock_plan_pressure")
SUMMIT_FEATURE_SETS = SUMMIT_TRIALS + ("entry", "entry_plan_pressure")
if SUMMIT_ENTRY_COMPARISON:
    SUMMIT_TRIALS = ("plan_pressure", "entry", "entry_plan_pressure")
SUMMIT_ENTRY_ENABLED = SUMMIT_ENTRY_COMPARISON or "entry" in SUMMIT_FEATURES
SUMMIT_AUXILIARY = ("edge_clock", "summit_turn", "trial_summit") + tuple("trial_" + t for t in SUMMIT_FEATURE_SETS)
if SUMMIT_FEATURES and (SUMMIT_FEATURES not in SUMMIT_FEATURE_SETS or SUMMIT_COMPARISON):
    raise ValueError("Select a single Summit feature set or comparison mode")
if (SUMMIT_COMPARISON and not SUMMIT_ENTRY_COMPARISON) or "clock" in SUMMIT_FEATURES:
    VARIANTS["edge_clock"] = dict(VARIANTS["apex_edge"], twin=True)
if SUMMIT_COMPARISON or "pressure" in SUMMIT_FEATURES:
    VARIANTS["summit_turn"] = dict(VARIANTS["rev_fbreak"], council="summit_turn")
if SUMMIT_COMPARISON:
    for _trial in SUMMIT_TRIALS:
        VARIANTS["trial_" + _trial] = dict(VARIANTS["conductor_s17"], shadow_policy="summit")
elif SUMMIT_LIVE_PARALLEL:
    for _account in SUMMIT_LIVE_BOOKS[1:]:
        VARIANTS[_account] = dict(VARIANTS["conductor_s17"], shadow_policy="summit")
# 23 Dec (docs/187): the pair account's constants and three of its shadows are registered above, after conductor_s17.
if SUMMIT_LIVE_PARALLEL:
    VARIANTS["conductor_y23"] = dict(VARIANTS["conductor_s17"], shadow_policy="summit")
PAIR_SHADOWS = ("conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")
PAIR_PANEL = ("conductor",) + PAIR_SHADOWS               # the dashboard's account panel from PAIR_FROM, in this order
# what the page and the reports call each account: the one table (apex/book_names.py)
PAIR_LABELS = {k: _book_name(k) for k in PAIR_PANEL + EVE_SHADOWS + CLIMB_SHADOWS + ("trial_summit", "trial_plan_pressure", "trial_entry")}
_PAIR_LIVE_BOOKS = SUMMIT_LIVE_BOOKS + PAIR_SHADOWS
DEC31_SHADOWS = EVE_SHADOWS + CLIMB_SHADOWS              # the three paper accounts whose first day is 31 December
_DEC31_LIVE_BOOKS = _PAIR_LIVE_BOOKS + DEC31_SHADOWS
_DEC31_PANEL = PAIR_PANEL + DEC31_SHADOWS


def pair_on(day):
    """True from the session day the live account is the pair (never for a day that is not known yet)."""
    return bool(day) and str(day) >= PAIR_FROM


def eve_on(day):
    """True from the first session day of the two expiry-and-eve shadow accounts."""
    return pair_on(day) and str(day) >= EVE_FROM


def dec31_shadows(day):
    """DEC31_SHADOWS from their first day (EVE_FROM and CLIMB_FROM are the same day; validate() holds them so)."""
    return DEC31_SHADOWS if eve_on(day) else ()


def live_books(day):
    """the accounts that must exist in a live session and that keep the order-book evidence of their own fills and
    the funded ledger: the four of 21 Dec, and from PAIR_FROM the pair's four shadows as well. SUMMIT_LIVE_BOOKS
    itself is unchanged, so the three trial accounts keep everything they had. From EVE_FROM the two expiry-and-eve
    accounts and conductor_cp as well."""
    if not pair_on(day):
        return SUMMIT_LIVE_BOOKS
    return _DEC31_LIVE_BOOKS if eve_on(day) else _PAIR_LIVE_BOOKS


def panel_books(day):
    """the accounts of the dashboard's account panel, in its order."""
    if not pair_on(day):
        return SUMMIT_LIVE_BOOKS
    return _DEC31_PANEL if eve_on(day) else PAIR_PANEL
CHAMPION_DEFAULT = "c20_9x"  # 1 Nov (owner): back from c20_9t after its 8-day replay; before: c20_9t (31 Oct, never live), t28_gap (29 Oct 11:40), t28_cheap (29 Oct morning), t28_gap (28 Oct evening), lvl_trail_re (28 Oct), edge_gate_trail and edge_gate_only (27 Oct), spot_dual_lvl (D-142), edge_gate_trail and edge_gate_only (27 Oct), spot_dual_lvl (D-142)
# D-124 (owner, 20 Oct 16:16: "Apply spot_dc12_t12 thoroughly on my code"): the champion is the owner's choice.
# learning.load_state applies it ONCE to an existing state (the champion lives in data/learning/state.json,
# which the learning loop may later change on evidence); trades from the day after this date count for its
# scoreboard. Bump the date to force the owner's champion again.
CHAMPION_OWNER = ("conductor", "2026-11-09")   # 9 Nov (owner: "Yes, apply pool"): the Conductor's account, pool = the c20 family unrestricted (apex/rules/pool.json); before: c20_9x (30 Oct pre-open; 30 Oct pre-open (owner: "c20_9x as champion"); kept 1 Nov after c20_9t (31 Oct) lost the 8-day replay; before: t28_gap (29 Oct 11:40), t28_cheap (29 Oct morning), t28_gap (28 Oct evening), lvl_trail_re (28 Oct), edge_gate_trail (27 Oct), spot_dual_lvl (D-142), spot_dual (D-140), spot_pb45 (D-134), spot_dc12_t12 (D-124)
# 27 Oct: FREEZE. Four champions in six sessions, each picked on 1-3 days of in-sample replay, each lost on its first
# unseen day. t28_gap (owner's pick again 29 Oct 11:40, = lvl_trail_re + data-gap guard) is not to be swapped or re-tuned before 15 sessions (or the SPRT) have judged it.
# 29 Oct (owner: "I want to test my ideas later ... somewhere in the UI"): the Ideas board (apex/engine/ideas/).
# Observers only -- no book reads them. Shown on the dashboard, taped to <PAPER_DIR>/ideas_<day>.jsonl.
IDEAS_ON = True
IDEAS_STRIKES = 10         # nearest weekly, ATM +- 10 strikes
IDEAS_HIST_S = 3600        # 1-Hz history kept for the ideas (60 min)
IDEAS_SLOW_MS = 40.0       # an idea averaging more than this per call is switched off for the day
SPOT_STALE_S = 5.0         # D-124: the spot books neither enter nor extend their range on a Nifty quote older than this
SPOT_FROZEN_EXIT_S = 60.0  # D-124: in a position, if the index is older than this the stop is taken on the futures mid instead

# ── learning (D-064 / D-066 / D-067) ─────────────────────────────────────────
# Unit: RETURN ON PREMIUM per trade, %. Under all-in sizing a trade's rupee result is
# ret% x capital, and a day's result is the product of (1 + ret) - so % is what the account earns.
SPRT_DELTA_PCT = 2.5       # H1: mean trade return >= +2.5 %
SPRT_SIGMA_PCT = 30.0      # owner decision O-8 (18 Oct 2026; was 10): assumed sd of trade return (0DTE trades swing far more than Friday ones);
                           # the report prints the observed sd so this can be re-registered if wrong
SPRT_ALPHA, SPRT_BETA = 0.05, 0.20
SPRT_MAX_TRADES = 200      # undecided after this many = KILL
SPRT_MIN_TRADES = 30       # owner decision O-8: no GO and no KILL before this many trades
CHALLENGER_ALPHA = 0.05    # family-wise, one-sided; split across the challengers (Bonferroni)
CHALLENGER_MIN_DAYS = 10
PROMOTE_STREAK = 2         # a challenger / gated book must pass on this many consecutive evenings
ADV_MIN_GAIN_PCT = 1.0     # advisor screen: removing its vetoes must add >= 1 % per trade
# D-101 (evidence hygiene after D-095): a trade whose option quote, at entry or at exit, carries an
# exchange stamp (ltt) older than this was priced on a quote the feed never refreshed. It is kept on
# file and shown in the report, but it is NOT evidence (SPRT, challengers, controls, advisor screens,
# candidate diagnostics). Pre-registered from the 19 Oct 2026 tape: in-band NIFTY weekly contracts
# (22900-23250) had a true exchange-stamp age of p50 1 s, p99 13 s, max 17 s over 09:20-10:50, while
# every frozen CE trade carried 237,000-241,000 s (Friday's close). 600 s is a 35x margin on the max.
QUOTE_DEFECT_AGE_S = 600.0

# ── data blackout (D-063) ────────────────────────────────────────────────────
EXIT_FUT_STALE_S = 10      # D-097: a quiet Nifty future (Breeze ~1 packet/s, silences to 7.4 s) is not a dead feed; was 3
IV_LEG_MAX_AGE_S = 30      # D-102: an option quote older than this is left out of the forward and IV
EXIT_QUOTE_STALE_S = 5.0   # a triggered exit waits for an option quote fresher than this ...
EXIT_DEFER_MAX_S = 10.0    # ... for at most this long, then exits at the last price (tagged stale_exit)

# ── straddle watch (apex/engine/straddle_watch.py) ───────────────────────────
SPIKE_MIN_PTS = 4.0        # excess over theta in 5 min, premium points — the floor
SPIKE_MIN_FRAC = 0.06      # ...or 6 % of the straddle 5 min ago, whichever is larger
SPIKE_SIGMA = 2.5          # ...or 2.5 x the running scale of |excess| in quiet time (20-min half-life)
SPIKE_SIGMA_SEED = 1.5     # premium points, until the scale warms up
SPIKE_COOLDOWN_S = 90.0    # after a spike ends, the next one needs this much quiet first
SPIKE_ENTRY_MAX_AGE_S = 150.0   # the straddle_spike book only enters this soon after a spike starts
SPIKE_MIN_DDELTA = 0.03    # ...and only if the leg's |delta| rose at least this much over 5 min

# Owner-maintained event calendar: days when the index moves on news, not on the heavyweights.
# Logged as a would-veto advisor ("event"); becomes a rule only through the learning loop.
# Dates verified against the RBI press release of 23 Mar 2026 (MPC schedule 2026-27): the
# decision is announced on the last day of each three-day meeting.
EVENT_DAYS = {
    "2026-12-04": "RBI policy decision",
    "2027-02-05": "RBI policy decision",
}

# ── instrument choice (G4 delta bands, v1 rule: nearest-the-money in band) ──
DELTA_BANDS = {           # by days-to-expiry bucket
    "ge3": (0.52, 0.70),
    "1to2": (0.60, 0.80),
    "zero_am": (0.65, 0.85),
    "nextweek": (0.52, 0.65),
}
MIN_PREMIUM = 20.0
MAX_PREMIUM = 600.0
MIN_ABS_DELTA = 0.52       # 7 Nov (owner): ATM / ITM only; also binds the straddle-leg books (spike, momentum)
# 7 Nov 2026 (owner): the nightly learning loop is RECORD-ONLY. It still writes its report (and says what it would
# have done) but never changes the champion, retires a book, adds or removes a gate, or adds or drops a candidate
# (gated) book. During the Conductor's forward tests nothing may change a book except a dated, frozen rule.
LEARN_DECIDE = False

# ── REST budget (ICICI: 100/min and 5,000/day across all endpoints) ─────────
CHAIN_POLL_S = 90.0
# 13 Dec: the broker has a separate, unpublished daily allowance for the whole-chain call. Its own log
# (logs/apiLogs.log, 22 sessions) shows it refusing with "Limit exceed: API call per day" after 518 to 594 good chain
# calls, never fewer, while the VIX quote kept working and the day's total was near 1,250 of 5,000. The feed spent 80
# of them an hour from the moment it was started, so every start before about 08:40 ran out before the close (10 Dec
# at 14:53, 11 Dec at 14:34, and five November days). Now: one chain at the start, a slow poll until CHAIN_FULL_FROM,
# and the rest of the allowance spread evenly to CHAIN_UNTIL, never faster than CHAIN_POLL_S.
CHAIN_DAY_CALLS = 500          # under the lowest count the broker has refused at (518)
CHAIN_PREOPEN_POLL_S = 900.0
CHAIN_FULL_FROM = (9, 0)
CHAIN_UNTIL = (15, 45)
VIX_POLL_S = 60.0
REST_DAY_BUDGET = 5000
REST_DAY_DATA_CAP = 3000

# ── NSE holiday calendar (weekday closures) — drives expiry shifts ───────────
NSE_HOLIDAYS = {
    "2026-01-15", "2026-01-26", "2026-03-03", "2026-03-26", "2026-03-31",
    "2026-04-03", "2026-04-14", "2026-05-01", "2026-05-28", "2026-06-26",
    "2026-09-14", "2026-10-02", "2026-10-20", "2026-11-10", "2026-11-24",
    "2026-12-25",
    # All ten 2027 weekday closures checked against NSE/FAOP/78112, page 1, 22 Dec 2026.
    # https://nsearchives.nseindia.com/content/circulars/FAOP78112.pdf
    # 29 Oct also has a special Muhurat evening session, not modelled here.
    "2027-01-26",  # Republic Day (a Tuesday: that week's and the monthly contract expire on 25 Jan)
    "2027-03-10",  # Ramzan Id (Id-ul-Fitr)
    "2027-03-22",  # Holi
    "2027-03-26",  # Good Friday
    "2027-04-14",  # Dr. Ambedkar Jayanti
    "2027-04-15",  # Ram Navami
    "2027-04-19",  # Mahavir Jayanti
    "2027-05-17",  # Bakri Id
    "2027-06-16",  # Muharram
    "2027-10-29",  # Diwali Laxmi Pujan (Muhurat session that evening)
}
# Only a full verified year's schedule can satisfy the coverage check.
NSE_COMPLETE_CALENDARS = frozenset({2026, 2027})
NSE_HOLIDAYS_EXTRA = set()  # add ad-hoc closures here as "YYYY-MM-DD"

_MONTHS = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def is_trading_day(d: date) -> bool:
    if d.weekday() >= 5:
        return False
    iso = d.isoformat()
    return iso not in NSE_HOLIDAYS and iso not in NSE_HOLIDAYS_EXTRA


def _roll_back(d: date) -> date:
    for _ in range(10):
        if is_trading_day(d):
            return d
        d -= timedelta(days=1)
    return d


def last_entry(day=None) -> tuple:
    """No new entry at or after this time on that session day (15:30 from 7 Dec 2026, 15:15 before)."""
    return session_clock(day)["last_entry"]


def flatten_at(day=None, expiring=False) -> tuple:
    """Every position is closed at this time on that session day (15:40 from 7 Dec 2026, 15:25 before); a position in
    a contract that expires that day never later than EXPIRY_FLATTEN."""
    f = session_clock(day)["flatten"]
    return min(f, EXPIRY_FLATTEN) if expiring else f


def session_phase(now: datetime) -> str:
    """Which market phase a clock time falls in, as seen by the HEAVYWEIGHT basket:
    PRE (before 9:15) · CTS (continuous) · CAS-ENTRY (stocks in the closing auction, no continuous prints, only
    indicative prices) · CAS-MATCH (the auction uncrosses, one closing print per stock) · POST (cash is closed, F&O
    still trades) · CLOSED. From 7 Dec 2026: CTS to 15:30, CAS-ENTRY 15:30-15:40, CAS-MATCH 15:40-15:45, no POST
    (derivatives close with the matching, 15:45). Before: 15:15 / 15:30 / 15:35 / 15:40 (session_clock)."""
    t = hm(now)
    k = session_clock(now)
    if t < mins(MARKET_OPEN):
        return "PRE"
    if t < mins(k["cas_start"]):
        return "CTS"
    if t < mins(k["cas_match"]):
        return "CAS-ENTRY"
    if t < mins(k["cas_end"]):
        return "CAS-MATCH"
    if t < mins(k["close"]):
        return "POST"
    return "CLOSED"


def _after_close(now: datetime) -> bool:
    """Only asked about a contract on its own expiry day: from 7 Dec 2026 it stops at 15:30 (15:40 before)."""
    return hm(now) >= mins(session_clock(now)["expiry_close"])


def weekly_expiries(now: datetime, n: int = 2) -> list:
    """Next n live weekly Nifty expiries (Tuesday, holiday-shifted to the previous
    trading day; today's expiry rolls off at its last trade, 15:30 from 7 Dec 2026)."""
    today = now.date()
    t = today + timedelta(days=(1 - today.weekday()) % 7)
    out = []
    for _ in range(20):
        e = _roll_back(t)
        if e > today or (e == today and not _after_close(now)):
            if not out or out[-1] != e:
                out.append(e)
        if len(out) >= n:
            break
        t += timedelta(days=7)
    return out


def _last_tuesday(y: int, m: int) -> date:
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    d = nxt - timedelta(days=1)
    while d.weekday() != 1:
        d -= timedelta(days=1)
    return d


def monthly_expiry(now: datetime) -> date:
    """Near-month futures expiry: last Tuesday of the month, holiday-shifted."""
    today = now.date()
    y, m = today.year, today.month
    for _ in range(3):
        e = _roll_back(_last_tuesday(y, m))
        if e > today or (e == today and not _after_close(now)):
            return e
        y, m = (y + (m == 12), m % 12 + 1)
    return e


def monthly_expiry_candidates(now: datetime) -> list:
    """Stock futures: last Tuesday (current NSE rule) with last Thursday as a
    fallback probe — the token lookup decides which one exists."""
    e = monthly_expiry(now)
    y, m = e.year, e.month
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    d = nxt - timedelta(days=1)
    while d.weekday() != 3:
        d -= timedelta(days=1)
    thu = _roll_back(d)
    return [e] if thu == e else [e, thu]


def ws_expiry(d: date) -> str:
    """Breeze websocket/token expiry format, locale-independent: 19-Oct-2026."""
    return f"{d.day:02d}-{_MONTHS[d.month]}-{d.year}"


def rest_expiry(d: date) -> str:
    return f"{d.isoformat()}T06:00:00.000Z"


def now_ist() -> datetime:
    return datetime.now(IST)


# 24 Dec (docs/191): four fault fixes that change how the live account buys or sells, on by the owner's word. The first
# session they apply to; an earlier session, and a replay of one, trades exactly as it did.
#   the option's own stop, target and lock work while the Nifty index is silent or not trusted
#   the first minute's good index prices are kept, and the price from before 09:15 is not the day's first
#   the account waits RISK_WAIT_S without prices before it leaves a trade its book still holds
#   yesterday's high and low leave out the closing auction
LIVE_FIXES_FROM = "2026-12-28"          # the owner, 24 Dec: "Switch them on". "9999-12-31" turns all four off


def live_fixes(day) -> bool:
    return str(day) >= LIVE_FIXES_FROM


def hm(dt: datetime) -> int:
    return dt.hour * 60 + dt.minute


def mins(t) -> int:
    return t[0] * 60 + t[1]


def holiday_coverage_gaps(now: datetime) -> list:
    """Years between today and the farthest expiry the feed uses (next-week weekly,
    near-month futures) missing a verified complete trading calendar (C-60)."""
    today = now.date()
    ends = [today]
    try:
        ends += list(weekly_expiries(now, 2))
    except Exception:
        pass
    try:
        ends.append(monthly_expiry(now))
    except Exception:
        pass
    have = {h[:4] for h in NSE_HOLIDAYS}
    return [y for y in range(today.year, max(ends).year + 1) if y not in NSE_COMPLETE_CALENDARS or str(y) not in have]


# ── self-check (D-073): a mis-typed number fails preflight, not the session ─────
VARIANT_KEYS = frozenset(("twin", "entry_wait_exp", "shadow_policy", "fc_exit", "fc_hold", "hold_exit", "reenter", "m_star", "s_star", "L_star", "d_star", "s_exit", "iv_interp",
                          "gap_star", "exit_book", "spike", "random", "momentum", "novol", "trend",
                          "spot_dc", "spot_trail", "swing", "cooldown_s", "no_streak_pause", "spot_expiry_end",
                          "no_trade_cap", "expiry_window_exempt", "tv_novol", "tv_hold_s",
                          "fade_switch", "imp_pts", "range_follow", "tp_pts", "sl_pts", "max_hold_s", "gen",
                          "lock_pct", "lock_trail_pct", "retest_ext", "retest_tol", "retest_fail", "retest_window_s",
                          "entry_mode", "pb_min_range", "pb_zone_lo", "pb_zone_hi", "pb_zone_slack", "pb_ext",
                          "pb_min_age_s", "pb_entry_end", "pb_flatten", "dte0_retest",
                          "range_gate", "lvl_book", "lvl_near", "lvl_rej", "lvl_brk", "prem_tgt", "prem_stop", "orb_gap",
                          "gt_min", "day_stop_pct",
                          "prem_hard_stop", "gt_arm_pct", "gt_keep", "gt_smooth_s",
                          "reentry", "reentry_fast_s", "reentry_cheap_s", "dte0_max_hold_s",
                          "reentry_any", "reentry_stop", "be_early_arm_pct", "be_early_floor_pct", "be_arm_pct", "be_floor_pct",
                          "delta_target", "pb_gap_block_s", "pb_min_impulse_s", "ts_min_s", "ts_prog_pct",
                          "rt_fill", "fill_tgt", "fill_stop",
                          "iv_fall_rel15", "skip_bid_pile", "bid_pile_lookback_s", "bid_pile_max",
                          "entry_hi5_veto_pct", "req_move_veto", "req_move_k",
                          "cheap_strike", "cheap_anchor_s", "cheap_dte0_only", "spot_src", "council",
                          "rules",    # 7 Nov: a restricted book's frozen rule ids (apex/engine/rules.py)
                          "conductor", "raw_of", "regime_mode", "stall_time_s", "stall_lock_pct",
                          "runner_arm_pct", "runner_keep_pct", "fast_thrust_pct", "fast_thrust_arm", "fast_thrust_s"))   # 8 Nov: the Conductor's account; 20 Nov: regime-decoupled ensemble; 21 Nov council
VARIANT_MODES = ("gap_star", "exit_book", "spike", "random", "momentum", "spot_dc", "fade_switch", "gen")   # at most one per variant


def validate() -> list:
    """Returns a list of problems; empty = the configuration is coherent."""
    bad = []
    if os.environ.get("APEX_SUMMIT_LIVE") not in (None, "0", "entry_plan_pressure"):
        bad.append("APEX_SUMMIT_LIVE must be 0 or entry_plan_pressure")
    need = ("m_star", "s_star", "L_star", "d_star")
    for name, p in VARIANTS.items():
        unknown = sorted(set(p) - VARIANT_KEYS)
        if unknown:          # a typo ('exit_bok') would silently clone another variant (C-45)
            bad.append(f"variant {name} has unknown key(s) {unknown}")
        modes = [k for k in VARIANT_MODES if p.get(k) not in (None, False)]
        if len(modes) > 1:
            bad.append(f"variant {name} combines {modes}; at most one of {list(VARIANT_MODES)}")
        miss = [k for k in need if k not in p]
        if miss:
            bad.append(f"variant {name} lacks {miss}")
            continue
        if not (p["m_star"] > 0 and 0 <= p["s_star"] <= 1 and p["L_star"] > 0 and p["d_star"] > 0):
            bad.append(f"variant {name} has an out-of-range parameter: {p}")
    if CHAMPION_DEFAULT not in VARIANTS or CHAMPION_DEFAULT in CONTROLS:
        bad.append("CHAMPION_DEFAULT must be a registered, non-control variant")
    if CLIMB_FROM != EVE_FROM:
        bad.append("CLIMB_FROM and EVE_FROM must be the same day (dec31_shadows)")
    if not set(CONTROLS) <= set(VARIANTS):
        bad.append("every CONTROL must be registered in VARIANTS")
    for k, (lo, hi) in DELTA_BANDS.items():
        if not (0 < lo < hi < 1):
            bad.append(f"delta band {k} must satisfy 0 < lo < hi < 1")
    if not (0 < MIN_PREMIUM < MAX_PREMIUM):
        bad.append("premium band must satisfy 0 < MIN < MAX")
    order = [MARKET_OPEN, SUPPRESS_UNTIL, ZERO_DTE_NEXTWEEK_FROM, ZERO_DTE_NO_ENTRY, ZERO_DTE_FLATTEN,
             LAST_ENTRY, FLATTEN_AT, MARKET_CLOSE]
    if [mins(t) for t in order] != sorted(mins(t) for t in order):
        bad.append("session clock out of order (open < suppress < 0DTE times < last entry < flatten < close)")
    if not (mins(MARKET_OPEN) < mins(CAS_START) < mins(CAS_MATCH) < mins(CAS_END) <= mins(MARKET_CLOSE)):
        bad.append("CAS phases out of order (open < CAS start < match < end <= close)")
    if not (mins(ZERO_DTE_FLATTEN) <= mins(EXPIRY_FLATTEN) < mins(EXPIRY_CLOSE)):
        bad.append("EXPIRY_FLATTEN must lie before the expiring contract stops trading (EXPIRY_CLOSE)")
    if not (0 <= DAILY_LOSS_STOP_PCT < 100 and LOSS_STREAK_N >= 0 and LOSS_STREAK_PAUSE_S >= 0 and TREND_MIN_PTS >= 0):
        bad.append("D-113/D-114 brake and trend parameters out of range")
    if SIGMA15_FLOOR <= 0 or MIN_IMPULSE_PTS < 0:
        bad.append("SIGMA15_FLOOR must be positive")
    if CAS_TEST != (mins(LAST_ENTRY) > mins(CAS_START)):
        bad.append("CAS_TEST must be True exactly when LAST_ENTRY is inside the closing auction")
    if not (SPRT_DELTA_PCT > 0 and SPRT_SIGMA_PCT > 0 and 0 < SPRT_ALPHA < 0.5 and 0 < SPRT_BETA < 0.5):
        bad.append("SPRT parameters out of range")
    if not (SPOT_STALE_S > 0 and SPOT_FROZEN_EXIT_S > SPOT_STALE_S and SPOT_DC_S >= 60 and WARM_SAVE_S > 0 and WARM_MAX_AGE_S > 0):
        bad.append("SPOT_STALE_S / SPOT_DC_S / WARM_SAVE_S / WARM_MAX_AGE_S out of range")
    for name, p in VARIANTS.items():
        if p.get("spot_dc") and p["spot_dc"] != SPOT_DC_S:
            bad.append(f"variant {name}: spot_dc {p['spot_dc']} != SPOT_DC_S {SPOT_DC_S} (the engine keeps one spot range)")
        if p.get("spot_dc") and not (p.get("spot_trail") or 0) > 0:
            bad.append(f"variant {name}: spot_trail must be > 0")
        if (p.get("lock_pct") or 0) > 0 and not (0 < (p.get("lock_trail_pct") or 0) < p["lock_pct"]):
            bad.append(f"variant {name}: lock_trail_pct must be between 0 and lock_pct (else the lock is dead or immediate)")
        if (p.get("retest_ext") or 0) > 0:
            if not (p["retest_ext"] > (p.get("retest_tol") or 0) >= 0 and (p.get("retest_fail") or 0) > 0
                    and (p.get("retest_window_s") or 0) >= 60):
                bad.append(f"variant {name}: retest needs ext > tol >= 0, fail > 0 and window >= 60 s")
        if p.get("entry_mode") not in (None, "pullback", "orb"):
            bad.append(f"variant {name}: unknown entry_mode {p['entry_mode']!r}")
        if p.get("entry_mode") == "pullback":
            if not (0 < p.get("pb_zone_lo", 0) < p.get("pb_zone_hi", 0) < 1 and p.get("pb_min_range", 0) > 0
                    and p.get("pb_ext", 0) > 0 and p.get("pb_zone_slack", -1) >= 0 and p.get("pb_min_age_s", -1) >= 0):
                bad.append(f"variant {name}: pullback needs 0 < zone_lo < zone_hi < 1, min_range > 0, ext > 0")
            if p.get("pb_entry_end") and p.get("pb_flatten") and mins(tuple(p["pb_entry_end"])) >= mins(tuple(p["pb_flatten"])):
                bad.append(f"variant {name}: pb_entry_end must be before pb_flatten")
        if p.get("lvl_book") and not (p.get("lvl_near", 0) >= 0 and p.get("lvl_rej", 0) > 0 and p.get("lvl_brk", -1) >= 0):
            bad.append(f"variant {name}: level booking needs lvl_near >= 0, lvl_rej > 0, lvl_brk >= 0")
        if (p.get("prem_tgt") or p.get("prem_stop")) and not ((p.get("prem_tgt") or 0) > 0 and (p.get("prem_stop") or 0) > 0):
            bad.append(f"variant {name}: premium booking needs prem_tgt > 0 and prem_stop > 0")
        if p.get("entry_mode") == "orb" and not (p.get("orb_gap", 0) > 0):
            bad.append(f"variant {name}: orb needs orb_gap > 0")
    if not (RANGE_MIN_LEG_PTS > 0 and 0 < RANGE_GIVEBACK < 1 and OR_WINDOW_S >= 900):
        bad.append("RANGE_MIN_LEG_PTS / RANGE_GIVEBACK / OR_WINDOW_S out of range")
    if PB_WINDOW_S < 1800:
        bad.append("PB_WINDOW_S below 1800 s: the council measured a cliff under a 30-min window")
    if not (SPOT_BASIS_MAX > 0 and 0 < SPOT_FLAT_S < SPOT_FROZEN_EXIT_S and SPOT_FLAT_FUT_PTS > 0):
        bad.append("SPOT_BASIS_MAX / SPOT_FLAT_S / SPOT_FLAT_FUT_PTS out of range")
    if not (ENTRY_FILL_MAX_S > 0):
        bad.append("ENTRY_FILL_MAX_S must be > 0")
    if not (ENTRY_FILL_MAX_S <= ENTRY_LATE_LOOK_MAX_S <= 30.0):
        bad.append("ENTRY_LATE_LOOK_MAX_S must be between ENTRY_FILL_MAX_S and 30 s")
    for name, p in VARIANTS.items():                 # 15 Nov: a longer entry wait is a shadow twin's, and bounded
        ew = p.get("entry_wait_exp")
        if ew is not None and not (p.get("twin") and isinstance(ew, (int, float)) and ENTRY_FILL_MAX_S < ew <= 30.0):
            bad.append(f"variant {name}: entry_wait_exp needs twin=True and {ENTRY_FILL_MAX_S:.0f} s < value <= 30 s")
    if CHAMPION_OWNER and (CHAMPION_OWNER[0] not in VARIANTS or CHAMPION_OWNER[0] in CONTROLS):
        bad.append(f"CHAMPION_OWNER {CHAMPION_OWNER[0]!r} is not a registered non-control variant")
    for name, p in VARIANTS.items():                    # 8 Nov: the Conductor's RAW base and its pool file
        if p.get("raw_of") is not None and (p["raw_of"] not in VARIANTS or VARIANTS[p["raw_of"]].get("conductor")):
            bad.append(f"variant {name}: raw_of {p['raw_of']!r} is not a registered plain variant")
        if p.get("conductor"):
            try:
                from .engine import conductor as _cond
                bad.extend(f"pool.json: {x}" for x in _cond.pool_problems(_cond.load_pool()))
            except Exception as e:          # noqa: BLE001 — a broken pool file is a configuration problem
                bad.append(f"pool.json unreadable: {e}")
    if CHAMPION_DEFAULT not in VARIANTS or CHAMPION_DEFAULT in CONTROLS:
        bad.append(f"CHAMPION_DEFAULT {CHAMPION_DEFAULT!r} is not a registered non-control variant")
    if not (0 < CHALLENGER_ALPHA < 0.5 and CHALLENGER_MIN_DAYS >= 3 and PROMOTE_STREAK >= 1):
        bad.append("challenger test parameters out of range")
    if not (EXIT_QUOTE_STALE_S < EXIT_DEFER_MAX_S):
        bad.append("EXIT_QUOTE_STALE_S must be below EXIT_DEFER_MAX_S")
    if LOT_SIZE <= 0 or STRIKE_STEP <= 0 or START_CAPITAL <= 0:
        bad.append("lot size, strike step and capital must be positive")
    if not PAPER_ONLY:
        bad.append("PAPER_ONLY is False — v1 is paper-only (owner, 17 Oct 2026)")
    return bad
