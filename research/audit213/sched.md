# Audit 213 · sched · Windows priorities and the feed's read loop

28 Dec 2026, 03:10 to 03:56 IST. Read-only outside `research/audit213/sched/` (scripts and raw outputs are there).
No replay, no broker login, no port 8780. The laptop was 24 to 100 % busy with other agents throughout.

## Verdict

Nothing in my subject stops the feed or the engine. The read-loop wrap works on the real library classes in both
Pythons, with connect, drop and reconnect. The priority code is correct and fails safe. Thread +2 made no measurable
difference, good or bad. Not proven: the private Python has never held a broker socket and is a different library set.

## Findings (broken or weak first)

**S1 (B) · The off switches do not switch off when typed the usual cmd way.** `apex/host_perf.py:65`,
`apex/engine_main.py:4386`, `apex/gateway.py:238`, `run_apex.py:1054` compare with exactly `"0"`. In cmd.exe
`set APEX_THREAD_BOOST=0 && set APEX_SHADOW24=0 && ApexOptions.cmd start` stores `'0 '` (trailing space): both stay ON, and
the preflight NOTE is missing. Proof: `trailing_space.cmd` -> `APEX_THREAD_BOOST = '0 ' | APEX_SHADOW24 = '0 '`, "switched
off: False | False". `switch_words.out`: `off`, `false`, `no`, `' 0'`, `00` all leave thread level 2. Fix: add `.strip()`
(four exact replacements in the structured answer; the host_perf one tried on a copy, `fix_copy_test.out`). No trading effect.

**S2 (B, trading effect possible, not shown) · The two ways of starting are not the same software.**
Of the 44 packages both Pythons have, 35 differ in version. `.venv` was built 28 Dec 02:03 to 02:06.

| package | py -3.13 (ran every live day) | .venv (ApexOptions.cmd) |
|---|---|---|
| python-engineio / python-socketio | 4.14.0 / 5.17.0 | 4.15.3 / 5.20.0 |
| numpy / pandas / scipy / scikit-learn | 2.4.3 / 3.0.1 / 1.17.1 / 1.9.1 | 2.5.5 / 3.1.2 / 1.18.1 / 1.10.0 |
| requests / urllib3 | 2.32.5 / 2.6.3 | 2.34.2 / 2.8.1 |
| fastapi / starlette / uvicorn (gateway) | 0.136.3 / 1.3.1 / 0.49.0 | 0.168.4 / 1.11.2 / 0.58.0 |
| python-dateutil | 2.9.0.post0 | 4.0.0 |
| breeze-connect, websocket-client, psutil | 1.0.69, 1.9.2, 7.2.2 | same |

Numbers (`numeric_parity.py`, 53 fixed-input items, sha256 of the bytes): 50 identical, among them Black-76 price,
implied vol, Greeks, SVI fit, ema/rma/sma/wma/sd/slope/rsi, corrcoef, median, percentiles. 3 differ: pandas rolling
correlation (all 3,971 values, up to 6.5e-9 relative), degree-2 `np.polyfit` (1.5e-12), `np.linalg.lstsq` (1e-15).
In the engine these two shapes are at `apex/engine/indicators.py:1636` and `:1515` (panel readings).
Socket side: engineio differs in 19 lines of HTTP-session handling (unused with `transports="websocket"`),
socketio `client.py` identical. `.venv` has never connected (docs/213 line 123). Fix: no code; the owner picks one way.
The way that ran on 24 Dec is `py -3.13 run_apex.py preflight`, then `live`.

**S3 (B) · `data/shadow24_<port>/` lands in the live data folder and git does not ignore it.**
`research/audits/doc210/live_worker.py:46`. `data/shadow24_9488/2026-12-28/` holds five run folders (03:19 to 03:35)
from whoever uses port 9488. It tripped the test fence in my first run of `tests/test_install.py`: "the test session
touched the LIVE data tree: ...\data\shadow24_9488\...". Not mine, not removed by me.

**S4 (C) · `ensure_live_priority` needs psutil for two kernel32 calls.** `apex/host_perf.py:30-42`. In `.venv` the real
interpreter starts at NORMAL. Without psutil it stays NORMAL all day, no thread boost, two WARNING log lines, nothing
on the page (`dispatch_cases_venv.out`, `no_psutil flag=ABOVE`: `class NORMAL->NORMAL level 0/0/0`). psutil 7.2.2 is
installed in both today. A ctypes replacement with the same log lines passed on a copy (`fix_S4_new.txt`, `fix_copy_test.out`).

**S5 (C) · The same live test is written three times.** `apex/feed_breeze.py:234`, `:242` repeat what `live_dispatch`
checks (`host_perf.py:53`); `engine_main.py:4394` ties the engine's boost to `FEED_SYNC_DISPATCH`, a feed setting.

## The six questions

1. **Connect at 09:00.** In both Pythons `socketio.Client().eio` is `engineio.client.Client`, with
   `_read_loop_websocket(self)` and `_receive_packet(self, pkt)` defined on it. `wrap_test.py` drives the feed's own
   `connect_stream()` with only `websocket.create_connection` replaced by a stub socket: 38 of 38 checks pass in each.
   3,000 ticks in order on engineio's own read thread at level 2; every PING answered; a server drop, then the
   library's own reconnect on the same client (new thread, level 2); the feed's `drop_stream` and a new client; the wrap
   is one function after four installs; `log()` raising: loop runs, level 2; kernel32 raising: loop runs, level 0,
   WARNING; `APEX_THREAD_BOOST=0`: level 0; an exception out of the loop passes unchanged, level back to 0.
   ChatGPT's check replaces the read loop itself with a stub and so never ran the real method; this one does.
2. **feed_breeze.py since 25 Dec.** The only earlier copy is `research/ui30/build/before_mend_1720/` (23 Dec 21:08);
   `before_py/` has no feed file. Two hunks, 15 lines: the wrap (231-243) and `ensure_live_priority` in `main()`
   (1067-1068). Subscription code is byte-identical; `universe.py` (18 Oct), `feed_core.py`, `table.py` (23 Dec),
   `config.py` (25 Dec) and the engine's `display_atm` / `display_held` lines are unchanged: same list. Against git
   HEAD (22 Dec) there is more (`_subscription_ok`, depth-token check, up to 8 extra depth streams for the page, band
   retry, quiet-stretch log, login state 8); all of it is in the 23 Dec copy and ran on 24 Dec (143 streams at connect,
   167 later). Tick order, recorder and guard are untouched: the wrap sits outside every packet callback.
3. **Constants and edge cases** (`dispatch_cases_*.out`, 23 cases per Python). 0x8000 and +2 are right. Under 4 CPUs:
   no boost, plain log line (2 and 3 tested, 4 boosts). psutil imports in both. Class ABOVE_NORMAL: verified, left.
   NORMAL: raised. HIGH, BELOW_NORMAL, IDLE: left, WARNING, no boost. Level not default: left, WARNING. Level is 0
   again after a normal exit and after Boom, SystemExit, KeyboardInterrupt, StopIteration, GeneratorExit; each came out
   as the same object. Threads and children started from the +2 thread start at level 0, class NORMAL. The real
   `engine_main.main()` with stub objects: level 0/2/0, an exception passes out unchanged (`engine_main_probe.out`).
4. **Starvation** (`starve.py`, WALL-CLOCK, 10 s runs, three repeats). Longest stall in ms, boost on / off:

   | machine busy | loop thread (+2) | default thread, 20 ms | default thread, 2-4 ms C call | neighbour, normal class |
   |---|---|---|---|---|
   | 89-100 %, 0 competitors, on | 8.6 12.4 8.2 | 297 224 187 | 285 188 153 | 33.9 24.8 31.4 |
   | 89-100 %, 0 competitors, off | 11.6 10.2 10.1 | 294 169 195 | 274 161 152 | 19.8 33.6 20.3 |
   | 80-99 %, 4 competitors, on | 10.1 11.6 10.5 | 177 145 165 | 170 118 157 | 7.5 10.4 24.8 |
   | 80-99 %, 4 competitors, off | 11.2 10.3 8.4 | 101 156 223 | 105 148 190 | 14.9 14.2 22.4 |
   | 37-47 %, 0 competitors, on | 7.9 9.2 9.1 | 122 57 161 | 127 73 149 | 6.9 10.1 14.0 |
   | 37-47 %, 0 competitors, off | 14.6 7.5 7.2 | 92 123 120 | 71 120 121 | 27.4 8.0 7.1 |

   No column separates on from off. The default threads wait long for the GIL either way (p99 21 to 52 ms); with a
   1 ms Windows timer in the test process that p99 falls to 12 to 19 ms (`starve_timer.out`), so the wait follows the
   GIL and the timer tick, not thread priority. The +2 thread does wait behind a default thread: one GIL-holding C call
   took 39.5 ms against a 4.3 ms median. The boost neither causes nor cures that. No run had a quiet machine.
5. **Gateway and browser.** Measured: last column above, no consistent difference. Feed and engine were ABOVE_NORMAL
   before 26 Dec too; +2 moves one thread in each from base 10 to 12, both already above the gateway's 8. A
   BELOW_NORMAL spinner (the worker's class) still got a full CPU at 76 to 87 % machine load (`below_share.out`).
   Not measurable here: the real gateway during a session, browser paint.
6. **Switches.** `APEX_THREAD_BOOST=0`: no SetThreadPriority in either process. Stays: the wrapper around the read
   loop, one "unchanged by request" log line per connection and engine start, `ensure_live_priority` (psutil import,
   NORMAL raised to ABOVE_NORMAL). `APEX_SHADOW24=0`: no Link, no worker, no handoff, `/shadow-24` says unavailable.
   Stays: `_shadow24_time` and `_shadow24_quote_time` set each step, the `_fault` test, the route, the page script,
   `.venv`, every other changed file. No single switch returns to 25 Dec. Neither name is in `LIVE_OVERRIDES`.

## Tests (APEX_PORT 9489, py -3.13 -B, no cache)
`test_ops_10nov.py` 10 passed. `test_slow_clock_25dec.py` 11 passed. `check_priority` passes in both Pythons.
`test_install.py` 17 passed plus one teardown error from the fence (S3); with `APEX_DATA` in my folder 17 passed, no error.

## What my work touched outside my folder

- `versions.py` imported the broker SDK once per Python at 03:14. The SDK downloads its public security-master file on
  import (one HTTPS GET each, no login, nothing of the project sent) and opens `logs/apiLogs.log` and
  `logs/websocketLogs.log` for append; both still carry 24 Dec times. Later scripts block the network or never import the SDK.
- `%TEMP%\apex-tests-3cldakrt` (03:32, 41 files) is probably the temp tree of my `test_ops_10nov` run, left by the
  conftest's `rmtree(ignore_errors=True)`; 53 such folders exist. I cannot prove it is mine, so it stays.
- No `data/shadow24_9489`. No Python process of mine is left (checked by command line at 03:55).

## Not checked

- A real connect with either Python (needs today's token). The full engine's decisions under the two library sets
  (needs a replay in each). A quiet machine, battery against mains, the real engine's step time with and without the
  boost. A console frozen by a mouse selection while the read thread writes its one log line at connect.
