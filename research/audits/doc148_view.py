"""Static HTML with expandable evidence. No dependencies outside the generated file."""
import html
from doc148_forward import read
from doc148_study import OUT, DEC

def money(n):
    return ("−" if n<0 else "+" if n>0 else "")+"₹"+f"{abs(n):,.0f}"

def mark(v):
    return f'<b class="{"pos" if v>0 else "neg" if v<0 else "flat"}">{money(v) if v else "No trade"}</b>'

def main():
    days=read("daily").query('day>=@DEC')
    a=read("trades").query('day>=@DEC')
    sims=read("routes").query('day>=@DEC')
    rows=read("checked_routes").query('day>=@DEC')
    groups={"recorded":"Recorded decisions","PB_OR":"Apex Edge + Opening Range","PB_OR_failed":"Pair + Failed Break"}
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ApexOptions · December evidence</title>
<style>
body{font:16px/1.5 system-ui,sans-serif;color:#172f40;background:#f3f6f7;margin:auto;max-width:1120px;padding:3vw}
h1,h2,p{margin:.35em 0}h1{font-size:clamp(28px,4vw,48px);line-height:1.15;letter-spacing:-1px}
h2{font-size:21px;margin:25px 0 10px}p{max-width:880px}
small,.sub,footer{color:#435f70} .k{font-size:13px;letter-spacing:1.6px;font-weight:bold;color:#126162}
nav,.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
article,details{background:white;border-radius:10px;border:1px solid #d9e3e6}
article{padding:16px}article strong{font-size:26px;display:block}article b{font-size:18px}
nav{margin:22px 0 16px}hr{border:0;border-top:1px solid #e0e7e7}
.pos{color:#006951}.neg{color:#ab3822}.flat{color:#5a6d77}
.chart{height:45px;display:flex;align-items:center;gap:3px;margin:10px 0;background:linear-gradient(transparent 49%,#9eaeb4 49%,#9eaeb4 51%,transparent 51%)}
i{display:block;flex:1;position:relative;border-radius:1px}summary,.hdr{display:grid;grid-template-columns:1fr 1fr 1fr 1fr;align-items:center;gap:4px;text-align:right;padding:8px 14px;cursor:pointer}
.hdr{cursor:default;font-weight:650;color:#40596b;font-size:14px}.hdr span:first-child,summary span{text-align:left}
summary span:before{content:"＋ ";color:#13645d}details[open] span.day:before{content:"− "}
details{margin:4px 0}details[open]{padding-bottom:12px}summary:hover{background:#e6f1f1}summary::-webkit-details-marker{display:none}
summary b,.row b{font-variant-numeric:tabular-nums}
.grid{margin:8px 14px}.row{font-size:13px;border-top:1px solid #e4ecee;padding:6px 0}.row b{float:right}
.grid h3{font-size:14px;margin:6px 0}.note{padding:0 14px;font-size:14px;color:#455c67}
footer{margin-top:18px;font-size:14px}a{color:#145868} @media(max-width:780px){nav,.grid{grid-template-columns:1fr}summary,.hdr{font-size:12px;padding:8px 4px;grid-template-columns:65px repeat(3,1fr)}}
</style>
<header class=k>APEXOPTIONS &nbsp; / &nbsp; PAPER AUDIT &nbsp; / &nbsp; 01–18 DEC 2026</header>
<h1>What survived trading costs?</h1>
<p>14 sessions with ₹100,000 each morning, one position and all affordable lots. All three columns use ask to buy, bid to sell and illustrative charges. The alternatives reuse recorded signals selected with hindsight.</p>
<nav>''']
    for g,title in groups.items():
        z=days if g=="recorded" else sims[sims.route==g]
        p=z.fees
        page.append(f'<article>{title}<strong>{mark(p.sum())}</strong>{sum(p>0)} up · {sum(p<0)} down · {sum(p==0)} flat<div class="chart">')
        for date,n in zip(z.day,p):
            h=abs(n)/120000*50
            page.append(f'<i title="{date} {money(n)}" style="height:{h}%;top:{-h/2 if n>0 else h/2}%;background:{"#09806e" if n>0 else "#c5533e"}"></i>')
        page.append(f'</div>Median day &nbsp; {mark(p.median())}<br>Worst day &nbsp; {mark(min(p))}<hr>Without best day<br>{mark(p.sum()-max(p))}</article>')
    page.append('''</nav><p class=sub>The pair had fewer losses. Failed Break added ten trades, including a loss on a day the pair won. Both missed three of the original seven large winners.</p>
<h2>Open a day to compare individual trades</h2>
<div class=hdr><span>December</span><span>Recorded</span><span>Pair</span><span>Pair + reversal</span></div>''')
    for d in days.itertuples():
        day=d.day
        page.append(f'<details><summary><span class=day>{day[-2:]} Dec</span>{mark(d.fees)}')
        for key in list(groups)[1:]:
            v=sims[(sims.day==day)&(sims.route==key)].fees.item()
            page.append(mark(v))
        page.append(f'</summary><div class=note>Original gross booked high {money(d.high)} · Gross close {money(d.recorded)} · {d.n} trades · {d.wins} gross winners</div><div class=grid>')
        for key,title in groups.items():
            page.append(f'<section><h3>{title}</h3>')
            trades=a[a.day==day] if key=="recorded" else rows[(rows.day==day)&(rows.route==key)]
            if not len(trades):page.append('No eligible trade')
            for t in trades.itertuples():
                if key=="recorded":
                    tag,book,price,qty,value=t.time_in,t.src,(t.entry_ask,t.exit_bid),t.fees_qty,t.fees_pnl
                    contract=f"{t.strike:.0f} {t.rr}"
                else:
                    tag,book,price,qty,value=t.entry_time,t.book,(t.ask,t.bid),t.qty,t.pnl
                    contract=" ".join(t.contract.split("|")[-2:])
                page.append(f'<div class=row>{mark(value)}{tag} · {html.escape(book)}<br>{html.escape(contract)} · {qty:.0f} × {price[0]:.2f} → {price[1]:.2f}</div>')
            page.append('</section>')
        page.append('</div></details>')
    page.append('''<footer>Daily bars use a common scale and calendar order. Values are rounded independently to rupees. These are recorded paper decisions and hypothetical source combinations, without guaranteed liquidity or broker execution. The exact 18 December policy ran for one session. <a href="../../../docs/148_DAILY_CONSISTENCY_AND_EXECUTION_AUDIT_19DEC.md">Read the method and limitations</a>.</footer></html>''')
    (OUT/"december.html").write_text("\n".join(page),encoding="utf-8")


if __name__=="__main__":
    main()
