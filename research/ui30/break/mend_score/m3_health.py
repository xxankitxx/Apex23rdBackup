"""Rows 16, 45/160 and 179 of the tick list: the health line. py -3.13 m3_health.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'dashboard-health.js', [
 # 16: the counts of what was in view, by day, in the browser
 ("  function flush(){\n"
  "    if(!epoch)return;\n"
  "    try{sessionStorage.setItem(key,JSON.stringify([epoch,[...records]]));lastWrite=Date.now();}\n"
  "    catch{fallback=true;}\n"
  "  }\n"
  "  function day(d){\n"
  "    if(epoch===d)return;\n"
  "    epoch=d; records.clear();buckets.clear();previousView=null;\n"
  "    try{\n"
  "      const [date,rows]=JSON.parse(sessionStorage.getItem(key)||'[]');\n"
  "      if(date===epoch && Array.isArray(rows)) for(const [id,v] of rows.slice(-savedLimit))\n"
  "        if(typeof id==='string' && v?.fullBoxCheck===true && Array.isArray(v.firstNumber) && v.firstNumber.length===6 && v.flags)records.set(id,v);\n"
  "    }catch{fallback=true;}\n"
  "  }\n",
  "  // docs/194 row 16: the tab's own memory ends with the tab. The day's counts are also kept in the browser, with those\n"
  "  // of the day before, so the fold still shows them the next morning. `standing`: the word on the card and since when.\n"
  "  const dayKey='apex.visible.days.v1', whole=x=>Array.isArray(x)&&typeof x[0]==='string'&&Array.isArray(x[1]);\n"
  "  const sound=x=>Array.isArray(x) && typeof x[0]==='string' && x[1]?.fullBoxCheck===true && Array.isArray(x[1].firstNumber) && x[1].firstNumber.length===6 && !!x[1].flags;\n"
  "  let before=null, standing=null;\n"
  "  function flush(){\n"
  "    if(!epoch)return;\n"
  "    const today=[epoch,[...records]];\n"
  "    try{sessionStorage.setItem(key,JSON.stringify(today));lastWrite=Date.now();}\n"
  "    catch{fallback=true;}\n"
  "    try{localStorage.setItem(dayKey,JSON.stringify({today,before}));}catch{ /* this tab only, as before */ }\n"
  "  }\n"
  "  function day(d){\n"
  "    if(epoch===d)return;\n"
  "    epoch=d; records.clear();buckets.clear();previousView=null;before=null;\n"
  "    let rows=null;\n"
  "    try{\n"
  "      const [date,saved]=JSON.parse(sessionStorage.getItem(key)||'[]');\n"
  "      if(date===epoch && Array.isArray(saved))rows=saved;\n"
  "    }catch{fallback=true;}\n"
  "    try{\n"
  "      const kept=JSON.parse(localStorage.getItem(dayKey)||'null'), older=x=>whole(x)&&x[0]<epoch?[x[0],x[1].filter(sound).slice(-savedLimit)]:null;\n"
  "      if(whole(kept?.today) && kept.today[0]===epoch)rows??=kept.today[1];\n"
  "      before=older(kept?.today)||older(kept?.before);\n"
  "    }catch{ /* nothing kept */ }\n"
  "    if(rows) for(const x of rows.slice(-savedLimit)) if(sound(x))records.set(x[0],x[1]);\n"
  "  }\n", 1),
 ("    if($('proofDetails').open)$('proofBody').textContent=lines.join('\\n');\n  });\n",
  "    if(before?.[1].length)lines.push('The day before · '+before[0],...before[1].map(x=>describe(x[1])).reverse());\n"
  "    if($('proofDetails').open)$('proofBody').textContent=lines.join('\\n');\n  });\n", 1),
 # 45, 160: the shortest time a word stood
 ("'s · in viewport '+(r.callView||0)+'s'+availability(r)+guardNote(r);",
  "'s · in viewport '+(r.callView||0)+'s · word changed '+(r.words||0)+' time'+(r.words===1?'':'s')+(r.dwell!=null?' · shortest '+r.dwell+'s':'')+availability(r)+guardNote(r);", 1),
 ("      if(eligible&&!painted){r.gap??=sec;r.longest=Math.max(r.longest,sec-r.gap+1);}\n      else r.gap=null;\n",
  "      if(eligible&&!painted){r.gap??=sec;r.longest=Math.max(r.longest,sec-r.gap+1);}\n      else r.gap=null;\n"
  "      // docs/194 rows 45 and 160: how long a word stood on the card before the next one, the shortest for this trade.\n"
  "      // Looked at about once a second, and only while it stayed in sight: a word out of sight is not measured across the gap.\n"
  "      const said=focus&&shown(call)&&shown(callParts[0])?txt(callParts[0]):'';\n"
  "      if(!said||standing?.id!==c.id)standing=said?{id:c.id,word:said,at:now}:null;\n"
  "      else if(standing.word!==said){\n"
  "        const stood=Math.round(10*(now-standing.at))/10;\n"
  "        r.words=(r.words||0)+1;r.dwell=r.dwell==null?stood:Math.min(r.dwell,stood);\n"
  "        standing={id:c.id,word:said,at:now};\n"
  "      }\n", 1),
 # 179: the name of the book on the card
 ("    const callRight=!!want && txt(callParts[0])===want.badge && txt(callParts[1])===want.value && txt(callParts[2]).toUpperCase().includes(want.leg);\n"
  "    // The card is drawn a moment after the view changes: only a difference that lasts is a wrong card.\n"
  "    if(callRight||!want||!shown(call))wrongSince=0;else wrongSince=wrongSince||now;\n",
  "    // docs/194 row 179: the heading must carry the complete name of the book that holds the trade (book-names.js).\n"
  "    const src=c.holding?c.publication.pos.src||c.publication.conductor?.src:null, head=part('.lc-name');\n"
  "    let book=null; try{book=src&&head?window.ApexBooks?.name?.(src)??null:null;}catch{ /* no table of names: not compared */ }\n"
  "    const nameRight=!book||txt(head)===book;\n"
  "    const callRight=!!want && nameRight && txt(callParts[0])===want.badge && txt(callParts[1])===want.value && txt(callParts[2]).toUpperCase().includes(want.leg);\n"
  "    // The card is drawn a moment after the view changes: only a difference that lasts is a wrong card.\n"
  "    if(nameRight&&(callRight||!want)||!shown(call))wrongSince=0;else wrongSince=wrongSince||now;\n", 1),
 ("    const statusText=!focus?'tab hidden':wrong?'WRONG CALL ON SCREEN':", "    const statusText=!focus?'tab hidden':wrong?(nameRight?'WRONG CALL ON SCREEN':'WRONG BOOK NAME ON SCREEN'):", 1),
])
print('m3 ok')
