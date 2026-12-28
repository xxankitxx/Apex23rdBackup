P="D:/ApexOptions/apex/static/app.js"
raw=open(P,encoding="utf-8",newline="").read(); assert raw.count("\r\n")==raw.count("\n"); s=raw.replace("\r\n","\n")
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub('''const sinr = (x) => nil(x) ? "—" : (x > 0 ? "+" : "") + inr(x);
''','''const sinr = (x) => nil(x) ? "—" : (x > 0 ? "+" : "") + inr(x);
// 25 Dec (owner's screen): results are whole rupees everywhere, the exact figure is the tooltip. Option prices keep their paise.
const wholeRs = (x) => String(x ?? "").replace(/₹([+\\-−]?)([\\d,]+\\.\\d+)/g, (m, sign, n) => `₹${sign}${Math.round(+n.replace(/,/g, "")).toLocaleString("en-IN")}`);
''')
sub("Account ${sinr2(ra.net)} after charges${ra.est","Account ${sinr(ra.net)} after charges${ra.est")
sub("` for premium · ${inr2(t.buy_fee)} buy charge · ${inr2(t.fill_entry * qty + t.buy_fee)} debited`","` for premium · ${inr(t.buy_fee)} buy charge · ${inr(t.fill_entry * qty + t.buy_fee)} debited`")
sub('''const res = ra ? `<b class="rs ${tone(ra.net)}">${sinr2(ra.net)}</b>''','''const res = ra ? `<b class="rs ${tone(ra.net)}" title="${sinr2(ra.net)}">${sinr(ra.net)}</b>''')
sub("${la ? `${sinr2(la.net)} after charges` : sinr(lt.pnl_rs)}","${la ? `${sinr(la.net)} after charges` : sinr(lt.pnl_rs)}")
sub('''<span class="${tone(ba.day_rs)}">${sinr2(ba.day_rs)}</span> after charges''','''<span class="${tone(ba.day_rs)}" title="${sinr2(ba.day_rs)} after charges. ${prEsc(how)}">${sinr(ba.day_rs)}</span> after charges''')
sub('''` · cash off ${inr2(ba.residual_rs)}`''','''` · <span title="${inr2(ba.residual_rs)}">cash off ${Math.abs(ba.residual_rs) < 1 ? "by under ₹1" : inr(ba.residual_rs)}</span>`''')
sub('''<td class="r rs ${tone(ta.net)}">${sinr2(ta.net)}<small>''','''<td class="r rs ${tone(ta.net)}" title="${sinr2(ta.net)} after charges">${sinr(ta.net)}<small>''')
sub('''maximumFractionDigits:2, minimumFractionDigits:2});
function summitLabel''','''maximumFractionDigits:0});
function summitLabel''')
sub('''<strong class="${row?.active ? tone(row.gross) : ""}">''','''<strong class="${row?.active ? tone(row.gross) : ""}"${row?.active && Number.isFinite(row.gross) ? ` title="${sinr2(row.gross)}"` : ""}>''')
sub("· charges ${Number.isFinite(t.fees_rs) ? inr2(t.fees_rs) : \"—\"} ·","· charges ${Number.isFinite(t.fees_rs) ? inr(t.fees_rs) : \"—\"} ·")
sub('''<span>${prEsc(window.ApexBooks ? window.ApexBooks.text(e.x) : e.x)}</span></li>`).join("");''','''<span title="${prEsc(e.x)}">${prEsc(wholeRs(window.ApexBooks ? window.ApexBooks.text(e.x) : e.x))}</span></li>`).join("");''')
open(P,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n")); print("written")
