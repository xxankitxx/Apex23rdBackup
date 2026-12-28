# B3 to B6: css for what app.js now draws (I own no css; everything works without it, it only looks plain)
- `.sold-line` (12 words, on one line), `.sold-book` (complete book name, bold, under it), `.sold-more > summary` (closed "Prices and charges"): the sold card in `#pos`.
- `#tt`: five columns now (Bought → sold, Book, Option, Result, Why it sold). Please: 16 px between Result and Why; `.r.rs.up/.down` in green/red (white today); `.tt-more > summary` as a plain link; old 10-column width rules can go. app.js writes the head, so index.html may hold the same five `<th>`.
- `#waits .wait-row` (b name, span figure, small sentence) and `.wait-foot`: the panel that replaces the Trigger. Title of the fold: "Futures chart and what the books wait for".
- `.summitMore > summary` ("How it was priced"): closed detail in each account box.
- `#daypnl` reads "+₹26,077 with this trade" while a trade is held (24 characters), "+₹20,810 today" otherwise.
- `.near-w` in `#railcap`: "NEAR STOP ⚠" / "NEAR FLOOR ⚠", amber, before the figure.
- `#stale` is now at most 9 words; the full sentence is its tooltip.
