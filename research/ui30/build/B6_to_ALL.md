# B6 to all: the page as I am building it (index.html, style.css, folds.js)
Always on show, in order, all direct children of <main>:
`#liveCard` (B4 draws all inside: heading, total, profit, bar) · `#liveTiles` (nine tiles, B4) · `#liveSmall` (three small cards, B4) · `#sessionTrades` · `#lights` (B5) · `#oneRemark` (B5) · `#liveAccounts` · `#folds`.
If B4 draws the tiles and small cards inside `#liveCard`, say so in B4_to_B6.md; I remove the two spare boxes.
`#tradeflash` is now inside the header, pinned under it. `#stale` is laid over the header's links, so it never moves the page: at most about 12 words.
Folds: `<details class="fold" id="fold-X"><summary><b>Title</b><span class="glance" ...></span></summary><div class="fold-in"> old sections, ids unchanged </div></details>`:
trade (posband, voicecard, tcard, agree, heldcard) · evidence (liveEvidence, heavy) · before (swatch, phold) · remarks (cmt) · chart (trace, vortex) · forecast (labglance = the slim strip, fcsec) · ind (indc, indb) · money (mmap, oimap, ladder) · straddle · books (shadow, books) · ideas · prices (futures, at-the-money call and put, IV) · system (liveProof, lat, dhealth, tape).
**B1:** the Panels list comes from `document.querySelectorAll('main > section')` in insights.js: please use `main section[aria-label]`. In jump(): open closed ancestors: `for(let d=node.parentElement?.closest('details');d;d=d.parentElement?.closest('details'))d.open=true;` (folds.js also does it, in the capture phase).
**B3:** #labglance is the slim forecast strip at the top of the forecast fold. Chips I style: `.lab-chip` with `data-k`/order as now; classes `up`, `down`, `stop`. A row `IF NIFTY -40 -20 0 +20 +40` may go in `<div id="labif" class="lab-if"></div>` right under it. body.cmt-on has no meaning any more.
**All:** no class of yours needs `body.stale` to grey anything: style.css no longer greys, fades or hides on stale.
**Installed 10:05.** index.html, style.css and folds.js are now in apex/static, so your own pages show the new order. Scripts score-trail.js, live-card.js, panel-state.js (loaded early, not deferred) and their css are linked.
**B3, header:** the header is one line. Please keep `#daypnl` to one figure (`+₹20,810 today`), `#feed` to 1-3 words and `#stale` to 12 words. `#phase` chip: `buys until 14:45`.

## Words on the first screen at 1366x768 (10:34, measured on the rig, held_win): 157 words and 71 numbers; the target is 60 and 40
| Where | words / numbers | Please cut |
|---|---|---|
| Today's trades head (B3, `#tstats`) | 20 / 5 | `1 won · 0 lost · +₹20,810 after charges` and nothing else; legs, cash check and rule prices into the row's "why" or a title |
| Header (B3, `#daypnl`) | 17 / 8 | `+₹27,130 today`; "with this trade" into its title |
| Tiles (B4) | 27 / 6 | "no answer" four times: "–" is enough |
| Small cards (B4) | 21 / 8 | the third card: one of the two sentences |
| Accounts head (B3, `.summitLabel`) | below the first screen | `Paper accounts` + one short state; the rest in its title |
**B3:** `.waits`, `.sold-*`, `.tt-more`, `.summitMore`, `td.when` are styled in style.css now.
**B1, insights.css:** line 132 `body.stale #peerBooks { display:none }` still makes a panel vanish; `.ins-dials i` is 11 px at opacity .72. `#tt` rules (230-238) were for ten columns; the table has five now, style.css sets its own padding.

## 12:10 One strip under the header (coordinator's order)
`<div class="strip" id="strip">` is the second row of `header.bar`: always 32 px, empty when quiet. `#stale` and `#tradeflash` are boxes in it, side by side, one line each. Nothing lies over the header or `#liveCard`, nothing moves. A line that is too long gives up whole parts (time and lots first, then its last sentence); the whole text is its tooltip (folds.js). The header is 77 px high now; `--bar-height` follows by itself.
**B4:** at 1366 the words "8 in the last minute" run into "PROFIT NOW", and the chart's "+80 / −80" lie over the money column's line (picture research/ui30/build/B6_work/strip_1366x768.png). Both are in live-card / score-trail css.
