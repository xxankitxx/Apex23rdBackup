import re
p='research/ui30/doc194/12_work/app.js'; s=open(p,encoding='utf-8',newline='').read(); assert s.count('\r\n')>1000
def sub(a,b):
    global s; a=a.replace('\n','\r\n'); b=b.replace('\n','\r\n'); assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
sub('let futId = -1, receipt = null,','''// 25 Dec (doc 194): the sold line in at most twelve words. The full record stays folded under it. Display only.
const SOLD_BOOK = { apex_edge: "Pullback", spot_orb45: "Opening range", noise_brk: "Breakout", ts_c20_9y: "Leader", c20_9y: "Leader", spot_pb45: "Filler" };
const SOLD_WHY = { TARGET: "target", LOCK: "profit lock", STOP: "stop", TIME: "time limit", BOOK: "level reached", TRAIL: "trailing stop", FWD_TRAIL: "trailing stop", FLOOR: "profit floor" };
function soldLine(t) {
  const a = acctOf(t), rs = a ? a.net : t.pnl_rs, hold = nil(t.hold_s) ? hm(t.time_out) - hm(t.time_in) : t.hold_s;
  const basis = !a ? "before charges" : a.adj ? "recovery adjustment" : a.unpriced ? "unpriced" : a.legs.includes("unknown") ? "basis unknown" : a.est ? "best-price estimate" : "full-size prices";
  return { rs, words: [SOLD_BOOK[t.src] || "Other book", `${Math.round(t.strike)} ${{ CE: "CALL", PE: "PUT" }[t.rr] || t.rr}`].join(" ") +
    ` · ${SOLD_WHY[code(t.reason)] || "exit rule"} · ${Math.max(0, Math.round(hold / 60))} min · ${basis}` };
}
let futId = -1, receipt = null,''')
sub('''      setBand("receipt", `<div class="pb-receipt"><span class="lbl">CLOSED</span>''','''      const so = soldLine(t);
      setBand("receipt", `<div class="pb-receipt"><span class="lbl">SOLD</span><b class="sold-rs rs ${tone(so.rs)}">${sinr(so.rs)}</b><span class="sold-line">${prEsc(so.words)}</span></div>
        <details class="sold-more"><summary>Prices and charges</summary><div class="pb-receipt">''')
sub('''plainWhy(t.reason))}</span>` : ""}</div>`);
      $("posband").dataset.state = "";''','''plainWhy(t.reason))}</span>` : ""}</div></details>`);
      $("posband").dataset.state = "";''')
open(p,'w',encoding='utf-8',newline='').write(s)
