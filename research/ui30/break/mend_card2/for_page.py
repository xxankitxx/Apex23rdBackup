"""For the mender of the page (apex/static/app.js is not the card mender's file). One replacement, exact.
   py -3.13 for_page.py ROOT        ROOT: a tree with apex/static/app.js (try it on a copy first). Line endings are kept.

K5-2, the first look before buying starts. The card (live-card.js, installed 25 Dec night) prints "Buys from 09:25" at the right of its
second row when the trade view carries `buysFrom`; without the field it says "Not buying now", as before. The time is the engine's own
entry_window (the header chip "buys from 09:25" reads the same field), so no clock time is written into the card.

What the owner sees after this replacement: before 09:25 the card says "Buys from 09:25" where it says "Not buying now" today.
From 09:25 on the field is null and the card says "Buys until 14:45" as now.

A case for tests/mend_page_25dec.cjs (the names there may differ):
   the trade view of a publication with now "... 09:16:00" and entry_window "09:25-15:15" has buysFrom "09:25" and buysOpen false;
   with now "... 09:25:00" it has buysFrom null.
"""
import sys

OLD = '    v.buysOpen = v.buysUntil ? clock >= from && clock < hms(v.buysUntil) && !bo.on && !frozen : null;\n'
NEW = OLD + '    v.buysFrom = v.buysUntil && clock < from ? (s.entry_window || ENTRY_WINDOW).split("-")[0] : null;      // before buying starts: the time it starts, for the card\n'

if __name__ == '__main__':
    p = sys.argv[1].rstrip('/\\') + '/apex/static/app.js'
    b = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in b; s = b.replace('\r\n', '\n')
    assert s.count(OLD) == 1, 'the old line stands %d times' % s.count(OLD)
    s = s.replace(OLD, NEW)
    open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8')); print('app.js: buysFrom added to the trade view')
