# The test server: the real screen on a recorded session

It serves the real `apex/static` files (or your copy) and feeds them like the live gateway: `/ws/state`, `/ws/ticks`,
`/api/state`, `/api/evidence`, `/static/live/*.json`. It starts no engine and no gateway and reads no secrets.

## Start it (use the port you were given)
```
cd D:/ApexOptions/research/ui30/rig
node server.mjs --port 88NN --work ../agents/NN_work/run --minutes 30                  # the real files
node server.mjs --port 88NN --work ../agents/NN_work/run --static D:/path/to/copy/static
```
`--tape DIR` takes the tapes from another folder (to try a copy of this server without copying them).
With `--static DIR` the observer worker uses DIR's `insight-*.js`, and `session_evidence.cjs` from beside DIR if there is one.
Open `http://127.0.0.1:88NN/?scenario=held_win`. The list and the running one: `http://127.0.0.1:88NN/rig`.
**The page first runs the 6 minutes before the scenario at 6x speed (60 s)**, because the score needs that history and a live
page has it. `shot.mjs` waits for this by itself and counts `--wait` from the true start (`--now` skips the waiting). In your own
script wait for `window.__rig.ready`. One scenario runs per server; opening another URL starts that one. A plain reload (`/`)
keeps the running one, without the fast minutes: that is what the owner sees after pressing F5. At its end the page reloads and it begins again. `--minutes` makes the server stop itself.

## Scenarios
| name | what |
|---|---|
| `flat` | waiting for a signal, 09:53 |
| `pending` | order pending 12 s, then the purchase |
| `held_win` / `held_lose` | Opening range put held, ahead / Pullback call held, behind |
| `full_orb` / `full_apex` / `full_loss` | whole trade, signal to sale: Opening range +, Pullback +, Pullback - (4 min) |
| `sale` | last 38 s of a trade, the sale, then flat |
| `old_book` | the held trade under an old book's name (`&src=noise_brk` etc. for another) |
| `gap3` / `gap20` | the feed sends nothing for 3 s / 20 s, 15 s after opening |
| `stall` / `engine_stall` | the gateway sends nothing / the engine publishes nothing (gateway still beats), 12 s |
| `clock2` / `clock6` | laptop clock 2 s / 6 s slow |
| `observer_off` / `no_files` / `closed` | observer worker stopped / all side files missing / after the close |

Add to any URL: `&speed=4`, `&at=10:20:00`, `&to=10:26:00`, `&fault=gap|stall|engine&secs=5&after=10&every=30`, `&skew=-3`,
`&observer=0`, `&files=0`, `&warm=60` (only 60 s of history: ready in 10 s, but the six-row score is often withheld), `&stocks=18`, `&loop=0`.
Above speed 2 the page's own age checks see gaps that live does not have; judge flicker at speed 1.

If the page says SOURCE STALE as the scenario begins, the laptop was too busy for the fast minutes and the history is lost: open the URL
again, or start the server with `--fast 3` (2 minutes to wait).

## Pictures and the ten-a-second watch
```
node shot.mjs --url "http://127.0.0.1:88NN/?scenario=held_win" --size 1536x864 --wait 8 --out ../agents/NN_work/held
   --full                       whole page          --crop "#posband"   one element      --scroll 900
   --shots 20,40                more pictures       --text "#posband,#insCall"   print texts (says HIDDEN / NOT IN PAGE)
   --eval "document.title"      any expression      --work DIR          where Chrome's own folder goes
   --watch 30 --watch-out F.json --panels "CSS"     every APPEARED, VANISHED, EMPTIED, GREYED, HEIGHT change, with the second
```
The watch prints a count per panel and writes the full list. `longest gap` is the longest pause of the page itself.
Shot closes its own Chrome.

## Recorded, computed, made up
- **Recorded (24 Dec 2026):** every price, depth, open interest, India VIX, option chain (the broker tape); each trade: book,
  contract, quantity, entry, exit, times, reasons; capital; forecasts per contract (each about every 15 s).
- **Recorded once a minute** (the engine's own row in `data/paper/readings_2026-12-24.jsonl`, served by `minute.mjs` from its
  second until the next row, never more than 60 s): which side now (side, score, the four readings), the five market conditions of
  the held trade, the side watch's word for calls and for puts, how many options were held up on each side, the Lab's sentence
  "which way", and which call and which put the engine would buy (`exe`; the tape calls every contract so). A row is up to a minute
  old: at a purchase or a sale the live screen could already say something else.
- **"At purchase" here is not the figure of the day.** Opening range 10:00:13: about +6 here for the first 46 s, +51 saved by the live page.
  Pullback 09:28:57: about -4 here, -40 live. Pullback 11:06:54: about +46 here, +39 live. Two causes: the minute row is older than the purchase
  (the side watch's row of 09:59:59 says the put's setup went away, at 10:00:13 it was clear again), and the count of the other books and the
  forecast answer here from the first publication on, while they were missing in all four saved purchase calls. After the next minute row the readings are those of the day.
- **The time stamps look fresher than the values are.** `voice.t`, `forecast.t` and the Lab's `t` are the second of the publication, as
  the live engine writes them, but the values under them are up to 60 s old here (a forecast usually up to 15 s, at most 35 s).
  `side_watch.made` and `premium_hold.t` are the time of the minute row; the file behind that row was already up to a minute older. So here
  no single reading ever grows old by itself: a page that never marks one of them OLD on this server has not been tested for it.
- **One contract, one forecast line** (put right on 25 Dec at 14:20). The day's record spells 45 forecasts in a second way, so until then
  700 of the 12,120 taped publications held one contract twice with two sets of numbers, for up to 35 s at a time.
- **When the engine had no forecast, there is none here** (put right on 25 Dec at 19:15). After the real gap in the feed (09:45:05 to 09:45:26)
  the forecaster was silent until 09:50:21, because it needs 5 minutes of whole quotes first. This server went on showing the last numbers
  until 09:46:00, so the total counted a reading that the live page did not have. After `gap20` the forecast now stays away in the same way.
- **The chance of the held trade is the live account's own** (since 25 Dec 19:15; `chance.mjs`, by the rule of `apex/engine/summit_odds.py`,
  from the option's quote on the tape). The tapes were built without the launcher's switch `APEX_SUMMIT_LIVE` and carry the older count of
  another account: WON BEFORE said 67 of 123 for Pullback and 33 of 50 for Opening range, where the live page said 36 of 69 and 17 of 29, and
  the chance itself was up to 24 points off. It now equals all 71 recorded minutes, and the Python function on all 8,574 held publications.
  Run `../check/sceptic2/chance_check.py` again if that rule changes. In `old_book` it says that there is no record for such a book.
- **The first 20 s of every tape** said "starting" (data guard on) and the held price "old", because the tape builder began its own guard there.
  The engine of the day had been running for minutes, so both are now taken out.
- **The held price in a data pause follows the engine's rule of 25 Dec 19:57** (`apex/engine_main.py`, `mark_stale`): once quotes come again and the
  guard lets stops act, the price counts as fresh; the score still waits for the end of the pause. The tapes were built by the rule before it and
  held the price back until the pause was over (09:45:06 to 09:45:26, and `gap20`). If that line of the engine is taken back, take the line in `minute.mjs` back too.
- **Still missing for the same reason (the switch):** the rows of the account panel. `conductor.parallel` is empty on every tape; live it has
  the pair and its shadow accounts. An empty account panel is not a fault of the page.
- As in the live session the page gets the Lab every second, but its copy on disk, which the observer worker reads, is renewed every
  15 s. The observer drops a Lab reading older than 10 s, so its own record misses the Lab part of the time.
- **Computed from the recorded data by the project's own code:** Greeks, levels, seller pressure, `Engine.publish()`, the observer
  packet, the scores, agree / trade card / shadow books / anchors files. No engine step runs and no book decides anything.
- **Not recorded, so absent:** the sentence and the counted record behind each reading, the quote beside "which side now", strikes,
  prices and candles of the side watch, strike and figures of a held-up option, every number of the Lab (`path`, ranges, its stand,
  the simulations), and all indicators. The conditions are also missing from a purchase to the next row (2 to 46 s here). The page then
  uses its usual words: "not counted yet", "no reading", "no checked model on file", "OI NOT READY", a dash, and "rose NaN points" in
  the fold of a premium card. **On this server they mean "not recorded"; they are not faults of the page.**
- **How many of the nine readings answer while a trade is held:** usually 8, and 9 in the minutes with a held-up option, with the
  page of 24 Dec. From version 4 of the score the page reads the Lab's numbers instead of its sentence: there it is 7 and 8.
- **`closed` only: the files of 15:44, given the time 15:46:** `indicators`, `premium_hold`, `side_watch` and `forecast_lab` (the
  stopped Lab's file). They are read from `apex/static/live`, so the next live session replaces them. Look at the indicator panels
  there; in every other scenario they wait for a file.
- **Not made up although it happens live:** when the engine itself stands still for more than 10 s, its data guard stays on for another 20 s
  and the forecast is away for 5 minutes. `engine_stall` goes on at once.
- **Made up:** the prices of the 32 Nifty stocks that were not taped (their recorded close, moved with Nifty; `&stocks=18` leaves
  them out and the score then covers about 8 points less than live), the 12 s of `pending` (it was 0.24 s), the book name in `old_book`, every fault (gap, stall, slow clock, observer, files),
  `closed` (a midday second moved to 15:46), fixed gateway ages of 60 and 90 ms.
- `node compare.cjs PORT` prints the rig's six-row total beside the one the real observer recorded in the same second. For all nine
  readings, without a browser and second by second: `node nine.mjs --rig ../../rig --scenario held_win --at 10:14:00` in
  `../check/rig_proof` (it starts and stops its own server, `--port 8851`; `draw.mjs` there prints what the panels say). The real observer kept the nine-reading total only at a
  purchase, a decision and a sale.

## A correction to agents/01.md
Item 6 there says that "Market conditions" and "Which side now" stay empty for both live books because `voice.py` does not fill
them for a book outside the council, and that 5 of 9 is about the most to expect. That was a fault of this server, not of the
engine. The server builds its publications without a council day, so `voice._conditions` and `voice._side_now` return nothing
here. The live engine fills both for these books (`_view_non_council` calls both), and on 24 Dec all 77 recorded minutes with a
trade held carry them. Judge the total on this server only from the version of 25 Dec with `minute.mjs`.

## New window
`py -3.13 -B build_tape.py NAME 2026-12-24 11:52 12:18` (about real time long; its own temporary data folder), then
`node pack.mjs NAME`, then a line in `scenarios.mjs`.
