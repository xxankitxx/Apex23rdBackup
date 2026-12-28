"""The second mender of the card: every change as an exact replacement, item by item, in the order they were made.
   py -3.13 edits.py ROOT tests 1      the changed and new expectations of item 1 (they fail before the mend)
   py -3.13 edits.py ROOT page 1       the mend of item 1
ROOT: a tree with apex/static and tests (my copy). Each old text must stand exactly once; line endings are kept (tests/mend_25dec.cjs is CRLF)."""
import sys

LC, CSS, ST, SCSS = 'apex/static/live-card.js', 'apex/static/live-card.css', 'apex/static/score-trail.js', 'apex/static/score-trail.css'
T1, T2 = 'tests/live_card_25dec.cjs', 'tests/mend_25dec.cjs'
MARK = "// ---- the line of the score\n"          # new cases of the card go in before this line of tests/mend_25dec.cjs
PAGE, TESTS = {}, {}

# ---- 1  K5-2 (A): the first look. Before the open, and until the first total of the day with enough answers.
PAGE[1] = [
 (LC, "    const blank = !v?.held && v?.at == null && (!t || t.at == null && t.state === 'waiting'), m = { status: done && !shut ? 'sold' : st };\n",
      "    const blank = !v?.held && v?.at == null && (!t || t.at == null && t.state === 'waiting'), m = { status: done && !shut ? 'sold' : st };\n"
      "    // Before the open, and after it until the first total of the day with enough answers (c.first, kept by control), there is no option and no\n"
      "    // total to read: one answer of six, another option every few seconds, an old total of before the open. Option, total and tiles wait together.\n"
      "    const pre = st === 'flat' && !blank && /not open yet/.test(txt(t?.why)), early = pre || st === 'flat' && !blank && c.first === false, v0 = v; if (early) v = null;\n"),
 (LC, ": shut ? 'Market closed' : blank ? 'Waiting for data' : 'No trade open';", ": shut ? 'Market closed' : blank ? 'Waiting for data' : pre ? 'Market not open yet' : 'No trade open';"),
 (LC, "      leg(o) ? 'best candidate' : shut ? '' : 'waiting for a candidate';", "      leg(o) ? 'best candidate' : shut || pre ? '' : early ? 'waiting for the first answers' : 'waiting for a candidate';"),
 (LC, ": shut ? '' : t?.buysOpen === false ? 'Not buying now' :", ": shut ? '' : txt(t?.buysFrom) ? 'Buys from ' + txt(t.buysFrom) : t?.buysOpen === false ? 'Not buying now' :"),
 (LC, "    const vs = !v ? 'waiting' : state(v.state), hard =", "    const vs = pre || !v0 ? 'waiting' : state(v0.state), hard ="),
 (LC, "mine && num(v.answered) && num(v.possible) ? `${v.answered} of ${v.possible} answered` : '';",
      "mine && num(v.answered) && num(v.possible) ? `${v.answered} of ${v.possible} answered` : early && vs === 'live' && !v0.held && num(v0.answered) && num(v0.possible) ? `${v0.answered} of ${v0.possible} answered` : '';"),
 (LC, "    m.other = o2 ? {", "    m.other = o2 && !early ? {"),
 (LC, ": { leg: '', text: DASH, more: shut ? '' : 'waiting', tone: 'none' };", ": { leg: '', text: DASH, more: shut || early ? '' : 'waiting', tone: 'none' };"),
 (LC, "    m.small = small(v, t, held, done, shut, m.leg, blank, c.vAge);", "    m.small = small(pre ? null : v0, t, held, done, shut, m.leg, blank, c.vAge);      // the levels and the market stay while the total waits"),
 (LC, "    const bad = tHard || hard, pause =", "    const bad = tHard || hard || pre && tAge > LIM.old, pause ="),      # before the open the light goes by the trade view, whose words stand there
 (LC, ": pause ? 'PAUSED' : blank ? 'WAITING' :", ": pause ? 'PAUSED' : blank || early && !pre && vs !== 'live' ? 'WAITING' :"),
 (LC, "let points = { key: '', by: {} }, other = null;", "let points = { key: '', by: {} }, other = null, first = false;"),
 (LC, "      const at = secs(v?.at), mine = live && !!v && v.held && (!t || same(v, t));\n",
      "      const at = secs(v?.at), mine = live && !!v && v.held && (!t || same(v, t));\n"
      "      // The first total of the day with enough answers: until it has come the flat card waits (model: early). A tab left open over the night starts anew.\n"
      "      if (st === 'flat' && /not open yet/.test(txt(t?.why))) first = false; else if (st !== 'flat' || v && !v.held && num(v.total) && enough(v) && state(v.state) === 'live') first = true;\n"),
 (LC, "points: points.by, names: root.ApexBooks, now,", "points: points.by, first, names: root.ApexBooks, now,"),
]
TESTS[1] = [
 (T2, MARK,
  "test('K5-2 before the open the card shows no option, no total, no points and no OLD: it says that the market is not open yet',()=>{\n"
  "  const pre={...RIG.flat({skipped:[],today:{rs:0,won:0,lost:0}}),state:'none',why:'the market is not open yet',buysOpen:false};\n"
  "  const one=RIG.view([.3,null,null,null,null,null,null,null,null],{held:false,state:'paused',ageMs:48000});          // one answer of six, as on 24 December at 09:10\n"
  "  for(const v of [one,{...one,state:'old',ageMs:400000},STATES.flat[0],null]){const m=ctl().step(v,pre).m;\n"
  "    A.deepEqual([m.name,m.own,m.leg,m.lots,m.total,m.alt,m.word,m.count,m.fresh,m.shows,m.plus],['Market not open yet','○ NOT BOUGHT','No option yet','','–','WAITING','','','Live','none',null]);\n"
  "    A.ok(m.tiles.every(q=>q.text==='–'&&!/old/.test(q.sub)));A.deepEqual([m.other.text,m.other.more,m.time,m.skips.rows[0].why],['–','','Not buying now','the market is not open yet']);A.equal(m.small[2].text,'Waiting for the stocks');}\n"
  "  A.equal(ctl().step(one,{...pre,buysFrom:'09:25'}).m.time,'Buys from 09:25');          // a time only when the trade view carries it\n"
  "  const o=ctl();A.equal(o.step(one,pre,0).m.fresh,'Live');A.equal(o.step(one,pre,70).m.fresh,'OLD');          // the trade view itself stopped: its words are old, and the light says so\n"
  "  A.match(fs.readFileSync(path.join(S,'app.js'),'utf8'),/v\\.why = pre \\? \"the market is not open yet\"/);          // the words the card knows the state by are the trade view's own\n"
  "});\n"
  "test('K5-2 after the open option, total and tiles wait together for the first total with enough answers; levels and market stay; then the card is as ever',()=>{\n"
  "  const c=ctl(),open=RIG.flat({buysOpen:false}),two=RIG.view([.3,null,null,.5,null,null,null,null,null],{held:false,at:T+1});\n"
  "  let m=c.step(two,open,1).m;A.deepEqual([m.name,m.leg,m.lots,m.total,m.alt,m.count,m.shows,m.fresh],['No trade open','No option yet','waiting for the first answers','–','WAITING','2 of 6 answered','none','Live']);\n"
  "  A.ok(m.tiles.every(q=>q.text==='–'));A.equal(m.other.text,'–');A.equal(m.small[1].text,'▲ 40 to 25,450 · ▼ 10 to 25,400');A.match(m.small[2].text,/of Nifty seen/);A.equal(m.small[2].label,'MARKET FOR 25500 PUT');\n"
  "  m=ctl().step({...two,state:'old',ageMs:346000},open,1).m;A.deepEqual([m.fresh,m.count,m.total,m.alt],['WAITING','','–','WAITING']);          // the score of before the open, still there in the first seconds\n"
  "  m=c.step({...STATES.flat[0],at:T+9},open,9).m;A.deepEqual([m.leg,m.total,m.count,m.shows],['25500 PUT',STATES.flat[0].shown,'6 of 6 answered','now']);\n"
  "  m=c.step({...two,at:T+12},open,12).m;A.deepEqual([m.leg,m.total,m.word],['25500 PUT',two.shown,'TOO FEW ANSWERS']);          // later in the day a thin total is shown as it is\n"
  "  A.equal(c.step(two,{...open,state:'none',why:'the market is not open yet'},13).m.total,'–');A.equal(c.step({...two,at:T+20},open,20).m.total,'–');          // a tab left open over the night starts anew\n"
  "  const h=ctl();h.step(...STATES.for,0);A.equal(h.step({...two,at:T+700},open,3).m.total,two.shown);          // after a trade the day is long begun\n"
  "});\n" + MARK),
]

# ---- 2  K2-13 (B): "· 3 s old" beside "If sold now" came and went on a healthy page. Its age is said from 6 s.
PAGE[2] = [
 (LC, "const LIM = Object.freeze({ tag: 3, old: 60, say: 10, save: 5 });        // seconds",
      "const LIM = Object.freeze({ tag: 3, old: 60, say: 10, save: 5, bids: 6 });        // seconds. bids: on a healthy page the bids carry exchange stamps 3 to 5 s old"),
 (LC, "      // One stop of the data, one age in this box: the price's, beside PROFIT NOW. The bids say their own only beside a fresh price, or when they are much older than it.\n"
      "      if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.tag && !(tTag",
      "      // One stop of the data, one age in this box: the price's, beside PROFIT NOW. The bids say their own only beside a fresh price, or when they are much older than it,\n"
      "      // and only from 6 s: at 3 s the words came and went every second.\n"
      "      if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.bids && !(tTag"),
]
TESTS[2] = [
 (T2, "test('K3-4 its age is said from 3 seconds on, as everywhere on the page',()=>{const c=ms=>ctl().step({...STATES.for[0],sale:{net:2190,units:715,of:715,ageMs:ms}},RIG.trade()).m.money.c;A.doesNotMatch(c(2900),/ s old$/);A.match(c(3100),/ · 3 s old$/);});",
      "test('K3-4, K2-13 its age is said from 6 seconds on: the bids are 3 to 5 s old on a healthy page, and at 3 s the words came and went',()=>{const c=ms=>ctl().step({...STATES.for[0],sale:{net:2190,units:715,of:715,ageMs:ms}},RIG.trade()).m.money.c;for(const ms of [900,3100,4900,5900])A.doesNotMatch(c(ms),/ s old$/,ms+'');A.match(c(6100),/ · 6 s old$/);A.match(c(14000),/ · 14 s old$/);});"),
]

# ---- 3  K5-3 (B): the pill near an exit says what happens there and at which price.
PAGE[3] = [
 (LC, "    m.near = held && t?.near === 'stop' ? locked(t) ? 'lock' : 'stop' : held && t?.near === 'target' ? 'target' : '';\n",
      "    m.near = held && t?.near === 'stop' ? locked(t) ? 'lock' : 'stop' : held && t?.near === 'target' ? 'target' : '';\n"
      "    // What happens there, and at which price. A Nifty level is named as one: the option's price at it is only an estimate.\n"
      "    const exit = !m.near ? '' : m.near === 'target' ? num(t.target) ? (onNifty(t) ? 'NIFTY ' : '') + px(t.target) : num(t.targetNifty) ? 'NIFTY ' + px(t.targetNifty) : '' : !num(t.stop) ? '' : onNifty(t) ? 'NIFTY ' + px(t.stop) : t.stopEst && num(t.stopNifty) ? 'NIFTY ' + px(t.stopNifty) : px(t.stop);\n"
      "    m.nearText = !m.near ? '' : { stop: '⚠ NEAR STOP', lock: '◆ PROFIT LOCKED', target: '◎ NEAR TARGET' }[m.near] + (exit ? ' · SELLS AT ' + exit : '');\n"),
 (LC, "      put(N.near, m.near === 'stop' ? '⚠ NEAR STOP' : m.near === 'lock' ? '◆ NEAR PROFIT LOCK' : m.near === 'target' ? '◎ NEAR TARGET' : '');", "      put(N.near, m.nearText);"),
]
TESTS[3] = [
 (T2, MARK,
  "test('K5-3 the pill near an exit says what happens there and at which price',()=>{\n"
  "  const near=o=>ctl().step(STATES.for[0],RIG.trade(o)).m.nearText;\n"
  "  A.equal(near({near:'stop',paid:154.06,now:143.65,stop:138.65}),'⚠ NEAR STOP · SELLS AT 138.65');A.equal(ctl().step(...STATES.lock).m.nearText,'◆ PROFIT LOCKED · SELLS AT 167.76');\n"
  "  A.equal(near({near:'target',target:null,targetNifty:25312.55,niftyToTarget:12}),'◎ NEAR TARGET · SELLS AT NIFTY 25,312.6');A.equal(near({near:'target'}),'◎ NEAR TARGET · SELLS AT 163.20');A.equal(near({near:'target',now:3.02,stop:25610.5,target:25380}),'◎ NEAR TARGET · SELLS AT NIFTY 25,380');\n"
  "  A.equal(near({near:'stop',stop:128.6,stopEst:true,stopNifty:25495.75,stopKind:'nifty'}),'⚠ NEAR STOP · SELLS AT NIFTY 25,495.8');A.equal(near({near:'stop',stop:25610.5}),'⚠ NEAR STOP · SELLS AT NIFTY 25,610.5');\n"
  "  A.equal(near({}),'');A.equal(near({near:'stop',stop:null}),'⚠ NEAR STOP');A.equal(ctl().step(...STATES.flat).m.nearText,'');A.equal(ctl().step(...STATES.against).m.near,'stop');A.equal(ctl().step(...STATES.lock).m.near,'lock');          // the frame's colour and the words said aloud go by the old names\n"
  "  A.match(ctl().step(...STATES.lock).m.say,/near the profit lock$/);\n"
  "});\n" + MARK),
]

# ---- 4  K5-12 (B): one arrow on the line of the score, the last minute; beside it the change since the purchase as a plain signed number.
PAGE[4] = [
 (ST, "    const s = v.start, way = s ? Math.sign(s.change) : 0;\n"
      "    const since = !s ? 'Waiting for all the answers' : (way > 0 ? '▲ ' : way < 0 ? '▼ ' : '● ') + (way ? Math.abs(s.change) + (way > 0 ? ' up' : ' down') : 'No change') +\n"
      "      (!s.atStart ? ' since ' + hm(s.at) : s.at - v.tin <= CFG.once ? ' since bought' : s.full ? ' since the first full score' : ' since the first score') + ' (was ' + (sg(s.v) || '0') + (s.n !== v.n ? ' on ' + s.n + ' answers' : '') + ')';\n",
      "    const s = v.start, way = s ? Math.sign(s.change) : 0;\n"
      "    // One arrow on this line, the last minute (`back`). The change since the purchase is a plain signed number beside it (`plain`), with no arrow and\n"
      "    // no colour, so the two can never point two ways. `since` is the whole sentence, with the total it started from: it stands under the pointer.\n"
      "    const plain = !s ? 'Waiting for all the answers' : (sg(s.change) || '0') + (!s.atStart ? ' since ' + hm(s.at) : s.at - v.tin <= CFG.once ? ' since bought' : s.full ? ' since the first full score' : ' since the first score');\n"
      "    const since = !s ? plain : (way ? plain : plain.replace(/^0/, 'No change')) + ' (was ' + (sg(s.v) || '0') + (s.n !== v.n ? ' on ' + s.n + ' answers' : '') + ')';\n"),
 (ST, "    if (!v) return { since: final ? 'No line was kept' : 'The line starts at the purchase', way: 0, back: '', dir: 0, ends: '', x0: '', x1: '' };",
      "    if (!v) return { since: '', plain: '', way: 0, back: final ? 'No line was kept' : 'The line starts at the purchase', dir: 0, ends: '', x0: '', x1: '' };"),
 (ST, "    return { since, way, back, dir, ends: s ? `high ${sg(v.hi.v)} · low ${sg(v.lo.v)}` : '',\n"
      "      long: s ? `Highest ${sg(v.hi.v)} at ${hm(v.hi.at)}, lowest ${sg(v.lo.v)} at ${hm(v.lo.at)}.",
      "    return { since, plain, way, back, dir, ends: s ? `high ${sg(v.hi.v)} · low ${sg(v.lo.v)}` : '',\n"
      "      long: s ? `${since}. Highest ${sg(v.hi.v)} at ${hm(v.hi.at)}, lowest ${sg(v.lo.v)} at ${hm(v.lo.at)}."),
 (ST, '''  const HTML = `<div class="sct-head"><b class="sct-since"></b><span class="sct-back"></span></div>''', '''  const HTML = `<div class="sct-head"><b class="sct-back"></b><span class="sct-since"></span></div>'''),
 (ST, "      text(N.since, w.since); cls(N.since, 'sct-since' + (w.way > 0 ? ' sct-good' : w.way < 0 ? ' sct-bad' : ''));\n"
      "      text(N.ends, w.ends); text(N.back, w.back); cls(N.back, 'sct-back' + (w.dir > 0 ? ' sct-good' : w.dir < 0 ? ' sct-bad' : ''));\n",
      "      text(N.back, w.back); cls(N.back, 'sct-back' + (w.dir > 0 ? ' sct-good' : w.dir < 0 ? ' sct-bad' : ''));      // the one arrow, and the only colour\n"
      "      text(N.since, w.plain); text(N.ends, w.ends);\n"),
 (SCSS, ".sct-since { font:700 16px/24px var(--num); color:var(--ink); } .sct-back { font:600 13px/24px var(--txt); color:var(--ink-2); }",
        ".sct-back { font:700 16px/24px var(--num); color:var(--ink); } .sct-since { font:600 13px/24px var(--txt); color:var(--ink-2); }"),
 (SCSS, ".sct-since { font-size:21px; line-height:30px; } .sct-back { font-size:15px; }", ".sct-back { font-size:21px; line-height:30px; } .sct-since { font-size:15px; }"),
]
TESTS[4] = [
 (T1, r"A.match(words(v).since,/^▲ 6 up since the first full score \(was \+44\)$/);});", r"A.match(words(v).since,/^\+6 since the first full score \(was \+44\)$/);A.equal(words(v).plain,'+6 since the first full score');});"),
 (T1, "r.go(30,20,{n:8});A.match(words(r.k.view()).since,/on 7 answers/);", "r.go(30,20,{n:8});A.match(words(r.k.view()).since,/on 7 answers/);A.match(words(r.k.view()).long,/on 7 answers/);"),
 (T2, "A.equal(TR.words(a.view()).since,'● No change since the first full score (was +31)');", "A.equal(TR.words(a.view()).since,'No change since the first full score (was +31)');A.equal(TR.words(a.view()).plain,'0 since the first full score');"),
 (T2, "A.equal(TR.words(b.view()).since,'▲ 5 up since bought (was +31)');", "A.equal(TR.words(b.view()).since,'+5 since bought (was +31)');A.equal(TR.words(b.view()).plain,'+5 since bought');"),
 (T2, "A.equal(TR.words(c.view()).since,'▲ 10 up since the first score (was +10 on 7 answers)');", "A.equal(TR.words(c.view()).since,'+10 since the first score (was +10 on 7 answers)');A.equal(TR.words(c.view()).plain,'+10 since the first score');"),
 (T2, "// ---- the score ----",
  "test('K5-12 one arrow on the line, the last minute; the change since the purchase is a plain signed number beside it, never a second arrow',()=>{\n"
  "  const nodes={},h={classList:{add(){}},querySelector:q=>nodes[q]??={getContext:()=>new Proxy({},{get:()=>()=>{},set:()=>true}),width:0,height:0}},m=TR.mount(h,{watch:f=>f(600,100)});\n"
  "  const k=TR.create({store:box(),clock:()=>0});go(k,1,40);for(let s=2;s<=70;s++)go(k,s,s<5?40-7.5*(s-1):10+(s-5)*20/65);          // down since bought, up in the last minute\n"
  "  let w=TR.words(k.view());A.deepEqual([w.back,w.plain,w.since],['▲ 18 in the last minute','−10 since bought','−10 since bought (was +40)']);A.doesNotMatch(w.plain+w.since,/[▲▼●]/);\n"
  "  m.draw(k.view());A.deepEqual([nodes['.sct-back'].textContent,nodes['.sct-back'].className,nodes['.sct-since'].textContent,nodes['.sct-since'].className??''],['▲ 18 in the last minute','sct-back sct-good','−10 since bought','']);\n"
  "  A.match(h.title,/^−10 since bought \\(was \\+40\\)\\. Highest \\+40 /);\n"
  "  const j=TR.create({store:box(),clock:()=>0});go(j,1,31);go(j,5,36);w=TR.words(j.view());A.deepEqual([w.back,w.plain],['Just bought','+5 since bought']);          // no minute yet: a word, no arrow\n"
  "  w=TR.words(j.view(),true);A.deepEqual([w.back,w.plain],['Final','+5 since bought']);A.deepEqual([TR.words(null).back,TR.words(null).plain,TR.words(null,true).back],['The line starts at the purchase','','No line was kept']);\n"
  "});\n// ---- the score ----"),
]

# ---- 5  K5-9 (B): the two boxes of the books carry the complete names, as the heading does.
PAGE[5] = [
 (LC, "name: (names.short ? short(w.src) : txt(w.short) || short(w.src)).toUpperCase(), side:", "name: txt(names.name?.(w.src)) || txt(w.name) || name(w.src), side:"),
 (CSS, ".lc-waits { padding:0; gap:2px; } .lc-waits p { height:31px; }", ".lc-waits { padding:0; gap:2px; } .lc-low { height:auto; min-height:64px; } .lc-waits p { height:auto; min-height:31px; }"),
]
TESTS[5] = [
 (T1, "['PULLBACK · PUT · 25 points away','OPENING RANGE · CALL · 165 points away · PUT side done']", "['Pullback after a strong Nifty move · PUT · 25 points away',\"Break of the first 45 minutes' range · CALL · 165 points away · PUT side done\"]"),
 (T2, MARK,
  "test('K5-9 the two boxes of the books carry the complete names, the same as the heading',()=>{\n"
  "  const m=ctl().step(...STATES.flat).m;A.deepEqual(m.waits.map(x=>x.name),[w.ApexBooks.name('apex_edge'),w.ApexBooks.name('spot_orb45')]);A.equal(ctl().step(...STATES.index).m.name,m.waits[1].name);\n"
  "  const keep=w.ApexBooks;w.ApexBooks=null;try{A.deepEqual(ctl().step(STATES.flat[0],RIG.flat({waits:[{src:'apex_edge',name:'Pullback after a strong Nifty move',short:'Pullback',side:'PE',points:25}]})).m.waits.map(x=>x.name),['Pullback after a strong Nifty move']);}finally{w.ApexBooks=keep;}\n"
  "});\n" + MARK),
]

# ---- 6  K5-18 (B): the option with the best score is not the next purchase. After the close no option is offered at all.
PAGE[6] = [
 (LC, "      leg(o) ? 'best candidate' : shut || pre", "      leg(o) ? 'best score now' : shut || pre"),
 (LC, "    return [done ? { label: 'NEXT CANDIDATE, NOT BOUGHT', text: over ? DASH : next ? `${txt(v.shown)} ${leg(v)}` : cand ? leg(v) : 'Waiting', more: over ? '' : next ? txt(v.word) : cand ? 'waiting for answers' : '', tone: '', tip: '' } :",
      "    return [done && !over ? { label: 'BEST SCORE NOW, NOT BOUGHT', text: next ? `${txt(v.shown)} ${leg(v)}` : cand ? leg(v) : 'Waiting', more: next ? txt(v.word) : cand ? 'waiting for answers' : '', tone: '', tip: '' } :"),
]
TESTS[6] = [
 (T1, "['NEXT CANDIDATE, NOT BOUGHT','+24 25450 PUT','TAKE']", "['BEST SCORE NOW, NOT BOUGHT','+24 25450 PUT','TAKE']"),
 (T2, MARK,
  "test('K5-18 the option with the best score is not called a candidate, and after the close none is offered',()=>{\n"
  "  A.equal(ctl().step(...STATES.flat).m.lots,'best score now');const c=ctl();c.step(RIG.view(RIG.FOR,{at:T+1015}),STATES.for[1],0);A.equal(c.step(...STATES.sold,2).m.small[0].label,'BEST SCORE NOW, NOT BOUGHT');\n"
  "  const t={...STATES.closed[1],src:'apex_edge',strike:25500,side:'PE',netRs:20810};for(const v of [null,STATES.sold[0]]){const s=ctl().step(v,t).m.small[0];A.deepEqual([s.label,s.text,s.more,s.tone],['LAST TRADE','+₹20,810','25500 PUT','for']);}\n"
  "  for(const q of Object.keys(STATES)){const m=ctl().step(...STATES[q]).m;A.notEqual(m.lots,'best candidate',q);A.doesNotMatch(m.small.map(x=>x.label).join(),/CANDIDATE/,q);}\n"
  "});\n" + MARK),
]

# ---- 7  K5-6 (B): a tile of one to three points stands on a pale ground; sign and arrow stay.
PAGE[7] = [
 (LC, "  const HELD_ONLY = new Set(['conditions', 'books', 'desks']);\n", "  const HELD_ONLY = new Set(['conditions', 'books', 'desks']);\n  const LOW = 3;      // points: a reading of one to three stands on a pale tile, so that a −1 is not painted like a −14\n"),
 (LC, "tone: 'none', sub: '', bar: 0, hollow: false, wait: false };", "tone: 'none', sub: '', bar: 0, hollow: false, wait: false, low: false };"),
 (LC, "out.bar = Math.max(-1, Math.min(1, p / share)); out.hollow = hollow; };", "out.bar = Math.max(-1, Math.min(1, p / share)); out.hollow = hollow; out.low = p !== 0 && Math.abs(p) <= LOW; };"),
 (LC, "cls(li, 'k-' + (q.wait ? 'wait' : q.tone) + (q.hollow ? ' hollow' : ''));", "cls(li, 'k-' + (q.wait ? 'wait' : q.tone) + (q.hollow ? ' hollow' : q.low && !q.wait ? ' low' : ''));"),
 (CSS, ".lc-tiles .k-none, .lc-tiles .k-wait, .lc-tiles .hollow { border-style:dashed; }",
       ".lc-tiles .k-for.low { background:linear-gradient(rgba(61,220,151,.04),rgba(61,220,151,.04)),var(--s2); border-color:var(--line-strong); } .lc-tiles .k-for.low::before { background:var(--up-line); }      /* one to three points: a pale tile. Sign, arrow and number stay */\n"
       ".lc-tiles .k-against.low { background:linear-gradient(rgba(255,107,94,.04),rgba(255,107,94,.04)),var(--s2); border-color:var(--line-strong); } .lc-tiles .k-against.low::before { background:var(--down-line); }\n"
       ".lc-tiles .k-none, .lc-tiles .k-wait, .lc-tiles .hollow { border-style:dashed; }"),
]
TESTS[7] = [
 (T2, MARK,
  "test('K5-6 a tile of one to three points is marked pale; four and more, and nought, are as before; sign and arrow stay',()=>{\n"
  "  const m=ctl().step(RIG.view([.09,-.18,.27,.36,-.27,.99,0,-.36,.18]),RIG.trade()).m;          // points 1, −2, 3, 4, −3, 11, 0, −4, 2\n"
  "  A.deepEqual(m.tiles.map(q=>q.text),['▲ +1','▼ −2','▲ +3','▲ +4','▼ −3','▲ +11','● 0','▼ −4','▲ +2']);A.deepEqual(m.tiles.map(q=>q.low),[true,true,true,false,true,false,false,false,true]);\n"
  "  A.deepEqual(m.tiles.map(q=>q.tone),['for','against','for','for','against','for','even','against','for']);A.ok(ctl().step(...STATES.flat).m.tiles.every(q=>q.text!=='–'||q.low===false));\n"
  "  const css=fs.readFileSync(path.join(S,'live-card.css'),'utf8'),js=fs.readFileSync(path.join(S,'live-card.js'),'utf8');A.match(css,/\\.k-for\\.low \\{ background:/);A.match(css,/\\.k-against\\.low \\{ background:/);A.doesNotMatch(css,/opacity/);\n"
  "  A.match(js,/q\\.hollow \\? ' hollow' : q\\.low && !q\\.wait \\? ' low' : ''/);          // an old tile and a last answer that does not count keep their own look\n"
  "});\n" + MARK),
]

# ---- 8  K5-10 (B): the label over the money of a held trade says RESULT NOW, whatever the sign.
PAGE[8] = [
 (LC, "      M.label = 'PROFIT NOW'; M.tip =", "      M.label = 'RESULT NOW'; M.tip ="),
 (LC, "the price's, beside PROFIT NOW. The bids", "the price's, beside RESULT NOW. The bids"),
]
TESTS[8] = [
 (T2, MARK,
  "test('K5-10 the label over the money of a held trade is RESULT NOW, ahead or behind; after the sale it is the result after charges',()=>{\n"
  "  for(const rs1 of [8260,-112432,0,40,-40])A.equal(ctl().step(STATES.for[0],RIG.trade({netRs:rs1})).m.money.label,'RESULT NOW',rs1+'');\n"
  "  A.equal(ctl().step(...STATES.sold).m.money.label,'RESULT AFTER CHARGES');A.equal(ctl().step(...STATES.flat).m.money.label,'TODAY AFTER CHARGES');\n"
  "});\n" + MARK),
]

# ---- 9  K2-15 (C), K2-16 (C): tester K2's proven replacements.
PAGE[9] = [
 (LC, "|| (w.used ? 'done for today' : DASH), points:", "|| (w.used ? 'done for today' : t?.buysOpen === false && !pre ? 'not buying now' : DASH), points:"),
 (LC, "stock || 'Waiting for the stocks', more: two ? '' : orders, long,",
      "stock || 'Waiting for the stocks', more: two ? '' : orders + (!stale && num(vAge) && vAge >= LIM.say && orders && !/^Waiting/.test(orders) ? ' · ' + ago(vAge) + ' old' : ''), long,"),
]
TESTS[9] = [
 (T2, MARK,
  "test('K2-15 after the last purchase time a box without words from the engine says that nothing is bought now, not a bare dash',()=>{\n"
  "  const waits=[{src:'apex_edge',side:null,points:null,text:null,used:null},{src:'spot_orb45',side:null,points:null,text:null,used:true}],q=o=>ctl().step(STATES.flat[0],RIG.flat({waits,...o})).m.waits.map(x=>x.text);\n"
  "  A.deepEqual(q({buysOpen:false}),['not buying now','done for today']);A.deepEqual(q({buysOpen:true}),['–','done for today']);A.deepEqual(q({}),['–','done for today']);\n"
  "});\n"
  "test('K2-16 a pause while the stocks are still waited for: the words about buyers and sellers say their age',()=>{\n"
  "  const o=x=>ctl().step({...STATES.for[0],stocks:{line:'Waiting for the stocks'},queue:{line:'No clear buyer or seller'},...x},RIG.trade()).m.small[2];\n"
  "  A.equal(o({ageMs:16000,state:'paused'}).more,'No clear buyer or seller · 16 s old');A.equal(o({}).more,'No clear buyer or seller');A.equal(o({ageMs:4000,state:'paused'}).more,'No clear buyer or seller');\n"
  "  A.equal(o({ageMs:16000,state:'paused',queue:{line:'Waiting for order changes'}}).more,'Waiting for order changes');\n"
  "  const s=ctl().step({...STATES.for[0],ageMs:16000,state:'paused'},RIG.trade()).m.small[2];A.deepEqual([s.label,s.more],['MARKET · 16 s old','Buyers lifting the ask']);          // one age in the box\n"
  "});\n" + MARK),
]

# ---- 10  new (tester of every panel): beside the stop and the profit lock, what a sale at that price would leave after charges.
PAGE[10] = [
 (LC, "  const locked = t => num(t?.stop) && num(t.paid) && num(t.now) && t.stop >= t.paid && !onNifty(t);\n",
      "  const locked = t => num(t?.stop) && num(t.paid) && num(t.now) && t.stop >= t.paid && !onNifty(t);\n"
      "  // What a sale at the stop would leave: the result now, moved to the stop's price, less the charge of selling as the line “If sold now” has it.\n"
      "  // That charge goes with the price (all but some ₹24 of it), so it is taken in proportion. To ten rupees: a sale is not to the paisa.\n"
      "  // None for a Nifty level: the option's price at it is only an estimate.\n"
      "  const atStop = (t, sell) => num(t?.stop) && num(t.now) && t.now > 0 && num(t.netRs) && num(t.units) && num(sell) && !t.stopEst && !onNifty(t) ? 10 * Math.round((t.netRs + (t.stop - t.now) * t.units - sell * t.stop / t.now) / 10) : null;\n"),
 (LC, "  function rail(t, even = null, net = null) {", "  function rail(t, even = null, net = null, stopRs = null) {"),
 (LC, "${t.stopEst && num(t.stopNifty) ? ' · NIFTY ' + px(t.stopNifty) : ''}` : 'STOP not set yet';", "${t.stopEst && num(t.stopNifty) ? ' · NIFTY ' + px(t.stopNifty) : ''}${num(stopRs) && !index && !t.stopEst ? ' · ' + rs(stopRs) : ''}` : 'STOP not set yet';"),
 (LC, "    m.rail = held ? rail(t, mine ? v.cost?.even : null, net3) : null;", "    m.rail = held ? rail(t, mine ? v.cost?.even : null, net3, c.stopRs) : null;"),
 (LC, "let points = { key: '', by: {} }, other = null, first = false;", "let points = { key: '', by: {} }, other = null, first = false, stop = { key: '', rs: null };"),
 (LC, "      if (own) trail?.load(own);\n",
      "      if (own) trail?.load(own);\n"
      "      // The figure at the stop stands still: counted once for this purchase and this stop price (the charge of selling moves a little with every bid).\n"
      "      const sk = live && num(t?.stop) ? own + '|' + t.stop.toFixed(2) : ''; if (stop.key !== sk) stop = { key: sk, rs: null };\n"
      "      if (sk && stop.rs == null && mine && num(v.cost?.sell)) stop.rs = atStop(t, v.cost.sell);\n"),
 (LC, "points: points.by, first, names: root.ApexBooks, now,", "points: points.by, first, stopRs: stop.rs, names: root.ApexBooks, now,"),
]
TESTS[10] = [
 (T2, MARK,
  "test('beside the stop and the profit lock: what a sale there would leave after charges, to ten rupees, standing still; none for a Nifty level',()=>{\n"
  "  // 780 units paid 149.90, charge of buying 76.20; now 150.55, where selling costs 249.10. At the stop 135.50 the page's own charges are 226.50:\n"
  "  // (135.50 − 149.90) × 780 − 76.20 − 226.50 = −11,534.70. The card has the charge at the price now and takes it in proportion: −11,532.40.\n"
  "  const buy=76.2,net=px=>(px-149.9)*780-buy,v={...STATES.for[0],cost:{rs:325.3,sell:249.1,even:150.32,est:false}},t=RIG.trade({src:'spot_orb45',lots:12,units:780,paid:149.9,now:150.55,netRs:net(150.55),stop:135.5,target:null,targetNifty:25312.55,niftyToTarget:60});\n"
  "  const c=ctl();A.equal(c.step(v,t,0).m.rail.left,'STOP 135.50 · −₹11,530');\n"
  "  A.equal(c.step({...v,cost:{...v.cost,sell:300}},{...t,now:143,netRs:net(143)},2).m.rail.left,'STOP 135.50 · −₹11,530');          // the charge of selling moved: the figure stands\n"
  "  A.equal(c.step({...v,cost:{...v.cost,sell:237.8}},{...t,now:143,netRs:net(143),stop:140},3).m.rail.left,'STOP 140.00 · −₹8,030');          // the stop moved: counted anew. (140 − 149.90) × 780 − 76.20 − 233.30 = −8,031.50\n"
  "  const l=STATES.lock[1],r=ctl().step({...STATES.lock[0],cost:{rs:357,sell:281,even:150.32,est:false}},l).m.rail;A.deepEqual([r.left,r.marks.map(q=>q.text)],['',['PAID 149.90','PROFIT LOCK 167.76 · +₹13,580']]);\n"
  "  A.equal(ctl().step({...STATES.index[0],cost:v.cost},STATES.index[1]).m.rail.left,'STOP about 128.60 · NIFTY 25,495.8');A.equal(ctl().step(v,RIG.trade({stop:25610.5,target:25380})).m.rail.left,'STOP NIFTY 25,610.5');\n"
  "  A.equal(ctl().step(...STATES.for).m.rail.left,'STOP 122.40');A.equal(ctl().step({...v,strike:25400},t).m.rail.left,'STOP 135.50');A.equal(L.rail(t).left,'STOP 135.50');          // charges not known, or another option's: no figure\n"
  "  for(const q of [ctl().step(v,t).m.rail,r,ctl().step(v,{...t,now:136.2,netRs:net(136.2),near:'stop'}).m.rail]){const xs=L.spread(q.marks,q.left,q.right,1196,8.6),wide=x=>x.length*8.6+14;          // the bar at 1280\n"
  "    for(let i=1;i<xs.length;i++)A.ok(xs[i]-7>=xs[i-1]-7+wide(q.marks[i-1].text)-1);if(xs.length){A.ok(xs[0]-7>=wide(q.left)-1);A.ok(xs[xs.length-1]-7+wide(q.marks[xs.length-1].text)<=1196-wide(q.right)+1);}}\n"
  "});\n" + MARK),
]

# ---- 11  tiles that have no answer yet print a dash; the count under the word says how many answered.
PAGE[11] = [
 (LC, "HELD_ONLY.has(id) ? 'after the buy' : done ? 'no answer' : rs1 === 'none' ? 'not now' : rs1 === 'failed' ? 'not working' : 'waiting';",
      "HELD_ONLY.has(id) ? 'after the buy' : done ? s ? 'no answer' : '' : rs1 === 'none' ? 'not now' : rs1 === 'failed' ? 'not working' : '';      // no answer yet, or no total kept: the dash. It is said once, under the word of the total"),
]
TESTS[11] = [
 (T1, "const m=once('reload').tiles[0];A.deepEqual([m.text,m.sub,m.tone],['–','waiting','none']);});", "const m=once('reload').tiles[0];A.deepEqual([m.text,m.sub,m.tone],['–','','none']);});"),
 (T2, "A.ok(m.tiles.every(q=>q.text==='–'&&q.sub==='waiting'));}", "A.ok(m.tiles.every(q=>q.text==='–'&&q.sub===''));A.equal(m.alt,'WAITING');}"),
 (T2, MARK,
  "test('a tile without an answer prints a dash and no word; how many answered stands once, under the word of the total',()=>{\n"
  "  for(const q of Object.keys(STATES)){const m=ctl().step(...STATES[q]).m,bare=m.tiles.filter(x=>x.text==='–');A.ok(bare.every(x=>x.sub!=='waiting'),q);if(bare.some(x=>!x.sub)&&!['closed','shut'].includes(q))A.ok(/ of \\d answered$/.test(m.count)||m.alt==='WAITING'||m.alt==='NOT KEPT',q+' '+m.count+' '+m.alt);}\n"
  "  const m=ctl().step(...STATES.reload).m;A.deepEqual([m.tiles[0].text,m.tiles[0].sub,m.count],['–','','8 of 9 answered']);A.equal(ctl().step(...STATES.missing).m.tiles[1].sub,'waiting · 42 s');          // a last answer that does not count keeps its word\n"
  "  const shut=ctl().step(null,{...STATES.closed[1],src:'apex_edge',strike:25350,side:'CE',netRs:-2054}).m;A.equal(shut.alt,'NOT KEPT');A.ok(shut.tiles.every(q=>q.text==='–'&&q.sub===''));          // after the close with no total kept: nine dashes, not nine times \"no answer\"\n"
  "  const c=ctl();c.step(RIG.view(RIG.FOR.map((x,i)=>i===6?null:x),{at:T+1015}),STATES.for[1],0);A.deepEqual(c.step(...STATES.sold,2).m.tiles.map(q=>q.sub).filter(Boolean),['no answer']);          // a total kept: the one silent reading says so\n"
  "});\n" + MARK),
]

# ---- 12  K5-13 (C): a window of 700 to 1100 px: total and money side by side, the line under them.
PAGE[12] = [
 (CSS, "@media (prefers-reduced-motion:reduce)",
       "@media (min-width:700px) and (max-width:1100px) { .lc-body { grid-template-columns:1fr 1fr; } .lc-body > .lc-score { padding-right:20px; } .lc-body > .lc-money { padding-left:20px; border-left:1px solid var(--hair-2); border-top:0; } .lc-body > .lc-mid { order:3; grid-column:1/-1; } .lc-line { row-gap:4px; padding-top:6px; } }\n"
       "@media (prefers-reduced-motion:reduce)"),
]
TESTS[12] = []

# ---- 13  K2-15, the second window K2 names: before the open (09:00 to 09:15) the boxes say it too, not a bare dash.
PAGE[13] = [
 (LC, "t?.buysOpen === false && !pre ? 'not buying now' : DASH), points:", "t?.buysOpen === false ? 'not buying now' : DASH), points:"),
]
TESTS[13] = [
 (T2, "A.deepEqual(q({buysOpen:true}),['–','done for today']);A.deepEqual(q({}),['–','done for today']);\n",
      "A.deepEqual(q({buysOpen:true}),['–','done for today']);A.deepEqual(q({}),['–','done for today']);\n"
      "  A.deepEqual(ctl().step(null,{...RIG.flat({waits}),state:'none',why:'the market is not open yet',buysOpen:false}).m.waits.map(x=>x.text),['not buying now','done for today']);          // and before the open, 09:00 to 09:15\n"),
]
# ---- 14  K5-13 pinned: the rule for a window of 700 to 1100 px stays in the style sheet.
PAGE[14] = []
TESTS[14] = [
 (T2, MARK,
  "test('K5-13 in a window of 700 to 1100 px the total and the money stand side by side and the line of the total below them',()=>{\n"
  "  const css=fs.readFileSync(path.join(S,'live-card.css'),'utf8'),m=css.match(/^@media \\(min-width:700px\\) and \\(max-width:1100px\\) \\{(.*)\\}\\s*$/m);A.ok(m,'no rule for 700 to 1100 px');\n"
  "  A.match(m[1],/\\.lc-body \\{ grid-template-columns:1fr 1fr; \\}/);A.match(m[1],/\\.lc-body > \\.lc-mid \\{ order:3; grid-column:1\\/-1; \\}/);A.doesNotMatch(m[1],/opacity/);\n"
  "});\n" + MARK),
]

def apply(root, pairs):
    for rel, old, new in pairs:
        p = root.rstrip('/\\') + '/' + rel
        b = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in b; s = b.replace('\r\n', '\n')
        n = s.count(old)
        assert n == 1, '%s: the old text stands %d times: %s' % (rel, n, old[:90])
        s = s.replace(old, new)
        open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))


if __name__ == '__main__':
    root, kind, items = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
    for i in items:
        apply(root, (PAGE if kind == 'page' else TESTS)[i]); print(kind, i, 'applied,', len((PAGE if kind == 'page' else TESTS)[i]), 'replacements')
