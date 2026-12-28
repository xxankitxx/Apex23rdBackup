import io
B='D:/ApexOptions/research/ui30/doc194/06_work/fix/apex/static/'
def sub(f,a,b):
    p=B+f; s=io.open(p,encoding='utf8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
    a,b=a.replace('\n',nl),b.replace('\n',nl)
    assert s.count(a)==1,(f,s.count(a),a[:70]); io.open(p,'w',encoding='utf8',newline='').write(s.replace(a,b))
# 1. short means seen to be short; unknown means not read
sub('insight-flows.js',"const depthShort = bySweep && sized && exit.verdict!=='top' && exit.verdict!=='sweep';",
 "const depthShort = bySweep && sized && exit.verdict==='short', depthUnknown = bySweep && sized && exit.verdict==='unknown';")
sub('insight-flows.js',"sizeBasis:bySweep?'sweep':'top', depthShort};","sizeBasis:bySweep?'sweep':'top', depthShort, depthUnknown};")
sub('insight-flows.js',"depth_short:bySweep?sized && exit.verdict!=='top' && exit.verdict!=='sweep':null,",
 "depth_short:bySweep?sized && exit.verdict==='short':null,depth_unknown:bySweep?sized && exit.verdict==='unknown':null,")
sub('insight-flows.js',"badges.push({text:'Depth short · '+","badges.push({text:(exit.verdict==='short'?'Depth short · ':'Depth not read · ')+")
sub('insight-flows.js',"(depthShort ? '. Depth short: the visible bids do not take the rest.' : '. The rest",
 "(depthShort ? '. Depth short: the visible bids do not take the rest.' : depthUnknown ? '. The lower bids were not read at this moment.' : '. The rest")
sub('insight-model.js',"depthShort:flow.depthShort===true,","depthShort:flow.depthShort===true,depthUnknown:flow.depthUnknown===true,")
sub('insight-model.js',"      a.sizeBasis==='sweep' ? {tone:'need',text:'Exit · depth short",
 "      a.sizeBasis==='sweep' && a.exitVerdict!=='short' ? {tone:'need',text:'Exit · lower bids not read · top bid covers '+whole(b)+' of '+whole(q)+' units'} :\n      a.sizeBasis==='sweep' ? {tone:'need',text:'Exit · depth short")
# 2. the sale line
sub('insight-model.js',"  // The key a held value belongs to: the contract, the fill and the count of sales.",
"""  // One line for the held trade: what the account would have left or lost if
  // the WHOLE position were sold at the bids last seen, after charges. Read
  // from the observer's published sale (analysis.queue). Display only.
  // `prev` is the last full reading {key,...}. It is kept for the same fill
  // with its real age, and withheld after SALE.drop_s. Nothing is estimated.
  const SALE=Object.freeze({fresh_s:3,drop_s:10});
  function saleLine(prev,s,pack,now) {
    const p=s?.pos;
    if(!p) return {keep:null,text:'',tone:'quiet',state:'flat'};
    const key=JSON.stringify([p.key,p.t_in,p.qty]), q=pack?.analysis?.queue, x=q?.exit, r=q?.result;
    let keep=prev?.key===key?prev:null;
    const at=x?Math.min(x.quoteAt,x.depthAt):NaN, units=x?.verdict==='top'?x.top?.units:x?.sweep?.units;
    const paid=num(p.fill_entry)&&num(p.buy_fee)?p.fill_entry*p.qty+p.buy_fee:null;
    // The same contract, quantity and fill, priced after the purchase. The
    // debit ties the money to this fill, so an earlier trade's cannot appear.
    const ours=q?.held===true && q.k===p.strike+'|'+p.rr && q.qty===p.qty && num(at) && num(p.t_in) && at>=p.t_in &&
      num(now) && at<=now+1 && (!keep || at>=keep.at);
    if(ours && ['top','sweep','short'].includes(x.verdict) && Number.isSafeInteger(units))
      keep={key,at,units,qty:p.qty,net:x.verdict!=='short' && units===p.qty && r?.basisKind==='account' && !r.unpriced &&
        num(r.netRs) && paid!==null && num(r.debit) && Math.abs(r.debit-paid)<.02 ? r.netRs : null,est:p.fill_in!=='sweep'};
    const age=keep && num(now)?Math.max(0,now-keep.at):Infinity;
    if(!keep || age>SALE.drop_s) return {keep,text:'Net if sold unknown',tone:'need',state:'unknown'};
    const n=Math.round(keep.net);
    const money=keep.net===null?'unknown':(keep.est?'~':'')+(n<0?'−':n>0?'+':'')+'₹'+Math.abs(n).toLocaleString('en-IN');
    return {keep,text:`Net if sold ${money} · ${whole(keep.units)}/${whole(keep.qty)} units · ${Math.round(age)}s ago`,
      tone:keep.net===null||age>SALE.fresh_s?'need':n>0?'plus':n<0?'minus':'quiet',state:keep.units<keep.qty?'short':age>SALE.fresh_s?'old':'live'};
  }
  // The key a held value belongs to: the contract, the fill and the count of sales.""")
sub('insight-model.js',"window.ApexEvidence={CALL,","window.ApexEvidence={CALL,SALE,saleLine,")
sub('index.html','    <div id="pos"></div>\n','    <div id="saleLine" class="sale-line" title="The whole position sold into the visible bids, after all charges. A paper estimate. It sells nothing." hidden></div>\n    <div id="pos"></div>\n')
sub('insights.js',"  const setting='apex.marketEvidence.hidden';","""  // The sale line lives outside the score host: a pause or the original view never hides it, its age just grows.
  const saleBox=el('saleLine'); let sale=null, saleClock=null;
  function saleTick() {
    if(!saleBox || !model?.saleLine) return;
    const s=state, held=s?.mode==='live' && !!s.pos;
    const now=saleClock?saleClock.t+(performance.now()-saleClock.p)/1000:NaN;
    const v=model.saleLine(sale,held?s:null,held?frame?.pack:null,now);
    sale=v.keep; saleBox.hidden=!held;
    text(saleBox,v.text);
    if(saleBox.dataset.tone!==v.tone) saleBox.dataset.tone=v.tone;
  }
  const setting='apex.marketEvidence.hidden';""")
sub('insights.js',"      state=s; host.hidden=classic;","      state=s; host.hidden=classic;\n      if(Number.isFinite(s.gateway_time_s??s.published_s)) saleClock={t:s.gateway_time_s??s.published_s,p:performance.now()};")
sub('insights.js',"depth short</span>':'';","depth short</span>':a.depthUnknown?'<span class=\"need\" title=\"The lower bids were not read at this moment. This is not a sign of a thin market.\">depth not read</span>':'';")
s=io.open(B+'insights.css',encoding='utf8',newline='').read()
s=s.replace('.pos-call[hidden] { display:none; }','.pos-call[hidden], .sale-line[hidden] { display:none; }\n.sale-line { padding:6px 18px; font:700 18px/1.3 var(--num); font-variant-numeric:tabular-nums; color:#b7cbd9; position:relative; z-index:1; }\n.sale-line[data-tone="plus"] { color:#5ee6ae; } .sale-line[data-tone="minus"] { color:#ff9885; } .sale-line[data-tone="need"] { color:#ffcf8d; }',1)
io.open(B+'insights.css','w',encoding='utf8',newline='').write(s)
sub('insights.js',"  function checkAge(limit) {\n","  function checkAge(limit) {\n    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }   // app.js calls this every 250 ms\n")
sub('insights.js',"local=false,left=null){\n    clearTimeout(queued);queued=null;paintKey='';","local=false,left=null){\n    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }\n    clearTimeout(queued);queued=null;paintKey='';")
# 3. optional, engine publication: the held row's own five bids, read at the same moment as its quote
p='D:/ApexOptions/research/ui30/doc194/06_work/fix/apex/engine/dashboard_evidence.py'
s=io.open(p,encoding='utf8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
a='depth_bid=_number(bpx[i, 0]), depth_bqty=_number(bq[i, 0]))'.replace('\n',nl)
assert s.count(a)==1
s=s.replace(a,a+nl+'        if held is not None and row.get("key") == held:'+nl+
 '            row["bids"] = [[float(p), int(q)] for p, q in zip(bpx[i][:5], bq[i][:5]) if _number(p) and _number(q)]')
b='    now = float(now)'+nl
assert s.count(b)==1
s=s.replace(b,b+'    held = (state.get("pos") or {}).get("key")'+nl)
io.open(p,'w',encoding='utf8',newline='').write(s)
sub('insight-research.js',"    const one=why=>({why,top,quoteAt:top?heroAt:null,depthAt:top?depthAt:null});\n",
"""    const one=why=>({why,top,quoteAt:top?heroAt:null,depthAt:top?depthAt:null});
    // The held row may carry its own bids, read in one moment with its quote.
    if(top&&ladderOK(h.bids,false)&&Math.abs(h.bids[0][0]-h.bid)<=.011){
      const bids=capped(h.bids,h.bqty,h.depth_bqty);
      if(bids)return {bids,top,quoteAt:heroAt,depthAt,engine:true};
    }
""")
sub('insight-research.js',"source:lad.bids?'Observer ladder'","source:lad.engine?'Engine ladder':lad.bids?'Observer ladder'")
