"""Adds my lines to research/ui30/break/MENDED.md under "## Installed by the mender of card", in one go. py -3.13 mended_lines.py"""
import sys, os
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
P = 'D:/ApexOptions/research/ui30/break/MENDED.md'
ROWS = [
 ("21:56", "K2-1 (card half, live-card.js)", "page opened or reloaded while the engine is away: the card says \"Waiting for data · NOT KNOWN YET · WAITING\" with dashes, no longer \"No trade open · NOT BOUGHT · Live · None yet today · No money in a trade\". The held trade itself still comes back only with the engine: app.js 205 (group page) refuses the old publication"),
 ("21:56", "K6-10 (live-card.js, the same mend as K2-1)", "before the engine has spoken the card's light says WAITING and the card \"Waiting for data · NOT KNOWN YET\", no green \"Live\" beside the red ENGINE STALE line"),
 ("21:56", "K2-8 (live-card.js)", "in a data pause the small card says \"MARKET · 14 s old\" from 10 s on, like the levels beside it. It is the age of the score; the line's own age needs insights.js (`mend_card/for_score.py`)"),
 ("21:56", "K2-9, \"three ages\" (live-card.js)", "in a data pause the money box has one age, beside PROFIT NOW. \"If sold now\" says its own age only beside a fresh price, or when it is 10 s older than the price. That the profit's age is 3 s too young is app.js 2701 (group page), not mended"),
 ("21:56", "row 151 (live-card.js)", "under the pointer on PAID: \"PAID is an estimate: not the order book's prices for the whole quantity.\" or \"PAID: the order book's prices for the whole quantity.\""),
 ("21:56", "K5-8 (live-card.js)", "after the close the big figure is the day: \"TODAY AFTER CHARGES +₹18,631 · 2 won · 2 lost\", under it \"Last trade −₹2,054\". Before, the last trade stood big and the day small"),
 ("21:56", "row 137 (card half only)", "NOTHING NEW ON THE SCREEN YET. The card prints \"Buying and selling now costs about ₹648\" in the place of \"No money in a trade\" as soon as the score's view carries the figure: two replacements in insights.js, `mend_card/for_score.py` (tried on a copy, picture `mend_card/pics/flat_new_1366.png`)"),
]
s = open(P, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
head = '## Installed by the mender of card'
if head not in s:
    s = s.rstrip('\r\n') + nl + nl + head + nl + ('Exact replacements: `research/ui30/break/mend_card/edit_copy.py`. New checks: six cases in `tests/mend_25dec.cjs`, each failed before its mend. '
        'Files as they were: `mend_card/before/`. Notes: `mend_card.md`.') + nl + nl + '| time | fault | what the owner sees now |' + nl + '|---|---|---|' + nl
new = [r for r in ROWS if '| ' + r[1] + ' |' not in s]
s = s.rstrip('\r\n') + nl + nl.join('| ' + ' | '.join(r) + ' |' for r in new) + nl
tmp = P + '.newcard'; open(tmp, 'w', encoding='utf-8', newline='').write(s); replace(tmp, P); print('added', len(new), 'lines')
