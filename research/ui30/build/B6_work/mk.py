import re,sys
R='D:/ApexOptions/'
old=open(R+'research/ui30/build/static_before/index.html',encoding='utf-8',newline='').read().replace('\r\n','\n')
def sec(key):                                   # a whole old section, by id or class, with the comment removed
    m=re.search(r'  <section [^>]*(?:id|class)="'+key+r'(?: [^"]*)?"[^>]*>.*?</section>',old,re.S); assert m,key
    return m.group(0)
def el(tag,i):
    s=old.index('id="'+i+'"'); s=old.rindex('<'+tag,0,s); d=0
    for m in re.finditer(r'<(/?)'+tag+r'\b',old[s:]):
        d+=-1 if m.group(1) else 1
        if d==0: return old[s:old.index('>',s+m.start())+1]
unhide=lambda t:re.sub(r'(<section[^>]*?) hidden(?=[ >])',r'\1',t,1)
pos='''  <section class="pos is-flat" id="posband" aria-label="Trade details">
    <button type="button" id="posCall" class="pos-call" aria-label="The call for this option. Opens the scores." hidden></button>
    <div id="pos"></div>
    <span id="posann" class="sr-only" aria-live="polite"></span>
  </section>'''
evid=el('div','liveEvidence')
held=el('div','heldcard'); assert held in evid
evid=evid.replace(held+'\n','').replace('<div id="sessionEvidence" hidden>','<div id="sessionEvidence">')
HOW="""<details id="insHow"><summary>How to read this</summary>
            <ul>
              <li><b>Total score</b>: the average of the readings that have something to say, from −100 (against this option) to +100 (for it).</li>
              <li><b>With a trade on</b>: HOLD is +20 or more, AGAINST is −20 or less, SPLIT is in between. <b>With none</b>: TAKE, STAY AWAY, NO CLEAR LEAD. The word waits 10 seconds near a line; the number never waits.</li>
              <li>It is not proven to pick winners, and it buys and sells nothing. The trade’s own exit rules decide.</li>
            </ul>
          </details>"""
METHOD="""<details id="insMethod"><summary>How the six-row score works</summary>
            <p>Six rows share 100 points: average price lines 15, Nifty 50 stocks 20, queue change 30, open interest 12, tested levels 15, seller pressure 8. Each row gives its reading times its points times how much of its data is fresh. What is missing stays out and is shown as uncovered.</p>
            <p>A score needs 75 covered points and visible bids that take the whole quantity. None of the rows has a validated win rate, and related rows can share one market move. The rules row by row, and each change, are in documents 182, 184 and 187.</p>
          </details>"""
evid=evid.replace(el('details','insHow'),HOW).replace(el('details','insMethod'),METHOD)
assert '<span>LIVE scores</span>' in evid and 'see LIVE scores for the Nifty 50' in old
evid=evid.replace('<span>LIVE scores</span>','<span>The six rows (one of the nine readings)</span>')   # 25 Dec: never a second total
proof=el('aside','liveProof')
def fold(i,title,fig,*body):
    return f'''    <details class="fold" id="fold-{i}">
      <summary><b>{title}</b>{fig}</summary>
      <div class="fold-in">
'''+'\n'.join(b.strip('\n') for b in body)+'\n      </div>\n    </details>\n'
g=lambda n:f'<span class="glance" data-glance="{n}"></span>'
f=lambda n:f'<span class="fig" id="fig-{n}"></span>'
prices='''  <section class="tiles" id="marketPrices" aria-label="Market prices">
    <div class="ht ht-fut" title="Nifty futures: bid/ask midpoint">
      <span class="lbl">Nifty futures</span>
      <b id="fut" class="val">—</b>
      <span class="sub"><span id="futchg"></span> <span id="dayrange" class="mist" title="Today's futures high and low"></span></span>
    </div>
'''+el('div','t-ce').replace('  <','    <',1)+'\n    '+el('div','t-pe')+'\n    '+el('div','t-iv')+'\n  </section>'
folds=[
 fold('trade','About this trade',g('agree'),pos,unhide(sec('voicecard')),unhide(sec('tcard')),unhide(sec('agree')),'  '+held.replace(' hidden>','>')),
 fold('evidence','Market evidence',f('evidence'),'  '+evid,sec('heavy').replace('<section class="heavy"','<section class="heavy" id="heavy"')),
 fold('before','Before a trade','<span class="glance"><span data-glance="side">waiting</span> · held up: <span data-glance="hold">waiting</span></span>',sec('swatch'),sec('phold')),
 fold('remarks','Remarks',g('remark'),unhide(sec('cmt'))),
 fold('chart','Futures chart, what the books wait for',f('chart'),sec('trace').replace('<section class="trace"','<section class="trace" id="trace"'),sec('vortex').replace('<section class="vortex"','<section class="vortex" id="vortex"')),
 fold('forecast','Forecast',f('forecast'),sec('labglance').replace('lab-glance"','lab-glance"') if 0 else re.search(r'  <section class="lab-glance".*?</section>',old,re.S).group(0),'  <div id="labif" class="lab-if"></div>',sec('fcsec') if 0 else re.search(r'  <section class="forecast".*?</section>',old,re.S).group(0)),
 fold('ind','Indicators',g('ind'),sec('indc'),sec('indb')),
 fold('money','Option money and walls',g('money'),sec('mmap'),sec('oimap').replace('<section class="oimap"','<section class="oimap" id="oimap"'),sec('ladder').replace('<section class="ladder"','<section class="ladder" id="ladder"')),
 fold('straddle','Straddle watch',f('straddle'),sec('straddle').replace('<section class="straddle"','<section class="straddle" id="straddle"')),
 fold('books','Other books',g('shadow'),sec('shadow'),sec('books').replace('<section class="books"','<section class="books" id="comparison"')),
 fold('ideas','Ideas board',f('ideas'),sec('ideas').replace('<section class="ideas"','<section class="ideas" id="ideas"')),
 fold('prices','Market prices',f('prices'),prices),
 fold('system','System and events',f('system'),'  '+proof,'  <p class="small"><small id="lat">—</small> <small id="dhealth" class="dhealth"></small></p>',sec('tape').replace('<section class="tape"','<section class="tape" id="tape"')),
]
E1=lambda i:el('div',i)
def under(tile,sub,line):
    # a small line that hangs under a header tile (the futures' high and low, the VIX word): the tile's last child
    a='<span class="sub" id="%s"></span>'%sub; assert tile.count(a)==1,sub
    return tile.replace(a,a+'\n    '+line)
head='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ApexOptions</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Chakra+Petch:wght@400;500;600;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
'''+''.join(f'<link rel="stylesheet" href="/static/{x}.css">\n' for x in ('style','panel-state','twins','insights','session-panel','live-card','score-trail'))+'''</head>
<body>
<!-- 25 Dec 2026: one screen, one score (docs/188). The order below is the same with a trade on and with none:
     live card, nine tiles, three small cards, today's trades, lights, one remark, accounts, then closed folds. -->
<header class="bar">
  <div class="bar-top">
  <div class="mark"><span class="tri" aria-hidden="true"></span><em id="mode">paper</em></div>
'''+'  '+under(E1('t-spot').replace('<span class="lbl">Spot</span>','<span class="lbl">Nifty</span>').replace(' The champion book trades on this number.',''),'spotsub','<span class="hunder" id="hdrange" title="Nifty futures: the high and the low of today. The futures usually stand above the index."></span>')+'''
  '''+under(E1('t-vix').replace(' The tile turns from violet to magenta and pulses as fear rises.',''),'vixsub','<span class="hunder" id="vixchg"></span>')+'''
  <nav class="jumps" aria-label="Dashboard">
    <span class="links">
    <a href="#liveCard">Trade</a>
    <a href="#sessionTrades">Trades</a>
    <a href="#liveAccounts">Accounts</a>
    <a href="#marketEvidence" id="jumpScores" aria-controls="marketEvidence">Scores</a>
    <a href="#voicecard">Decision</a>
    <a href="#fcsec">Forecast</a>
    </span>
    <select id="liveJump" aria-label="Jump to a dashboard panel or change the view" hidden><option value="">Panels</option></select>
  </nav>
  '''+re.sub(r'\s*<svg class="ring".*?</svg>','',E1('t-clock'),flags=re.S)+'''
  <div class="money">
    <span class="m-label" id="caplabel">Paper capital</span>
    <b id="cap">—</b>
    <span id="daypnl"></span>
  </div>
  <div class="health" id="health" title="feed health"><i id="dot"></i><span id="feed">—</span></div>
  '''+el('button','snd')+'''
  </div>
  <!-- always there and always the same height, so nothing moves: the red warning, the laptop's note, then the BOUGHT / SOLD line -->
  <div class="strip" id="strip">
    <div id="stale" class="stale-banner" role="alert" hidden></div>
    <div id="laptopalert" class="laptopalert" role="alert" hidden></div>
    <div class="tradeflash" id="tradeflash" role="alert" aria-live="assertive" hidden></div>
  </div>
</header>

<main>
  <section id="liveCard" class="live-card" aria-label="Live trade"></section>
  <section id="liveTiles" aria-label="The nine readings"></section>
  <section id="liveSmall" aria-label="Today, levels and market"></section>

'''+re.sub(r'<thead>.*?</thead>','<thead><tr><th>Bought → sold</th><th>Book</th><th>Option</th><th class="r">Result</th><th>Why it sold</th></tr></thead>',re.search(r'  <section class="trades".*?</section>',old,re.S).group(0),flags=re.S)+'''
  <section id="lights" class="lights" aria-label="Lights"></section>
  <section id="oneRemark" class="one-remark" aria-label="Latest remark"></section>
  <section id="liveAccounts" aria-label="Paper accounts" hidden></section>

  <!-- Closed folds: nothing the owner asked for was deleted. Each title carries one live figure (folds.js, panels.js). -->
  <div id="folds">
'''+''.join(folds)+'''  </div>
</main>
<svg class="sr-only" id="oldring" viewBox="0 0 46 46" aria-hidden="true"><circle id="ringarc" cx="23" cy="23" r="19" stroke-dasharray="119.4" stroke-dashoffset="119.4"></circle><text id="ringtxt" x="23" y="23"></text></svg>
'''
S=['book-names','insight-levels','insight-stocks','insight-flows','insight-model','insight-extremes','session-panel','insights']
S2=['dashboard-health','app','commentary','voice','panels']
D=['held','score-trail','live-card','folds']
tail='<script src="/static/book-names.js"></script>\n<script src="/static/panel-state.js"></script>\n'+''.join(f'<script src="/static/{x}.js" defer></script>\n' for x in S[1:])+''.join(f'<script src="/static/{x}.js"></script>\n' for x in S2)+''.join(f'<script src="/static/{x}.js" defer></script>\n' for x in D)+'</body>\n</html>\n'
new=(head+tail).replace('see LIVE scores for the Nifty 50','all fifty are under Fifty stocks, above')
# Keep session records visible when quote-dependent content closes.
new=new.replace('<div id="insContent">','''<div id="srDay" role="region" aria-label="Support and resistance · daily high and low"></div>
        <div id="insContent">
          <div id="insSignal" role="group" aria-label="Direction, coverage, chart setup and exit depth"></div>''')
new=new.replace('<p>A score needs 75 covered points and visible bids that take the whole quantity. None of the rows has a validated win rate, and related rows can share one market move. The rules row by row, and each change, are in documents 182, 184 and 187.</p>',
    '<p>The evidence grade needs 75 covered points and verified quote, size and flow inputs. Net votes for the stronger side must exceed the other side by more than three to one. '
    'At least 35% of the directional weight must survive each of two separate checks. We remove the strongest source group, then independently test the worst missing evidence. '
    'Each margin uses at least 30 points as its denominator. AVWAP and tested levels form one group. Open interest and seller pressure form another. Stocks and queue each stand alone.</p>\n'
    '            <p>Well supported means the balance favours this option. Poorly supported means it opposes this option. Neither label confirms a candle, guarantees an exit or estimates a win rate. '
    'Check setup and exit depth separately. Each chart reserves half its budget for support and half for resistance. The original strict check remains available below.</p>')
# Keep accessible names, section headings and the Panels menu in sync.
for before, after in [
  ('<section class="trades" id="sessionTrades" aria-label="Paper trades">', '<section class="trades" id="sessionTrades" aria-label="Today\'s paper trades">'),
  ('<section class="heavy" id="heavy" aria-label="Heavyweights">', '<section class="heavy" id="heavy" aria-label="Heavyweights, last 15 seconds">'),
  ('<section class="trace" id="trace" aria-label="Futures trace">', '<section class="trace" id="trace" aria-label="Futures, last 5 minutes">'),
  ('<section class="vortex" id="vortex" aria-label="Trigger">', '<section class="vortex" id="vortex" aria-label="What the two live books wait for">'),
  ('<section class="indb" id="indb" aria-label="Indicator breaches">', '<section class="indb" id="indb" aria-label="Indicator breaches and setups">'),
  ('<section class="mmap" id="mmap" aria-label="Open-interest money map">', '<section class="mmap" id="mmap" aria-label="OI money map">'),
  ('<section class="oimap" id="oimap" aria-label="Open interest map">', '<section class="oimap" id="oimap" aria-label="Where the walls are">'),
  ('<section class="ladder" id="ladder" aria-label="Hero contracts">', '<section class="ladder" id="ladder" aria-label="Ten hero contracts">'),
  ('<section class="shadow" id="shadow" aria-label="Shadow books">', '<section class="shadow" id="shadow" aria-label="Shadow books today">'),
  ('<section class="books" id="comparison" aria-label="Parallel books">', '<section class="books" id="comparison" aria-label="Comparison books">'),
  ('<section class="cmt" id="cmt" aria-label="Live-trade commentary">', '<section class="cmt" id="cmt" aria-label="Remarks">'),
  ('<aside id="liveProof" aria-label="Dashboard status">', '<aside id="liveProof" aria-label="System and events: status">'),
  ('<div class="heldcard" id="heldcard" role="group" aria-label="Held trade · factor changes">', '<div class="heldcard" id="heldcard" role="group" aria-label="The six market readings, at entry and now">'),
  ('<span class="atmw">ATM </span>CE ', '<span class="atmw">ATM </span>CALL '),
  ('<span class="atmw">ATM </span>PE ', '<span class="atmw">ATM </span>PUT '),
  ('aria-label="Conductor books compared with the trade"', 'aria-label="Live books compared with the trade"'),
  ('<span id="shhint"></span>', '<a class="shadow24-link" href="/shadow-24" target="_blank" rel="noopener">Compare 24 after costs ↗</a><span id="shhint"></span>'),
]:
    assert new.count(before)==1, before
    new=new.replace(before,after)
# 28 Dec 2026 (docs/218-220): header quote strip, S/R ledger and shadow book, seven-column ledger, new css and scripts
for before,after in [
  ('<link rel="stylesheet" href="/static/score-trail.css">',
   '<link rel="stylesheet" href="/static/score-trail.css">\n<link rel="stylesheet" href="/static/trade-history.css">\n<link rel="stylesheet" href="/static/quotes.css">\n<link rel="stylesheet" href="/static/sr-view.css">\n<link rel="stylesheet" href="/static/sr-paper.css">'),
  ("     live card, nine tiles, three small cards, today's trades, lights, one remark, accounts, then closed folds. -->",
   "     live card, support and resistance, nine tiles, three small cards, today's trades, lights, one remark, accounts, then closed folds. -->"),
  ('  <button id="snd" aria-pressed="false" title="Game-style cues when the champion buys, sells (win / loss) and when the day is learned. Nothing else makes a sound.">Sound off</button>\n  </div>',
   '  <button id="snd" aria-pressed="false" title="Game-style cues when the champion buys, sells (win / loss) and when the day is learned. Nothing else makes a sound.">Sound off</button>\n  </div>\n  <div class="quote-strip" role="group" aria-label="Nifty futures and at-the-money premiums. Last traded prices and the Nifty support and resistance score.">\n    <span title="Nifty futures last traded price. Basis is futures minus spot when both feeds have recent packets.">\n      <small>Nifty futures</small><b id="topFut">—</b><span id="topFutInfo">Awaiting price</span>\n    </span>\n    <span><small>ATM strike</small><b id="topStrike">—</b><span id="topExpiry">Expiry pending</span></span>\n    <span title="At-the-money call last traded price. Bid and ask are from the latest received packet, not guaranteed fills.">\n      <small>ATM CE <em id="topCEHeld" hidden>Held</em></small><b id="topCE">—</b><span id="topCEInfo">Awaiting price</span>\n    </span>\n    <span title="At-the-money put last traded price. Bid and ask are from the latest received packet, not guaranteed fills.">\n      <small>ATM PE <em id="topPEHeld" hidden>Held</em></small><b id="topPE">—</b><span id="topPEInfo">Awaiting price</span>\n    </span>\n    <a id="topSRJump" href="#srHistory" data-state="waiting" title="Nifty support and resistance score. Jump to the five most positive and five most negative readings and the daily extremes.">\n      <small>Nifty S/R</small><b id="topSR">—</b><span id="topSRInfo">Awaiting score</span>\n    </a>\n  </div>'),
  ('  <section id="liveCard" class="live-card" aria-label="Live trade"></section>',
   '  <section id="liveCard" class="live-card" aria-label="Live trade"></section>\n  <section id="srHistory" tabindex="-1" aria-label="Support and resistance · ranked scores" data-state="waiting">\n    <div class="sr-ledger">\n      <div class="sr-heading">\n        <h2 id="srHistoryTitle">Support &amp; resistance · ranked scores</h2>\n        <span id="srCoverage"></span>\n        <span id="srHistoryState">Waiting for data</span>\n      </div>\n      <div class="sr-pair">\n        <div class="sr-track" data-side="support">\n          <h3>Highest 5 scores · Support (+) <span id="srSupportsCount">0 of 5</span></h3>\n          <table id="srSupports" aria-describedby="srReadingsKey">\n            <caption class="sr-only">Five most positive Nifty scores. Strongest first. Prices belong to the first observation of that score.</caption>\n            <thead><tr>\n              <th scope="col">S/R score</th><th scope="col">Time · IST</th><th scope="col">Nifty spot</th>\n              <th scope="col">Futures</th><th scope="col">Fut. level</th><th scope="col">Strength</th>\n            </tr></thead>\n            <tbody></tbody>\n          </table>\n          <div class="sr-wait" id="srSupportsWait">Waiting for a positive score.</div>\n        </div>\n        <div class="sr-track" data-side="resistance">\n          <h3>Lowest 5 scores · Resistance (−) <span id="srResistancesCount">0 of 5</span></h3>\n          <table id="srResistances" aria-describedby="srReadingsKey">\n            <caption class="sr-only">Five most negative Nifty scores. Strongest first. Prices belong to the first observation of that score.</caption>\n            <thead><tr>\n              <th scope="col">S/R score</th><th scope="col">Time · IST</th><th scope="col">Nifty spot</th>\n              <th scope="col">Futures</th><th scope="col">Fut. level</th><th scope="col">Strength</th>\n            </tr></thead>\n            <tbody></tbody>\n          </table>\n          <div class="sr-wait" id="srResistancesWait">Waiting for a negative score.</div>\n        </div>\n      </div>\n      <div id="srHistoryEmpty">Waiting for the first measured S/R score.</div>\n      <div id="srReadingsKey">\n        <span id="srRankClock">09:15 – 15:00 IST</span>\n        <span>First time at each score</span>\n        <span>Strength out of 100</span>\n        <span>— missing, stale or clock ahead</span>\n        <details><summary>How to read</summary>\n          <p>The highest positive and lowest negative Nifty scores are ranked separately, after 09:15 and before 15:00 IST. Each distinct score counts once, with its first timestamp, spot and futures. A zero belongs to neither list. The current score above continues updating after the rankings freeze.</p>\n          <p>The optional futures level and its strength describe the tested support or resistance at that moment. Options can also contribute, even when the futures level is unavailable. The signed score combines futures and option premium evidence from −100 to +100. Coverage shows how much of the 15 available points has evidence. A strong score with little coverage contributes very little. None of these numbers is a win probability.</p>\n          <p>After the 15:30 cash close only verified, unexpired derivatives can update the score. Spot then stays blank. Only observed scores count. Missing data can hide an extreme. Times describe the observations received by the displayed source.</p>\n        </details>\n      </div>\n    </div>\n    <div id="srDay" class="sr-front" role="region" aria-label="Support and resistance · daily high and low">S/R · Waiting for an eligible reading between 09:15 and 15:00 IST</div>\n  </section>\n  <section id="srPaper" aria-label="S/R shadow book">S/R shadow · Waiting for session observer</section>'),
  ('    <div class="tt-scroll"><table id="tt"><thead><tr><th>Bought → sold</th><th>Book</th><th>Option</th><th class="r">Result</th><th>Why it sold</th></tr></thead><tbody></tbody></table></div>',
   '    <div class="tt-scroll"><table id="tt"><thead><tr><th scope="col">Bought → sold · IST</th><th scope="col">Book &amp; outcome</th><th scope="col">Contract</th><th scope="col">Buy → sell</th><th scope="col">Observed premium</th><th scope="col" class="r">Result</th><th scope="col">Exit &amp; details</th></tr></thead><tbody></tbody></table></div>'),
  ('        <div id="srDay" role="region" aria-label="Support and resistance · daily high and low"></div>',
   '        <a class="sr-jump" href="#srDay">S/R daily high and low ↑</a>'),
  ('    <div class="ht ht-fut" title="Nifty futures: bid/ask midpoint">',
   '    <div class="ht ht-fut" title="Nifty futures · last traded price">'),
  ('<script src="/static/insight-extremes.js" defer></script>',
   '<script src="/static/insight-extremes.js" defer></script>\n<script src="/static/sr-history.js" defer></script>\n<script src="/static/sr-view.js" defer></script>\n<script src="/static/sr-paper-view.js" defer></script>'),
]:
    assert new.count(before)==1, before
    new=new.replace(before,after)
# 28 Dec evening: the live account's record in three lines, above the card (owner's request)
for before,after in [
  ('<link rel="stylesheet" href="/static/sr-paper.css">',
   '<link rel="stylesheet" href="/static/sr-paper.css">\n<link rel="stylesheet" href="/static/evolution.css">'),
  ('  <section id="liveAccounts" aria-label="Paper accounts" hidden></section>',
   '  <section id="liveAccounts" aria-label="Paper accounts" hidden></section>\n  <section id="evolution" class="panel" aria-label="Progress"></section>'),
  ('  <section id="liveCard" class="live-card" aria-label="Live trade"></section>',
   '  <div id="recordStrip" class="record-strip" aria-label="Live account record" hidden></div>\n  <section id="liveCard" class="live-card" aria-label="Live trade"></section>'),
  ('<script src="/static/dashboard-health.js"></script>',
   '<script src="/static/dashboard-health.js"></script>\n<script src="/static/record-strip.js" defer></script>\n<script src="/static/evolution.js" defer></script>'),
]:
    assert new.count(before)==1, before
    new=new.replace(before,after)
ids=lambda t:re.findall(r'\sid="([^"]+)"',t)
a,b=ids(old),ids(new)
print('before',len(a),'after',len(b),'lost',sorted(set(a)-set(b)),'dupes',{x for x in b if b.count(x)>1},'added',sorted(set(b)-set(a)))
if len(sys.argv)>1: open(sys.argv[1],'w',encoding='utf-8',newline='').write(new.replace('\n','\r\n'))
