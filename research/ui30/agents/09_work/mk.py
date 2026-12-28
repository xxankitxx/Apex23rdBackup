t=open('proto.html',encoding='utf8').read(); H,B=t.split('</style>'); H+='''
.tb{padding:12px 18px}.tb table{width:100%;border-collapse:collapse;font-size:16px;margin-top:6px}.tb td{height:40px;border-top:1px solid #1b3040}.tb td:last-child{text-align:right;font-weight:700}
.lights{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding:12px 14px;height:96px}.lights div{background:#102636;border-radius:8px;padding:10px 14px}.lights b{display:block;font-size:20px}
</style>'''
low='''<section class="card tb"><div class=lbl>TODAY'S TRADES</div><table><tr><td>09:32<td>Opening range book<td>25400 CALL<td class=g>+₹3,120<tr><td>10:02<td>Pullback book<td>25450 PUT<td class=r2>−₹1,919</table></section>
<section class="card lights"><div>Chart, calls<b class=r2>Against</b></div><div>Chart, puts<b class=g>In favour</b></div><div>Next 2 min<b>No lean</b></div><div>Indicators<b class=r2>72 down · 1 up</b></div></section>
<section class="card tb"><div class=lbl>JUST HAPPENED</div><table><tr><td>09:40:53<td colspan=2>Bharti Airtel: sellers for 2 minutes<td><tr><td>09:40:40<td colspan=2>Futures stopped confirming<td><tr><td>09:39:37<td colspan=2>Half the gain is gone<td></table></section>
<section class="card tb"><div class=lbl>PAPER ACCOUNTS</div><table><tr><td>Pair (live)<td>Holding<td class=g>+₹1,201<tr><td>Yesterday’s account<td>Holding<td class=r2>−₹812<tr><td>Pair + profit floor<td>Holding<td class=g>+₹310<tr><td>Pair + Leader + Breakout<td>Flat<td class=r2>−₹1,520<tr><td>Pair, Opening range +20%<td>Holding<td class=g>+₹1,201</table></section>'''+''.join(f'<section class="card fold"><b>{x}</b><span class=lbl>open ▾</span></section>' for x in('Futures chart and trigger','Indicators and setups','Forecast','Option money and walls','Ten contracts','Other books','Records and how it works','System health'))
i=B.rindex('</main>'); open('proto_held.html','w',encoding='utf8').write(H+B[:i]+low+'</main>')
F=B[:i]
for a,b in (('<span class=bk>Pullback book</span><span class=ct>25500 PUT</span><span class=lbl>11 lots</span>','<span class=bk style="color:#a9c0cd">No trade open</span><span class=ct style="background:none;color:#e8f3f8;border:2px dashed #7fa0b4">25400 CALL</span><span class=lbl>not bought</span>'),
 ('Held <b>9m 56s</b> · leaves in <b>20m 04s</b>','Buying open until <b>15:30</b>'),('PROFIT NOW</div><div class="big g" style="margin-top:4px;font-size:60px">+₹2,753','TODAY, AFTER CHARGES</div><div class="big g" style="margin-top:4px;font-size:60px">+₹1,201'),
 ('<b class=g>+2.9%</b><span class=lbl>best +₹10,650</span>','<b>2 trades</b><span class=lbl>1 lost · 1 won</span>'),('5 of 9 readings','3 of 6 readings'),
 ('<div class=rail><div class=m><i style="left:43%"></i></div><div class=ends><span class=r2>STOP ₹122.40</span><span>PAID ₹136</span><span>NOW ₹140.10</span><span class=g>TARGET ₹163.20</span></div></div>','<div class=rail style="display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:center;font-size:18px"><div><b>Pullback book</b> · watching</div><div><b>Opening range book</b> · done for today</div></div>'),
 ('<div class=off>Books<b>–</b></div><div class=off>Desks<b>–</b></div>','<div class=off>Books<b style="font-size:15px">after the buy</b></div><div class=off>Desks<b style="font-size:15px">after the buy</b></div>'),
 ('Market<b class=r2>−100','Market<b style="font-size:15px">after the buy'),
 ('TODAY</div><b class=g>+₹1,201</b> · 1 won 1 lost','OTHER SIDE</div><b class=g>+68</b> · 25400 PUT'),('TRADES LIKE THIS</div><b>19 of 36</b> won','LAST TRADE</div><b class=r2>−₹1,919</b> · 10:06'),('TIME COST</div><b class=r2>−₹608</b> a minute','CASH READY</div><b>₹1,01,201</b>')):
    assert a in F,a; F=F.replace(a,b)
F=F.replace('card band"','card band" style="border-left-color:#7fa0b4;border-style:dashed;border-left-style:solid"')
open('proto_flat.html','w',encoding='utf8').write(H+F+low+'</main>')
