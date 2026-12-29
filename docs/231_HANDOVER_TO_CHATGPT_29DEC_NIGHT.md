# Document 231: handover to ChatGPT, 29 December 2026 (night)

Written by Claude for ChatGPT, at the owner's request. It covers what Claude did from the close of 29 December
to late that evening, what state the code is in, what has not been done, and the rules that must be kept.

## 1. One-paragraph state

The live account is still the frozen pair (Pullback `apex_edge`, then Opening range `spot_orb45`), Round 1 of
the improvement loop, session 1 of 20 was 29 December. **No trading rule, engine file or hashed file was
changed tonight.** The evening's work was screen work, three new S/R paper books in the browser observer, one
two-year test (both ideas failed), and five new alert sounds. Everything is committed on the local branch and pushed to `ApexOptionsLatest`. The
main repository (`origin`) has everything except the last commit (profit sound and this document), which the
owner asked to send to `ApexOptionsLatest` only; run `git status -sb` to see whether it has been pushed since. **None of tonight's work has been seen on a live session yet**; the first is 30 December.

## 2. Commits of the evening (branch `reach-card-28nov`, newest last)

| Commit | What |
|---|---|
| `a5b06050` | Live card price board and chance figure, header with ATM IV and spot high/low, S/R panel order, three S/R level paper books, sound ON by default |
| `b1ff7ac7` | Two-year test: going again after a winning exit, and Pullback-style exit on Opening-range trades |
| `7d798354` | Entry sound by side: "Call utha" for CE, "Put utha" for PE |
| `fe180d09` | Stop-loss sound |
| `7a399ee9` | Trailing-profit sound |
| (this commit) | Profit sound, and this document |

The first five are on `origin`. Each is also on `ApexOptionsLatest` (`latest` remote, `main`) as a snapshot commit built by
`research/audit213/final/build_commit.py`.

## 3. What was built

### 3.1 Screen (commit `a5b06050`)
- **Live card** (`apex/static/live-card.js`, `live-card.css`): price board with tiles for paid, now, best,
  lowest, target, stop, break-even and sold, and a "chance to reach the target" band. The chance is a distance
  ratio (distance to stop over distance to stop plus target, in Nifty points; an option-price stop is converted
  and the nearer stop is used). It is a geometric reading, not a tested probability.
- **Header** (`index.html`, `app.js`, `quotes.css`): seven cells including ATM call and put IV, straddle, and
  futures range. Spot high and low under the spot price come from a new read-only route `/api/dayrange` in
  `apex/gateway.py`.
- **S/R ranked panel** moved to sit after the score-points panel; default view is the S/R score, not weighted
  points.
- **Sound is ON at every page load** (owner's standing wish).

### 3.2 Three S/R paper books (browser observer only)
`apex/static/sr-level-books.js`, registered in `apex/session_evidence.cjs`: "Buy at the level", "Level and
score agree", "Failed break". They are paper books in the observer, **not** engine books; they do not vote and
do not touch the live account. Evidence on one trending day was weak; only "Failed break" had any support.

### 3.3 Two-year test (commit `b1ff7ac7`)
`research/missed29dec/again.py`, result in `again.txt`. 474 sessions of real option minute bars, cost 0.51 %
a trade, rules fixed before the result.
- Going again on the same side after a winning Opening-range exit: 141 to 191 trades, 66 to 73 % lost,
  -1.7 to -2.6 % a trade. Worse than a coin toss on the same bars (-0.9 %).
- Pullback-style exit (+20 / -10 / 30 min) on Opening-range trades: -1.31 % a trade against -0.71 % for the
  lock plan.
- **Neither should be proposed or re-tested.** The bench leaves out the Opening range's Nifty stop and target.

### 3.4 Alert sounds (owner's choices, all in `apex/static/sounds/`)

| Event | Cue name (engine / browser) | File | Length |
|---|---|---|---|
| CE bought | `entry_ce` / `entryCE` | `call_utha` | 4.9 s |
| PE bought | `entry_pe` / `entryPE` | `put_utha` | 4.7 s |
| Sold by the stop-loss at a loss | `stoploss` | `stoploss_line` | 5.5 s |
| Sold in profit by a trail or lock | `trailwin` | `trail_win` | 6.7 s |
| Any other exit in profit | `win` | `profit_booked` | 9.6 s |
| Other losses, day learned | `loss`, `learn` | synthesised, unchanged | |

Each has a `.wav` (engine speaker) and an `.mp3` (browser).

**How the cue is chosen**
- Engine, `apex/audio.py`: `play("entry")` becomes `entry_ce` / `entry_pe`; `play("loss")` becomes `stoploss`
  when `is_stop_loss(reason)` (reason begins `STOP` or `COUNCIL SL`); `play("win")` becomes `trailwin` when
  `is_trailing_exit(reason)` (`TRAIL`, `LOCK`, `STALL_LOCK`, `COUNCIL ..._TRAIL`, `COUNCIL ..._LOCK`).
- **The engine does not pass the side or the reason.** `audio.play` reads them from the caller's local
  variables (`x` or `pos` for an entry, `t` or `x` for an exit) through `sys._getframe`. This was deliberate:
  `apex/engine_main.py` is a hashed file, and changing it would mark the round's day as "rules changed".
  Two tests in `tests/test_audio.py` parse `engine_main.py` and fail if a sound call ever sits in a function
  without those names. **If you refactor those three call sites, keep the names or pass `side=` / `reason=`
  explicitly** (`play` accepts both).
- Browser, `apex/static/app.js`: `entryCue`, `stopLossExit` and `trailingExit` read the same facts from the
  ENTRY / EXIT event text. A test builds real exit lines with the engine's `conductor_exit_text` and checks the
  page's patterns agree with the engine's functions.
- Fallbacks: a missing side file plays the old "Trade taken" sound; a missing exit file plays the old tune.

**Where the audio came from.** The Call, Put and profit voice lines and the cash-register effect were generated
with ElevenLabs (voice "Gautam"). The stop-loss clip, the trailing-profit clip and the music at the start of
the profit sound are cut from YouTube videos the owner named, for the owner's private alerts. Samples and
earlier takes are in `research/sound29dec/`.

## 4. Tests run tonight
- `tests/test_audio.py`: 25 pass. `node tests/entry_sound_29dec.cjs`: 17 checks pass.
- Page and sound-related pytest set (page scripts, layout, install, ops, accounts, engine ideas, recovery,
  trading, indicators, step time): 212 pass.
- `test_page_scripts.py::test_page_script[live_ui219.cjs]` fails because `playwright` is not installed. It
  failed before tonight too.
- From the full-suite run after `a5b06050`: three engine tests fail only in the full run and pass alone
  (`test_plan19.py::test_d115_...`, `test_summit_engine_16dec.py::test_engine_accounts_decide_...`,
  `test_xswitch_15nov.py::test_offline_account_pools_...`). Cause not found. Engine code was not touched.
- No replay was run. Parity was not needed (no file under `apex/engine/`, `paper.py`, `conductor.py` or
  `engine_main.py` changed).

## 5. Not done, or not verified
1. Nothing from tonight has been seen or heard on a live session. The sounds were never played on the owner's
   speaker; Claude cannot hear audio, so every cut was placed from captions and loudness and judged by the owner.
2. Open screen items: blank screen while scrolling (not reproduced); the S/R header cell still jumps; the live
   card is tall when flat; the top panel is taller than before; some jargon ("PUT side done", "5 of 6
   answered"); recorder gaps on 29 December (14 stream breaks, 145 publication gaps) not investigated.
3. The three engine tests in section 4.
4. The secrets folder is still tracked on `ApexOptionsLatest`. The owner asked to remove it, then chose to
   leave it for now, because a plain `git pull` would delete each friend's local copy (tested in a dummy
   repository). If it is removed later, friends run once after pulling:
   `git checkout "HEAD@{1}" -- secrets; git rm -r -q --cached secrets`. Old commits would still hold it.
5. Round 2 of the improvement loop is not registered.

## 6. Rules that must be kept
- **Do not change live rules, challenger rules or the six tests during Round 1** (29 Dec 2026 to 25 Jan 2027).
  Hashed files: `apex/config.py`, `apex/engine_main.py`, `apex/greeks.py`, `apex/conductor/rounds.py`,
  `apex/rules/register.json`, `apex/rules/pool.json`, `apex/quant/params.json`, `apex/predict/reenter_v1.json`,
  every `*.py` under `apex/engine/`, `apex/quant/`, `apex/predict/`. Any change there flags the day.
  Not hashed: `apex/static/*`, `apex/gateway.py`, `apex/audio.py`, `apex/session_evidence.cjs`, `run_apex.py`.
- Paper research only. All-in every trade, no position sizing. No time-of-day walls. Additive entries over vetoes.
- No replays or long jobs without the owner's word; nothing heavy from 09:15 to 15:45 on trading days.
- `py -3.13`. Tests under pytest with the conftest fence and their own `APEX_PORT`.
- Static files (`app.js`, `index.html`, `commentary.js`, `style.css`) must stay CRLF; tests check it.
- Never open or print the secrets folder. Never enter the broker session token.
- Report losing counts first and lead with the live record. Tape and bench results are weak evidence.
- Plain language for the owner; panels glanceable, nothing under 12 px.
- Run `py -3.13 research/audit213/final/big_files.py pack` before `git add -A` (GitHub's 100 MB limit), and
  `graphify update .` after code changes.

## 7. Suggested first things on 30 December
1. During the first trade, confirm the right entry sound plays on both the speaker and the page, and that the
   live card's price tiles and the header's IV and spot high/low fill in.
2. Confirm the first exit plays the sound its reason calls for (section 3.4).
3. Read the three S/R level books' first live day before drawing anything from them.
