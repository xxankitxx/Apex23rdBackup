"""Offline drill-down on closed sessions, no server, no CDN."""
import json
from score import OUT, NAMES, MAIN


def render(days,done,idx,trades,coverage):
    payload=dict(names=NAMES,main=MAIN,days=sorted(done),expected=len(coverage['days']),
                 daily={d:{k:idx[d,k] for k in NAMES} for d in sorted(done)},orders=trades)
    html=r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Apex Options | All-in replay</title>
<style>
:root{color-scheme:light;--ink:#162c3b;--sub:#536673;--pos:#006749;--neg:#ac381f;--stroke:#d6dfe5}
*{box-sizing:border-box}body{margin:0;background:#f4f6f8;color:var(--ink);font:15px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}
header{background:#0c263a;color:white;padding:24px 4vw}main{width:min(1500px,94%);margin:auto}h1{font-size:clamp(24px,3vw,37px);font-weight:620;letter-spacing:-1.3px;margin:5px 0}
header span{color:#93dfc7;font-size:12px;font-weight:700;letter-spacing:1.5px}header p{max-width:1000px;color:#cadae2;margin:8px 0}
h2{font-size:20px;margin:24px 0 8px}p{color:var(--sub);margin:6px 0 12px}select,button{font:inherit;background:white;color:var(--ink);border:1px solid #aab9c3;padding:7px 10px;border-radius:5px}
#cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:15px}article,.sheet{background:white;border:1px solid var(--stroke);border-radius:9px}
article{padding:16px}article h3{font-size:16px;margin:0}article strong{display:block;font-size:28px;padding:3px 0}small{color:var(--sub);font-size:13px}
.controls{margin:18px 0;display:flex;gap:10px;flex-wrap:wrap;align-items:center}.sheet{overflow:auto;margin:12px 0 18px}
table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:14px}th,td{text-align:right;padding:9px 12px;border-bottom:1px solid #e5eaf0}
td:first-child,th:first-child{text-align:left;position:sticky;left:0;background:white}thead th,thead th:first-child{background:#e4ebf1;color:#2b4353;font-size:12px}
#sessions thead th[colspan]{text-align:center;border-left:1px solid #c4d3dd}
#sessions tbody tr{cursor:pointer}#sessions tbody tr:hover td,#sessions tr.selected td{background:#e0f5f1}#sessions tr.excluded td{background:#fff0da}
button{cursor:pointer;font-weight:600;font-size:13px}button:focus-visible{outline:3px solid #2285bb}.gain{color:var(--pos)}.loss{color:var(--neg)}
#detail{scroll-margin-top:10px}#detail h3{margin:12px 0 2px}#detail .sheet{margin:6px 0 16px}footer{font-size:13px;padding:22px 0 34px}
</style>
<header><span>APEX OPTIONS &nbsp; / &nbsp; REPLAY 150 &nbsp; / &nbsp; <b id="progress"></b></span>
<h1>Summit and three proposed changes</h1>
<p>One account per strategy. ₹100,000 starts each session. All affordable 65-unit lots, one trade at a time. Summit uses the 18 December rules. Figures in rupees are simulated. No broker fills or contract notes were available.</p></header>
<main>
<div class="controls">
<label>Prices and charges <select id="mode"><option value="touch">Ask to bid + fees</option><option value="depth">Five levels + fees</option><option value="stress">Ask to bid + 25 bp each side + fees</option><option value="fees">Last trade + fees</option><option value="gross">Engine gross</option></select></label>
<label>Dates <select id="month"><option value="">All sessions</option><option value="2026-12">December</option><option value="2026-11">November</option><option value="2026-10">October</option></select></label>
<label>Compare <select id="set"><option value="main">Summit vs all three changes</option><option value="exits">Plan and pressure exits</option><option value="individual">Each change alone</option><option value="pairs">Two changes together</option><option value="all">All eight accounts</option></select></label>
</div><div id="cards"></div><p id="coverage"></p>
<h2>Session results</h2><p>Choose a date for every entry and exit. N counts completed trades. W and L use the selected pricing. Excluded dates appear in amber. A dash means a price could not be verified.</p>
<div class="sheet" id="sessions"></div>
<section id="detail"><h2 id="date"></h2><p id="desc"></p><div id="fills"></div><button onclick="window.scrollTo(0,0)">Back to summary ↑</button></section>
<footer>Clock uses fixed seconds and pooled variance. Plan gives both pullback sources the same management on matching setups. Pressure requires a losing bid, a failed break confirmed by both premiums and futures, and agreement from at least two market signals. <a href="comparison.csv">Day comparison</a> · <a href="trades.csv">Trade ledger</a> · <a href="runs.csv">Coverage</a> · <a href="../../../../docs/150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md">Findings</a></footer></main>
<script>
const D=__DATA__, $=s=>document.getElementById(s), names=D.names,
sets={main:D.main,exits:["conductor","trial_plan","trial_pressure","trial_plan_pressure"],individual:["conductor","trial_clock","trial_plan","trial_pressure"],pairs:["conductor","trial_clock_plan","trial_plan_pressure","trial_clock_pressure"],all:Object.keys(names)};
let active,mode,keys,days,usable;
function fmt(v,n=0){return v==null?'—':Number(v).toLocaleString('en-IN',{minimumFractionDigits:n,maximumFractionDigits:n})}
function cash(v,n=0){return v==null?'—':'<b class="'+(v<0?'loss':v>0?'gain':'')+'">'+(v>0?'+':'')+fmt(v,n)+'</b>'}
function esc(v){return String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')}
const sum=a=>a.reduce((a,b)=>a+b,0), head=ar=>'<tr>'+ar.map(v=>'<th>'+v+'</th>').join('')+'</tr>',
row=ar=>'<tr>'+ar.map(v=>'<td>'+v+'</td>').join('')+'</tr>';
function show(d){
 active=d;
 document.querySelectorAll('#sessions tbody tr').forEach(r=>r.classList.toggle('selected',r.dataset.day==d));
 $('date').textContent=d+'  /  trade ledger';
 $('desc').textContent=usable.includes(d)?'All entries and exits in IST. The order of trades comes from the engine. Charges and executable quantities are recalculated in each scenario.':'This session is outside the common comparison. Results below are for diagnosis only.';
 $('fills').innerHTML=keys.map(k=>{
 const r=D.daily[d][k], ts=D.orders.filter(t=>t.day==d&&t.account==k), m=mode=='gross'?'':mode+'_';
 return '<h3>'+names[k]+' &nbsp; '+cash(r[mode],2)+'</h3>'+
 (r[mode]!=null?'<small>Winning trades '+cash(r[m+'won']??r.gross_won,2)+' · losing trades '+cash(r[m+'lost']??r.gross_lost,2)+' · charges '+fmt(r[m+'charges']??0,2)+'</small>':'<small>'+esc(ts.find(t=>t[m+'issue'])?.[m+'issue'])+'. Following balances unknown.</small>')+
 (ts.length?'<div class="sheet"><table><thead>'+head(['Source','Exit plan','Contract','In','Out','Units','Buy','Sell','Gross paper','Fees','P&L','Cash','Reason'])+'</thead><tbody>'+
 ts.map(t=>row([esc(t.instance),esc(t.plan),esc(t.contract.split('|').slice(-3).join(' ')),t.entry_time,t.exit_time,fmt(t[m+'qty']),fmt(t[m+'entry'],3),fmt(t[m+'exit'],3),cash(t.gross,2),fmt(m?t[m+'charges']:0,2),cash(m?t[m+'pnl']:t.gross,2),fmt(t[m+'capital'],2),esc(t.reason)])).join('')+'</tbody></table></div>':'<p>No closed trades</p>')}).join('');
}
function refresh(){
 mode=$('mode').value;keys=sets[$('set').value];days=D.days.filter(d=>d.startsWith($('month').value));
 usable=days.filter(d=>keys.every(k=>{let r=D.daily[d][k];return r.status=='scored'&&r.closed&&r[mode]!=null}));
 const m=mode=='gross'?'':mode+'_';
 $('progress').textContent=D.days.length+' OF '+D.expected+' TAPES COMPLETE';
 $('cards').innerHTML=keys.map(k=>{
 const all=usable.map(d=>D.daily[d][k]),v=all.map(r=>r[mode]),tot=s=>sum(all.map(r=>r[s]));
 return '<article><h3>'+names[k]+'</h3>'+(v.length?'<strong>'+cash(sum(v))+'</strong>'+v.filter(x=>x>0).length+' up · '+v.filter(x=>x<0).length+' down · '+v.filter(x=>x==0).length+' flat<br>'+tot('trades')+' trades · '+tot(m+'wins')+'W / '+tot(m+'losses')+'L<br>'+(k===keys[0]?'Reference':('Change vs Summit '+cash(sum(v)-sum(usable.map(d=>D.daily[d][keys[0]][mode])))))+'<br><small>Worst '+cash(Math.min(...v))+' · best '+cash(Math.max(...v))+'</small>':'<p>No common priced sessions</p>')+'</article>'}).join('');
 $('coverage').textContent='Totals use '+usable.length+' of '+days.length+' completed dates for this selection. 19 October has defective quotes. Insufficient depth or missing quotes exclude the date for all selected accounts.';
 $('sessions').innerHTML='<table><thead><tr><th></th>'+keys.map(k=>'<th colspan="3">'+names[k]+'</th>').join('')+'</tr>'+head(['Day',...keys.flatMap(()=>['N','W / L','P&L'])])+'</thead><tbody>'+days.map(d=>'<tr class="'+(usable.includes(d)?'':'excluded')+'" data-day="'+d+'"><td><button>'+d+'</button></td>'+keys.map(k=>{let r=D.daily[d][k];return '<td>'+r.trades+'</td><td>'+(r[mode]==null?'—':r[m+'wins']+' / '+r[m+'losses'])+'</td><td>'+cash(r[mode],2)+'</td>'}).join('')+'</tr>').join('')+'</tbody></table>';
 document.querySelectorAll('#sessions tbody tr').forEach(r=>r.onclick=()=>{show(r.dataset.day);$('detail').scrollIntoView()});
 $('detail').hidden=!days.length;if(days.length)show(days.includes(active)?active:(days.findLast(d=>usable.includes(d)&&keys.slice(1).some(k=>D.daily[d][k][mode]!==D.daily[d][keys[0]][mode]))||days.at(-1)));
}
document.querySelectorAll('select').forEach(s=>s.onchange=refresh);refresh();
</script></html>'''
    (OUT/"comparison.html").write_text(html.replace("__DATA__",json.dumps(payload,ensure_ascii=False,allow_nan=False).replace("<",r"\u003c")).replace('../..//docs','../../docs'),"utf8")
