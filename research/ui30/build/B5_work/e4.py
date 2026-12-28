P="D:/ApexOptions/apex/static/commentary.js"
s=open(P,encoding="utf8",newline="").read()
assert "\r\n" in s; s=s.replace("\r\n","\n")
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def cut(a,z,b):
    global s
    i=s.index(a); j=s.index(z,i); s=s[:i]+b+s[j:]
r("everything optional, absent ⇒ panel hidden:","everything optional; absent ⇒ the last picture stays, dated (25 Dec):")
r("""  ENTRY_CARD_S: 20,       // entry card visible for the first 20 s of a trade, then the verdict card takes the slot
  REVIEW_S: 60,           // review card + panel stay 60 s after the exit
""","""  ONE_S: 60,              // the one remark on the page changes at most once a minute, a warning at once
""")
r('const VHUE = { "HOLD": "--v-hold", "WATCH": "--v-watch", "EXIT-SOON": "--v-exit" };\n',"")
r('const cmt = { nodes: new Map(), state: "", posKey: "", lastWarnKey: "", closedAt: 0, shown: false, grade: "" };','const cmt = { nodes: new Map(), posKey: "", lastWarnKey: "", shown: false, one: null, oneAt: 0 };')
cut("function cmtShow(on) {","function flashWarn","""// 25 Dec: the panel keeps its place all day; nothing on the page is hidden or shown by a trade starting or ending
function cmtShow() { const sec = $("cmt"); if (sec && sec.hidden) sec.hidden = false; cmt.shown = true; }

// The one remark on the page itself (#oneRemark). A warning shows at once and stays its minute; otherwise the newest
// remark that is more than plain information replaces it, at most once a minute. The full list is in the fold.
const RANK = { warning: 3, caution: 2, lesson: 1, praise: 1, confidence: 1, information: 0 };
const firstWords = (t) => { const a = String(t || "").trim(), k = a.search(/[.;!?](\\s|$)| — /); const b = k > 24 ? a.slice(0, a[k] === " " ? k : k + 1) : a; return b.replace(/;$/, "."); };
function pickOne(list, now, cur, curAt) {
  const its = (list || []).filter(x => x && x.key && x.text && x.tone !== "review").sort((a, b) => (b.t || 0) - (a.t || 0));
  if (!its.length) return null;
  const at = (x) => (x.time ? hms(x.time) : -Infinity), here = cur && its.find(x => itemKey(x) === itemKey(cur));
  const warn = its.find(x => x.tone === "warning" && now - at(x) < CMT.ONE_S);
  if (warn) return warn;
  if (here && now - curAt < CMT.ONE_S) return here;
  const fresh = its.filter(x => now - at(x) < 3 * CMT.ONE_S);
  return fresh.sort((a, b) => (RANK[b.tone] || 0) - (RANK[a.tone] || 0) || (b.t || 0) - (a.t || 0))[0] || its[0];
}
const ONE_WORD = { warning: "WARNING", caution: "CAREFUL", lesson: "LESSON", praise: "GOOD", confidence: "GOOD", information: "NOTE" };
const bookSays = (t) => { const N = typeof window !== "undefined" && window.ApexBooks; return N ? N.text(String(t || "")) : String(t || ""); };
function lastTrade(s) {
  const t = (s.trades || [])[0]; if (!t) return null;
  const acct = t.true_fill === true, own = typeof t.net_rs === "number" && isFinite(t.net_rs), rs = acct ? (own ? t.net_rs : null) : t.pnl_rs;
  const side = (t.rr || t.side) === "CE" ? "CALL" : (t.rr || t.side) === "PE" ? "PUT" : "";
  return { time: t.time_out || "", what: `${t.strike ?? ""} ${side}`.trim(), rs, money: rs == null ? "account result unknown" : `${sinr(rs)}${acct ? " after charges" : " at rule prices"}`, why: t.reason || "" };
}
function renderOne(s, now, list) {
  const el = $("oneRemark"); let h, tn = "";
  if (s.pos) {
    const x = pickOne(list, now, cmt.one, cmt.oneAt);
    if (!x) { cmt.one = null; h = `<b>NOTE</b><span>No remark on this trade yet.</span>`; }
    else {
      if (!cmt.one || itemKey(cmt.one) !== itemKey(x)) cmt.oneAt = now;
      cmt.one = x; tn = TONES.has(x.tone) ? x.tone : "information";
      const full = bookSays(x.text);
      h = `<time>${esc((x.time || "").slice(0, 8))}</time><b>${ONE_WORD[tn] || "NOTE"}</b><span title="${esc(full)}">${decorate(firstWords(full), x.slots)}</span>`;
    }
  } else {
    cmt.one = null;
    const t = lastTrade(s);
    h = t ? `<time>${esc(t.time)}</time><b>LAST TRADE</b><span>${esc(t.what)} · <i class="n ${t.rs == null ? "" : tone(t.rs)}">${esc(t.money)}</i></span>` : `<b>NOTE</b><span>No trade yet today.</span>`;
  }
  if (el) { setH(el, h); const c = "one-remark" + (tn ? " tone-" + tn : ""); if (el.className !== c) el.className = c; }
}
function remarkCount(n) {
  if (!document.querySelectorAll) return;
  for (const g of document.querySelectorAll('[data-glance="remark"]')) { const t = `${n} remark${n === 1 ? "" : "s"}`; if (g.textContent !== t) g.textContent = t; }
}

""")
cut("function setVerdict(v) {","function renderFeed(","")
r("p.lastElementChild","p.lastElementChild",0)
r("setH(p, decorate(x.text, x.slots));","setH(p, decorate(bookSays(x.text), x.slots));")
r("""wait.textContent = "Watching the trade — the first remark prints as soon as there is something to say.";""","""wait.textContent = "No remark yet.";""")
r("""  const cut = !cmtAll.on && feed.scrollHeight > feed.clientHeight + 2;
""","""  const cut = !cmtAll.on && n > 3;                       // the last three stand in full; the rest open on the button
""")
r("btn.hidden = !(cut || (cmtAll.on && n > 2));","btn.hidden = n <= 3;")
r('"Show fewer · newest only" : `Show all ${n} remarks in full`','"Show the last three" : `Show all ${n} remarks`')
r("the feed stays a fixed window so the page does not jump, but it no longer hides text\n// without saying so. When the remarks do not fit, the last visible line fades and a button opens the whole feed.",
  "the feed never hides text without saying so. 25 Dec: the last three remarks, each in\n// full; a button opens the whole feed.")
r("`<li>${decorate(l, card.slots)}</li>`","`<li>${decorate(bookSays(l), card.slots)}</li>`")
i=s.index("function renderVerdictCard(")
tail=s[i:]
a=tail.index("    // docs/184 (183 C-02): on a true-fill"); b=tail.index("\n    return;",a)
keep=tail[a:b]
keep="\n".join(l[2:] if l.startswith("    ") else l for l in keep.split("\n"))
s=s[:i]+"""// 25 Dec: the closed trade's card stays until the next purchase (it was taken away after 60 seconds). The engine's own card
// lives a minute; it is kept here for as long as the same trade is the last one, and rebuilt from the trades list after a reload.
function renderReview(s, rc) {
  const t = (s.trades || [])[0] || {};
  renderCard("cmtreview", rc);
"""+keep+"""
    return;
}

function renderCommentary(s, now) {
  const sec = $("cmt"); if (!sec) return;
  const c = s.commentary || null, p = s.pos, old = isStale();
  const list = (c && c.items) || [];
  cmtShow();
  for (const id of ["cmtstate", "cmtgrade", "cmtvcard"]) { const e = $(id); if (e && !e.hidden) e.hidden = true; }     // no second verdict (R12), no grade
  const clk = (old ? "OLD " : "") + (s.now || "").slice(11); if ($("cmtclock").textContent !== clk) $("cmtclock").textContent = clk;
  const day = (s.now || "").slice(0, 10);
  if (cmt.day && cmt.day !== day) { cmt.review = null; cmt.posKey = ""; cmt.last = null; }
  cmt.day = day;
  if (p) {
    const key = p.key + p.time_in;
    if (key !== cmt.posKey) {                           // a new trade: wipe the feed
      cmt.posKey = key; cmt.lastWarnKey = ""; cmt.review = null; cmt.last = null; cmt.one = null;
      for (const li of cmt.nodes.values()) li.remove(); cmt.nodes.clear();
      $("cmtreview").hidden = true;
    }
    if (sec.dataset.state !== "HOLD") sec.dataset.state = "HOLD";
    if (old && cmt.nodes.size) return;                  // frozen: the last picture stays, its clock says OLD
    if (c) cmt.last = list; const its = c ? list : cmt.last || [];      // a publication without remarks is not a trade without them
    renderOne(s, now, its);
    const n = renderFeed(its); remarkCount(n);
    setH($("cmtreason"), n ? `${n} remark${n === 1 ? "" : "s"} on this trade` : "No remark yet");
    renderTimeline(s, p, now, its);
    renderCard("cmtentry", c && c.entry_card && (c.entry_card.lines || []).length ? { ...c.entry_card, grade: null } : null);
    return;
  }
  // flat: the last trade, with its review, stays until the next purchase
  if (old && cmt.reviewed) return;
  cmt.posKey = ""; cmt.reviewed = true;
  if (sec.dataset.state !== "REVIEW") sec.dataset.state = "REVIEW";
  $("cmtentry").hidden = true;
  renderOne(s, now, list);
  const t = (s.trades || [])[0], seen = c && c.review_card;
  if (seen) {
    const post = list.filter(x => x.tone === "review" || x.kind === "review" || x.tone === "lesson" || x.tone === "praise");
    if (c.review && !post.some(x => itemKey(x) === itemKey(c.review))) post.unshift(c.review);
    cmt.review = { of: t ? t.time_out : seen.time, card: { ...seen, grade: null }, post };
  }
  if (t && cmt.review && cmt.review.of && t.time_out && cmt.review.of !== t.time_out) cmt.review = null;      // another trade's review is never kept
  const rc = cmt.review ? cmt.review.card : t ? { lines: [], pnl_rs: t.pnl_rs, ret_pct: t.ret_pct, time: t.time_out, true_fill: t.true_fill, net_rs: t.net_rs } : null;
  if (!rc) { $("cmtreview").hidden = true; setH($("cmtreason"), "No trade yet today"); renderFeed([]); remarkCount(0); return; }
  const last = lastTrade(s) || {};
  setH($("cmtreason"), `Last trade · <b class="n">${esc(last.time || rc.time || "")}</b> ${esc(last.what || "")}${last.why ? ` · ${esc(last.why)}` : ""}`);
  const n = renderFeed(cmt.review ? cmt.review.post : []); remarkCount(n);
  renderReview(s, rc);
}
"""
open(P,"w",encoding="utf8",newline="").write(s.replace("\n","\r\n"))
