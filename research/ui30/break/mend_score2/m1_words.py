"""K4-5: developer words in the opened folds Market evidence and System and events. py -3.13 m1_words.py ROOT (tree, or D:/ApexOptions)
insights.js: the title line of the six rows, the head of the Details box, CE/PE. session-panel.js: CE/PE. dashboard-health.js: the status line."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
PLAIN = ("  // K4-5: the exchange's CE and PE are CALL and PUT in every text this file prints (\"25450PE bid\" reads \"25450 PUT bid\").\n"
         "  const plain=x=>String(x??'').replace(/(\\d)(?=(?:CE|PE)(?![A-Za-z]))/g,'$1 ').replace(/(^|[^A-Za-z])(CE|PE)(?![A-Za-z])/g,(m,a,rr)=>a+(rr==='CE'?'CALL':'PUT'));\n")
sub(S + 'insights.js', [
 ("  const esc=x=>String(x??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[c]));\n",
  PLAIN + "  const esc=x=>plain(x).replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[c]));\n", 1),
 ("(kept.value.from?' · from the observer':'')+aged(kept.age) :\n"
  "      v.coverage>=thin ? `<b class=\"ins-partial\">${sig(v.net)} pts</b> observed` :\n",
  "(kept.value.from?' · read in the background':'')+aged(kept.age) :\n"
  "      v.coverage>=thin ? `<b class=\"ins-partial\">${sig(v.net)} pts</b> · no score yet` :\n", 1),
 ("    const count=s.mode==='live' && a.rows[1]?.scope ? ' · Nifty '+esc(a.rows[1].scope) : '';\n"
  "    const available=a.rows.filter(r=>r.quality>0).length;\n"
  "    set(el('insHeadline'),`<span>${labels(a,live.score)} · ${covered(a.score==null&&live.score?.value?live.score.value.coverage:a.coverage)} covered${s.pos?.mark_stale?' · stale mark':''}</span>`+\n"
  "      (frame.other?`<span>ATM · ${labels(frame.other)} · ${covered(frame.other.coverage)} covered</span>`:'')+\n"
  "      `<span>${available}/6 factors${count} · ${frame.sessionStamp?'Observer '+esc(a.clock):'Tab · '+esc(a.clock)}${!frame.sessionStamp && memory.get(paintedFor.key)?.six?' · the card counts the observer’s reading':''}</span>`);\n",
  "    // K4-5: plain words. How many of the six rows answered and how many of the fifty stocks are in. It read\n"
  "    // \"2/6 factors · Nifty 46/50 scored · Tab · observed · 26.2% covered\".\n"
  "    const fifty=/^(\\d+)\\/50 (fresh|scored)$/.exec(a.rows[1]?.scope||'');\n"
  "    const count=s.mode!=='live' || !a.rows[1]?.scope ? '' : ' · '+(fifty?fifty[1]+' of 50 stocks '+(fifty[2]==='scored'?'counted':'priced'):'Nifty '+esc(a.rows[1].scope));\n"
  "    const available=a.rows.filter(r=>r.quality>0).length;\n"
  "    set(el('insHeadline'),`<span>${labels(a,live.score)}${s.pos?.mark_stale?' · held price old':''}</span>`+\n"
  "      (frame.other?`<span>ATM · ${labels(frame.other)}</span>`:'')+\n"
  "      `<span>${available} of 6 rows answered${count} · ${esc(a.clock)}${frame.sessionStamp?' · read in the background':memory.get(paintedFor.key)?.six?' · the card counts the background reading':''}</span>`);\n", 1),
 ("      a.coverage>=thin ? `<b class=\"ins-partial\">${sig(a.net)}</b><strong>Observed points · ungraded</strong>` :\n"
  "      a.coverage>0 ? `<strong>Too little evidence · ${sig(a.net)} on ${number(a.coverage)} covered</strong>` : '<strong>Awaiting inputs</strong>';\n",
  "      a.coverage>=thin ? `<b class=\"ins-partial\">${sig(a.net)}</b><strong>Points so far · no score yet</strong>` :\n"
  "      a.coverage>0 ? `<strong>Too little evidence · ${sig(a.net)} on ${number(a.coverage)} of 100 points</strong>` : '<strong>Awaiting inputs</strong>';\n", 1),
 ("      <div><strong>${covered(a.coverage)} covered</strong><small>", "      <div><strong>${covered(a.coverage)} of the points answered</strong><small>", 1),
 ("      text(c.querySelector('small'),state6+scope+(r.quality ? `${sig(r.points)} pts · ${number(r.quality*r.budget)}/${r.budget} covered`:awaiting(r)));\n",
  "      text(c.querySelector('small'),plain(state6+scope+(r.quality ? `${sig(r.points)} pts · ${number(r.quality*r.budget)}/${r.budget} answered`:awaiting(r))));\n", 1),
])
sub(S + 'session-panel.js', [
 ("  const esc=x=>String(x??'—').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[c]));\n",
  "  // K4-5: the exchange's CE and PE are CALL and PUT in every table and note of this panel.\n"
  "  const plain=x=>String(x??'—').replace(/(\\d)(?=(?:CE|PE)(?![A-Za-z]))/g,'$1 ').replace(/(^|[^A-Za-z])(CE|PE)(?![A-Za-z])/g,(m,a,rr)=>a+(rr==='CE'?'CALL':'PUT'));\n"
  "  const esc=x=>plain(x).replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[c]));\n", 1),
])
sub(S + 'dashboard-health.js', [
 ("    const headline=!a?'':a.score!=null?word(a.grade):a.coverage>=thin?'Observed points · ungraded':\n"
  "      a.coverage>0?'Too little evidence · '+sig(a.net)+' on '+(finite(a.coverage)?Number(a.coverage.toFixed(1)):'—')+' covered':'Awaiting inputs';\n",
  "    const headline=!a?'':a.score!=null?word(a.grade):a.coverage>=thin?'Points so far · no score yet':\n"
  "      a.coverage>0?'Too little evidence · '+sig(a.net)+' on '+(finite(a.coverage)?Number(a.coverage.toFixed(1)):'—')+' of 100 points':'Awaiting inputs';\n", 1),
 ("      missing:firstProblem,gate:!a?'':a.score!=null?word(a.grade):\n"
  "        p?.mark_stale?'Stale mark · grade withheld':a.holdReason?'Held identity unverified':\n"
  "        a.coverage<75?'Coverage '+(a.coverage>=74.995?'<75':a.coverage.toFixed(2))+'/75':\n"
  "        !a.flowReady?'Need fresh queue pair':!a.essential?'Insufficient bid size':'Grade withheld'};\n",
  "      // K4-5: why the six rows give no score, in plain words. It read \"Coverage 42.00/75\", \"Need fresh queue pair\".\n"
  "      missing:firstProblem,gate:!a?'':a.score!=null?'six rows: '+word(a.grade):\n"
  "        p?.mark_stale?'six rows: no score, the held price is old':a.holdReason?'six rows: no score, the held trade is not verified':\n"
  "        a.coverage<75?'six rows: no score yet, '+(a.coverage>=74.995?'just under 75':Math.floor(a.coverage*10)/10)+' of the 75 points needed':\n"
  "        !a.flowReady?'six rows: no score yet, waiting for order changes':!a.essential?'six rows: no score yet, too few bids for the whole quantity':'six rows: no score yet'};\n", 1),
 ("    const peerStatus=c.closed?'Session ended':expired?'Conductor status unverified':\n"
  "      c.holding?(peerFolded?'Peers '+peers+' · folded':'Peers '+(peerShown?peers:'unavailable')):c.roster?.status||'Flat · no peer reference';\n",
  "    // K4-5: \"Peers complete\" in plain words. The states are the strip's own (app.js): complete, partial, paused, unavailable, inactive.\n"
  "    const booksWord={complete:'other books compared',partial:'other books partly compared',paused:'other books: comparison paused'};\n"
  "    const peerStatus=c.closed?'Session ended':expired?'other books not checked now':\n"
  "      c.holding?(peerFolded||peerShown)&&booksWord[peers]||'other books not compared':c.roster?.status||'Flat · no other books to compare';\n", 1),
 ("    status.textContent=[c.clock+' IST',c.source+' '+(age===null?'age unknown':age.toFixed(1)+'s'),\n",
  "    status.textContent=[c.clock+' IST','data '+(age===null?'age not known':age.toFixed(1)+' s old'),\n", 1),
 ("    lines.push('Source '+clock(c.t)+' · tab receipt '+clock(c.receipt)+' · render check '+clock(now)+' IST');\n",
  "    lines.push('Source '+clock(c.t)+' · six rows read by the '+(c.source==='Observer'?'observer':'tab')+' · tab receipt '+clock(c.receipt)+' · render check '+clock(now)+' IST');\n", 1),
])
print('m1 ok')
