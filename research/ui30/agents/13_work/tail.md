
## Faults, worst first
1. **BOUGHT / SOLD banner is off the screen.** `#tradeflash` is in the main grid with no place of its own (style.css:2138; index.html:96), so it lands in a spare cell one third wide. Measured: entry at 2,328 px down (1366x768) and 2,238 px (1920x1000); exit at 979 px. It hides after 12 s. You asked for it on 6 Dec (app.js:2460). Fix: fixed under the header, full width. It also prints the engine's raw line and "sound is off" though the engine has its own speaker.
2. **Opening range: the bar shows the far stop.** `renderFixedRail` (app.js:1435) draws only the Nifty stop; the 10 % option stop is a small line. At entry the Nifty stop was 114 (23 Dec 10:22), 117 (23 Dec 14:16) and 119 points away (24 Dec); by the trade card the option stop was about 33, 29 and 28. The 23 Dec 10:22 trade was sold by the option stop. With the lock on, the real exit is the floor (167.76), yet the bar still says "173 Nifty points to stop".
3. **The biggest figure is the rule's, not the account's.** app.js:1551 `livePos`, label "Rule P&L"; your own money is 12-15 px text below. 23 Dec 10:22: rule -₹10,706, account -₹10,194. That trade paid 182.55 against a rule price of 184.50, so between them the big number is red while the tag says ACCOUNT GAIN. docs/184 chose this on purpose; swapping is display only.
4. **No NEAR STOP warning on a Pullback trade.** The premium branch of `renderRail` (app.js:1506) always returns near:false. At -9.9 % with a -10 % stop the tag still read ACCOUNT LOSS. Pullback was 3 of 4 trades on 24 Dec.
5. **The clock says "entries open until 15:30"; the pair stops at 14:45.** Both books have `pb_entry_end` (14,45) (paper.py:617 and :714); the tile uses the session window (app.js:427 renderHeader). It also says ENTRIES OPEN while the feed line says entries paused.
6. **Old price is blanked, not aged.** Opening or refreshing the page during a data gap shows — for profit, now, best and capital, although the engine sends the last price (app.js:1551 returns on `mark_stale`). If the page was already open the figures stay, but no age is given. Rare: about 21 s a day.
7. **One gain, three figures.** +11.3 % (rule), +11.6 % (bid) and the account rupees, in three places.
8. **The receipt and the flat line name no book;** the flat line shows a code word ("Last: TIME", app.js `code`) although plain words exist (`plainWhy`).
9. **Share of wins goes blank after 30 minutes** (summit_odds.py `_chance`). The 23 Dec Opening range trade ran 35 min 43 s.
10. **Colour clash:** a put in profit is a green badge beside a red "PUTS ▼". The day's profit while flat has no plus sign (app.js:529 `inr2`).

## Held band, first screen (nothing else above the fold)
Row 1: **25500 PUT** · full book name · tag. Row 2, largest: **+₹11,265** and the **total score** dial side by side. Row 3: one option-price bar, SELLS AT / NOW / TARGET (or FLOOR). Row 4: SELLS IN 19:10 bar · 11 lots, ₹97,093 in · waiting costs ₹36 a minute. All else in one fold "Details".

## Who loses what; owner's requests
- The six tiles, lots / quantity / capital / cash, Greeks and exit clock come from the dashboard design (decision D-130): kept as one line, none dropped. Book on the card: owner, 12 Dec. Banner: owner, 6 Dec. Who asked for five account cards I did not trace; the four shadows matter after hours, not in a trade.
- Values checked and right: capital ₹1,18,631 and day +₹18,631.08; receipts +₹20,810.44 and -₹13,463.87; 24 Dec 11:45 trade sold at exactly 30 minutes, as the exit clock counts.
## Not checked
A real live page; the clicks in the Panels menu; phone width; live Greeks and VIX; whether the engine speaker really played; the score badge and LIVE scores (another stretch: they were empty in my copy).
