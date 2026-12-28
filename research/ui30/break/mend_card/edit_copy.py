"""My changes to the card as exact replacements, so they can be read and repeated. py -3.13 edit_copy.py ROOT   (ROOT = the copy, or D:/ApexOptions)"""
import sys, os
R = sys.argv[1].rstrip('/')
def sub(rel, pairs):
    p = os.path.join(R, rel); s = open(p, encoding='utf-8', newline='').read()
    for a, b in pairs:
        if b in s: continue                                      # already there
        assert s.count(a) == 1, (rel, s.count(a), a[:90])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)
JS = 'apex/static/live-card.js'
sub(JS, [
 # K2-1: nothing has arrived yet is not "No trade open", "NOT BOUGHT", "Live"
 ("    const m = { status: done && !shut ? 'sold' : st };\n",
  "    // Nothing has arrived yet (the page just opened, or its first publication was refused as too old): whether a trade is open is not known.\n"
  "    const blank = !v?.held && v?.at == null && (!t || t.at == null && t.state === 'waiting'), m = { status: done && !shut ? 'sold' : st };\n"),
 (": done ? '■ SOLD' : '○ NOT BOUGHT';", ": done ? '■ SOLD' : blank ? '○ NOT KNOWN YET' : '○ NOT BOUGHT';"),
 (": held ? 'Trade open' : shut ? 'Market closed' : 'No trade open';", ": held ? 'Trade open' : shut ? 'Market closed' : blank ? 'Waiting for data' : 'No trade open';"),
 (": !t && !v ? 'WAITING' : tGone ?", ": blank ? 'WAITING' : tGone ?"),
 ("m.skips = { count: num(t?.skippedN) ? t.skippedN : list2.length, rows:", "m.skips = { none: blank ? DASH : 'None', count: num(t?.skippedN) ? t.skippedN : list2.length, rows:"),
 ("put(a, k ? k.head : i ? '' : 'None');", "put(a, k ? k.head : i ? '' : m.skips.none);"),
 ("    m.small = small(v, t, held, done, shut, m.leg);\n", "    m.small = small(v, t, held, done, shut, m.leg, blank, c.vAge);\n"),
 ("  function small(v, t, held, done, over, on) {\n", "  function small(v, t, held, done, over, on, blank, vAge) {\n"),
 ("text: r && num(r.rs) ? rs(r.rs) : 'None yet today',", "text: r && num(r.rs) ? rs(r.rs) : blank ? 'Waiting' : 'None yet today',"),
 # K2-1, the rest: no count of answers and no "after the buy" while nothing is known
 ("m.count = s && num(s.answered) && num(s.possible) ?", "m.count = blank ? '' : s && num(s.answered) && num(s.possible) ?"),
 ("!held && !done && HELD_ONLY.has(id) ? 'after the buy'", "!held && !done && !blank && HELD_ONLY.has(id) ? 'after the buy'"),
 # 137: without a trade, what getting in and out of the candidate now would cost (the score's own figure), in the place of "No money in a trade"
 ("M.c = wait ? 'No money in this yet' : 'No money in a trade'; M.d = dayBack(t);",
  "const io = !wait && !blank && mine && vs === 'live' && num(v.cost?.inOut) && v.cost.inOut > 0 ? v.cost : null;\n"
  "      M.c = wait ? 'No money in this yet' : io ? 'Buying and selling now costs about ₹' + inr.format(Math.round(io.inOut)) : blank ? '' : 'No money in a trade'; M.d = dayBack(t);"),
 # K2-8: the line about the stocks is as old as the score it came with; said from 10 s on, as for the levels beside it
 ("    const stock = over ? '' : txt(v?.stocks?.line), orders = over ? '' : txt(v?.queue?.line), long = stock.length > 40, two = stock.length > 60;\n",
  "    const stock = over ? '' : txt(v?.stocks?.line), orders = over ? '' : txt(v?.queue?.line), long = stock.length > 40, two = stock.length > 60;\n"
  "    const sAge = num(v?.stocks?.ageMs) ? v.stocks.ageMs / 1000 : vAge, stale = stock && !/^(Waiting|Cash market closed)/.test(stock) && num(sAge) && sAge >= LIM.say ? ' · ' + ago(sAge) + ' old' : '';   // its own age when the score gives it, else the score's\n"),
 ("leg(v) !== on ? ' FOR ' + leg(v) : ''), text: over ? 'Market reading ended' : stock || 'Waiting for the stocks',", "leg(v) !== on ? ' FOR ' + leg(v) : '') + stale, text: over ? 'Market reading ended' : stock || 'Waiting for the stocks',"),
 # K2-9: one stop of the data, one age in the money box
 ("      if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.tag) M.c += ' · ' + ago(q.ageMs / 1000) + ' old';\n",
  "      // One stop of the data, one age in this box: the price's, beside PROFIT NOW. The bids say their own only beside a fresh price, or when they are much older than it.\n"
  "      if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.tag && !(tTag && q.ageMs / 1000 - tAge < LIM.say)) M.c += ' · ' + ago(q.ageMs / 1000) + ' old';\n"),
 # K5-8: after the close the day stands big, the last trade under it
 ("    } else if (done) {\n      M.label = 'RESULT AFTER CHARGES';",
  "    } else if (done && shut && num(t.today?.rs)) {      // after the close the day is the figure; the last trade stands under it and in the list\n"
  "      M.label = 'TODAY AFTER CHARGES'; show(t.today.rs); M.b = won(t); M.c = num(t.netRs) ? 'Last trade ' + rs(t.netRs) : ''; M.d = dayBack(t);\n"
  "    } else if (done) {\n      M.label = 'RESULT AFTER CHARGES';"),
 # 151: under the pointer on PAID, how the price of the purchase was found
 ("    m.rail = held ? rail(t, mine ? v.cost?.even : null, net3) : null;\n",
  "    m.rail = held ? rail(t, mine ? v.cost?.even : null, net3) : null;\n"
  "    const k0 = held && mine ? v.cost : null;\n"
  "    m.paidTip = !k0 || typeof k0.est !== 'boolean' ? '' : k0.est ? 'PAID is an estimate: not the order book’s prices for the whole quantity.' : 'PAID: the order book’s prices for the whole quantity.';\n"),
 ("put(labels[i], q ? q.text : ''); css(marks[i],", "put(labels[i], q ? q.text : ''); tip(labels[i], q && q.k === 'PAID' ? m.paidTip || '' : ''); css(marks[i],"),
])
print('ok', R)
