P="D:/ApexOptions/apex/static/voice.js"
s=open(P,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def cut(a,z,b):
    global s
    i=s.index(a); j=s.index(z,i); s=s[:i]+b+s[j:]
r('HOLDING: ["HOLD", "v-hold"],','HOLDING: ["IN A TRADE", "v-hold"],')
cut("const HOLD_PILL","const vesc","""// 25 Dec: this card gives no verdict on the held trade. The live card at the top is the one place that says HOLD or not; here
// the pill is a plain state, and "near" comes from the same reading as the live card's warning (ApexTrade.view().near).
const NEAR_PILL = { stop: ["NEAR STOP", "v-near"], target: ["NEAR TARGET", "v-near"] };
function heldPill(h) {
  if (h.level === "EXITING") return ["SELLING", "v-exit"];
  let near = null;
  try { near = typeof window !== "undefined" && window.ApexTrade ? window.ApexTrade.view()?.near : null; } catch (e) { near = null; }
  return NEAR_PILL[near] || ["IN A TRADE", "v-hold"];
}
""")
r("""const bookName = (b) => b ? (BOOK_NAME[b] ? `${BOOK_NAME[b]} (${b})` : b) : "";""",
"""// 25 Dec: the names come from book-names.js; the short list above is only for a page where that file did not load
const bookNames = () => (typeof window !== "undefined" && window.ApexBooks) || null;
const bookName = (b) => !b ? "" : bookNames() ? bookNames().name(b) : BOOK_NAME[b] || b;""")
r("""const plainVoice = (t) => String(t ?? "").replace(""","""const plainVoice = (t) => (bookNames() ? bookNames().text(String(t ?? "")) : String(t ?? "")).replace(""")
r("vesc(BOOK_NAME[b.book] || b.book)","vesc(bookName(b.book))")
# which side now
r("function voiceNow(v) {","function voiceNow(v, held) {")
r("""    `<small>${vesc(x.name)}</small><em>${vesc(x.text)}</em></span>`).join("");
  const buy = !n.side""","""    `<small>${vesc(x.name)}</small></span>`).join("");
  const facts = (n.readings || []).map(x => `<li><b>${vesc(x.name)}</b> ${vesc(x.text)}</li>`).join("");
  const buy = !n.side""")
r("""  return { more: rec, glance: `<div class="sidenow ${cls}"><div class="sn-main"><small>WHICH SIDE NOW</small>""","""  return { more: (facts ? `<ul class="v-facts">${facts}</ul>` : "") + buy + odds + rec, glance: `<div class="sidenow ${cls}"><div class="sn-main"><small>DAY DIRECTION${held ? " · FOR A NEW TRADE, NOT THIS ONE" : ""}</small>""")
r("""this way` : "market context"} · display only</span></div>` +
    `<div class="sn-mid">${buy}${odds}</div><div class="sn-rs">""","""this way` : "the readings disagree"}</span></div>` +
    `<div class="sn-rs">""")
# conditions
r("""c.state === "AGAINST" ? "CONDITIONS AGAINST THIS TRADE" : c.state === "FAVOUR" ? "CONDITIONS IN FAVOUR OF THIS TRADE" : "CONDITIONS MIXED\"""","""c.state === "AGAINST" ? "AGAINST" : c.state === "FAVOUR" ? "WITH" : "MIXED\"""")
r("""    `<small>${vesc(x.name)}</small><em>${vesc(x.text)}</em></span>`).join("");
  const r = c.record""","""    `<small>${vesc(x.name)}</small></span>`).join("");
  const facts = (c.readings || []).map(x => `<li><b>${vesc(x.name)}</b> ${vesc(x.text)}</li>`).join("");
  const r = c.record""")
r('"✔ WITH IT"','"✓ with"'); r('"✘ AGAINST IT"','"✗ against"')
cut("""  const odds = c.state === "MIXED" ? "the readings""","function voiceAvwap","""  // the counted share is another book's (the Leader) on the pair account, so it is in the fold with its source, not here
  return { more: (facts ? `<ul class="v-facts">${facts}</ul>` : "") + (seen ? `<p class="sn-rec">Market: ${seen}.</p>` : "") + rec,
    glance: `<div class="cond ${cls}"><div class="sn-main"><small>MARKET, FOR THIS TRADE</small><b class="cn-word">${word}</b>` +
    `<span class="sn-k">${w} with, ${a} against, of 5</span></div><div class="sn-rs">${chips}</div></div>` };
}

""")
r("""  const glance = a.side && a.band ? `<p class="v-odds v-avw ${cls}"><b>${word}</b> ${sub}</p>` : "";      // a held trade only: one line
  return { glance, more:""","""  return { glance: "", more:""")
r("""<b>${vesc(f.name || h.src || "unknown")}</b>${f.book ? ` <i>${vesc(f.book)}</i>` : ""}</span>` +""","""<b>${vesc(bookNames() ? bookName(h.src || f.book) || f.name : f.name || h.src || "unknown")}</b></span>` +""")
r("""    `<span><small>WHAT IT DOES</small>${vesc(f.what || "—")}</span>` +
""","")
r("""function voiceRecord(h) {
  return !h ? "" : (h.record""","""function voiceRecord(h) {
  const what = h && (bookNames() && bookNames().what(h.src) || (h.from || {}).what);
  return !h ? "" : (what ? `<p class="v-record"><small>WHAT THE BOOK DOES</small>${vesc(what)}</p>` : "") + (h.record""")
r("""<span>the full explanation · past records · five-day average prices</span>""","""<span>why · past records · five-day averages</span>""")
r("""  const v = s.voice;
  if (!v) { el.hidden = true; return; }
  el.hidden = false;
  const h = v.hold;
  let [word, cls] = h ? (HOLD_PILL[h.level] || HOLD_PILL.HOLD) : (""","""  const v = s.voice, stateOf = typeof window !== "undefined" ? window.PanelState : null;
  el.hidden = false;
  if (!v) {      // 25 Dec: the card never leaves the page. The last words of this trade stay, dated; another trade's do not
    const id = s.pos ? [s.pos.key, s.pos.t_in].join("|") : "flat";
    const keep = !!el._body && el._id === id && (!stateOf || stateOf.set(el, "old", { id, at: el._at, max: 180, why: "The account's words have not arrived." }));
    if (keep) return;
    if (stateOf) stateOf.set(el, "waiting", { why: "The account's words have not arrived." });
    const wait = `<div class="v-head"><h2>What I would do now</h2></div><p class="v-headline">Waiting for the account's first words.</p>`, p = voiceParts(el);
    if (p) { if (p.body !== wait) { p.live.innerHTML = wait; p.body = wait; } p.inner.innerHTML = ""; p.more = null; p.fold.hidden = true; } else el.innerHTML = wait;
    el.className = "voicecard v-wait"; el._body = "";
    return;
  }
  const h = v.hold;
  el._id = s.pos ? [s.pos.key, s.pos.t_in].join("|") : "flat"; el._at = s.published_s;
  if (stateOf) stateOf.set(el, "live", { id: el._id, at: s.published_s, max: 180 });
  let [word, cls] = h ? heldPill(h) : (""")
r("const now = voiceNow(v),","const now = voiceNow(v, !!h),")
r("`<p class=\"v-headline\">${vesc(plainVoice(v.headline))}</p>` + cond.glance + avw.glance + voiceFrom(h) +","`<p class=\"v-headline\">${vesc(plainVoice(v.headline))}</p>` + voiceFrom(h) + cond.glance +")
r("""${vesc(rest)}</p>` : "";""","""${vesc(plainVoice(rest))}</p>` : "";""")
r("""  const parts = voiceParts(el);      //""","""  if (typeof document !== "undefined" && document.querySelectorAll) for (const g of document.querySelectorAll('[data-glance="voice"]')) {
    const t = h ? "in a trade" : word.toLowerCase(); if (g.textContent !== t) g.textContent = t;
  }
  el._body = body + more;
  const parts = voiceParts(el);      //""")
r("""    if (el._body !== body + more) { el.innerHTML = body + more; el._body = body + more; }""","""    if (el.innerHTML !== body + more) el.innerHTML = body + more;""")
open(P,"w",encoding="utf8",newline="").write(s)

P="D:/ApexOptions/apex/static/held.js"
s=open(P,encoding="utf8",newline="").read()
r("""  window.showHeldEvidence=frame=>{""","""  // 25 Dec: the strip keeps its place. The last figures of the same fill stay, dated, for up to three minutes; with no trade,
  // or another fill, the cells are emptied and one line says so.
  let kept=null;
  function rest(p){
    const id=p?JSON.stringify([p.strike,p.rr,p.t_in??p.time_in]):null, ps=window.PanelState;
    if(panel.hidden)panel.hidden=false;
    if(kept&&id===kept.id&&(ps?ps.set(panel,'old',{id,at:kept.at,max:180,why:'The six readings of this trade have not arrived.'}):true))return;
    kept=null;
    ps?.set(panel,p?'waiting':'none',{word:'NO TRADE',why:p?'The six readings of this trade have not arrived.':'Shown while a trade is on.'});
    put(title,p?'Waiting for the six readings':'No trade on');
    put(note,'The six market readings, at entry and now');
    for(const c of cells){put(c.prior,'—');put(c.current,'—');if(c.current.className)c.current.className='';}
  }
  window.showHeldEvidence=frame=>{""")
r("""      if(!panel.hidden) panel.hidden=true;
      return;""","""      rest(p&&!p.unresolved&&!p.adjustment?p:null);
      return;""")
r("""`Held · ${a.strike} ${a.side}${p.mark_stale?' · stale mark':''}`""","""`${a.strike} ${a.side==='CE'?'CALL':'PUT'}${p.mark_stale?' · old price':''}`""")
r("'Weighted points · pre-trigger → now':'Entry unavailable · current points only'","'Points at entry → now':'Points now (entry not recorded)'")
r("""    if(panel.hidden) panel.hidden=false;
""","""    if(panel.hidden) panel.hidden=false;
    const id=JSON.stringify([p.strike,p.rr,p.t_in??p.time_in]),at=a.at??frame.at;
    kept={id,at};
    window.PanelState?.set(panel,'live',{id,at,max:180});
""")
r("""  window.showHeldEvidence=frame""","""  rest(null);
  window.showHeldEvidence=frame""")
open(P,"w",encoding="utf8",newline="").write(s)

P="D:/ApexOptions/apex/static/session-panel.js"
s=open(P,encoding="utf8",newline="").read()
r("s.published_s-p.at>2.2||!Array.isArray(p.candidates))return f;","s.published_s-p.at>4.5||!Array.isArray(p.candidates))return f;   // context only; a score still needs the exact stamp")
import re
pt=open("D:/ApexOptions/research/ui30/doc194/02_work/final/02.patch",encoding="utf8").read().split("\n")
i=next(k for k,l in enumerate(pt) if l.startswith("@@ -472,29 +472,41 @@")); 
h=[]
for l in pt[i+1:]:
    if l.startswith("@@") or l.startswith("---"): break
    h.append(l)
old="\n".join(l[1:] for l in h if not l.startswith("+")); new="\n".join(l[1:] for l in h if not l.startswith("-"))
r(old,new)
open(P,"w",encoding="utf8",newline="").write(s)
