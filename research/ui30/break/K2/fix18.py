# The repairs of tester K2 that are still open, for the page as installed on 26 Dec 00:06. Nothing under apex/ is touched: P is my copy.
# Each old text occurs exactly once in the installed file; to apply one by hand, take its pair of texts.
P="D:/ApexOptions/research/ui30/break/K2/copy18fix/static/"
def sub(name,old,new):
    b=open(P+name,"rb").read().decode("utf-8"); crlf="\r\n" in b; b=b.replace("\r\n","\n"); assert b.count(old)==1,(name,b.count(old),old[:80]); b=b.replace(old,new)
    open(P+name,"wb").write((b.replace("\n","\r\n") if crlf else b).encode("utf-8"))
# K2-23: F5 without a trade in a pause: the card stood empty ("No option yet", dash, nine empty tiles) until the data was back. The totals were kept over
# the reload, but not which option was shown; and the card counted only a LIVE total as the first of the day.
sub("insights.js","Array.isArray(m.rows)) memory.set(m.key,{...m,rows:new Map(m.rows)});","""Array.isArray(m.rows)) {
        memory.set(m.key,{...m,rows:new Map(m.rows)});
        // K2-23: without a trade, the option that was shown comes back too, of today only: else the card is empty until the next data
        if(Number.isFinite(m.pick?.strike) && ['CE','PE'].includes(m.pick.side) && m.key.startsWith('["'+new Date(Date.now()+19800000).toISOString().slice(0,10)+'"')) pick={...m.pick,since:null};
      }""")
sub("insights.js","    try { sessionStorage.setItem(SHELF,JSON.stringify([...memory.values()].filter(m=>at-m.at<=OLD_S).slice(-3).map(m=>({...m,six:null,due:null,rows:[...m.rows]})))); }",
"""    try {
      const on=pick&&state?memory.get(model.steadyKey(state,pick)):null;      // the shown one is always among the three kept
      sessionStorage.setItem(SHELF,JSON.stringify([...memory.values()].filter(m=>at-m.at<=OLD_S).sort((a,b)=>(a===on)-(b===on)).slice(-3).map(m=>({...m,pick:m===on?pick:null,six:null,due:null,rows:[...m.rows]}))));
    }""")
sub("live-card.js","num(v.total) && enough(v) && state(v.state) === 'live') first = true;","num(v.total) && enough(v) && (state(v.state) === 'live' || num(at) && clock(at) >= '09:15')) first = true;")
# K2-15: after the last purchase time the two book rows are not a bare dash
sub("live-card.js","|| (w.used ? 'done for today' : DASH), points:","|| (w.used ? 'done for today' : t?.buysOpen === false ? 'not buying now' : DASH), points:")
# K2-16: a pause while the stocks are still "Waiting": the words about buyers and sellers get the age
sub("live-card.js","stock || 'Waiting for the stocks', more: two ? '' : orders, long,","stock || 'Waiting for the stocks', more: two ? '' : orders + (!stale && num(vAge) && vAge >= LIM.say && orders && !/^Waiting/.test(orders) ? ' · ' + ago(vAge) + ' old' : ''), long,")
# K2-20: "until as many answers are back as before" is for a silence of the DATA; it also fired when the page had only looked at another option
# for more than 3 s (flat, the candidate comes back): PAUSED and a total of 54 s ago for 5 s on live data
sub("insights.js","const lent=new Map(); let coldAt=null;","const lent=new Map(); let coldAt=null, readAt=null, wokeAt=null;   // wokeAt: the first reading after a silence of the data")
sub("insights.js","    if(m.seen!=null && at-m.seen>3 && !m.back) m.back={at,n:m.call?.n||0};","    if(readAt==null || at>readAt || readAt-at>5){ if(readAt!=null && at-readAt>3) wokeAt=at; readAt=at; }\n    if(m.seen!=null && wokeAt!=null && m.seen<wokeAt && at-wokeAt<SETTLE_S && at-m.seen>3 && !m.back) m.back={at:wokeAt,n:m.call?.n||0};")
# K2-22: the card printed the engine's own words for a pause ("feed stale: futures quote 346 s old", 09:15:00 to 09:15:20 on 10 of 13 days)
sub("app.js","  function compute(s, tick) {",'''  // K2-22: the engine's reasons for a pause, in words for the card
  const whyPaused = (w) => !w ? "data gap" : /^feed stale: futures quote/.test(w) ? "waiting for fresh futures prices" : /^feed /.test(w) ? "prices are stopped or just back" :
    /^engine paused/.test(w) ? "the engine stood still for a moment" : /^implausible/.test(w) ? "a price that cannot be right" : w;
  function compute(s, tick) {''')
sub("app.js",'v.why = p.pending ? "selling, waiting for a price" : bo.on ? bo.why || "data gap" :','v.why = p.pending ? "selling, waiting for a price" : bo.on ? whyPaused(bo.why) :')
sub("app.js",'closed ? "the market is closed" : bo.on ? bo.why || "data gap" :','closed ? "the market is closed" : bo.on ? whyPaused(bo.why) :')
print("ok")
