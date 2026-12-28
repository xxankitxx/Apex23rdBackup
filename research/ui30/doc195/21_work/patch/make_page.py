"""Builds the patched copy of the page file from insights.js.orig."""
import io
s=io.open('insights.js.orig',encoding='utf8',newline='').read();nl='\r\n' if '\r\n' in s else '\n'
def sub(a,b):
    global s
    a,b=a.replace('\n',nl),b.replace('\n',nl);assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
ROW='''  // "If Nifty moves", the row under the forecast strip (#labif): what the account would have, after charges, if the index
  // stood 20 or 40 points away in ten minutes and the whole position were sold then. DISPLAY ONLY.
  // Delta and gamma are the engine's. Measured on 46 recorded days (docs/195, agent 21): the option follows its forward,
  // which moves about 1.12 points for each index point; the engine's decay a minute is right on ordinary days and three to
  // five times too large on the expiry day, where its calendar share is used; volatility is left as it is.
  // band: 8 of 10 recorded ten-minute looks ended within this many rupees a unit: 5 for 0 and 20 points, 6.5 for 40.
  const IfNifty=(()=>{
    const AT=[-40,-20,0,20,40], MIN=10, FORWARD=1.12, ok=Number.isFinite, up=x=>ok(x)&&x>0;
    const sellFee=(n,v,slice)=>1.18*(20*Math.ceil(n/slice)+v*.0003563)+v*.0015;      // the ledger's own formula (summit_entry.fees)
    function row(s,h,p,stop,target) {
      const none=why=>({why,cells:null}), q=p?.qty, slice=s?.slice_limit;
      if(!(Number.isSafeInteger(q)&&q>0&&Number.isSafeInteger(slice)&&slice>0) || p.true_fill!==true || p.fill_in==='ltp' || !up(p.fill_entry) || !(p.buy_fee>=0)) return none('the price paid is not known');
      const day=s.now?.slice(0,10), last=day===s.w0, shut=Date.parse(day+'T'+((last?s.expiry_close:s.fo_close)||(last?'15:30':'15:45'))+':00+05:30')/1000;
      if(ok(shut) && up(s.published_s) && shut-s.published_s<MIN*60) return none('less than ten minutes left');
      const side=h?.rr==='CE'?1:h?.rr==='PE'?-1:0;
      if(!side || !up(h.bid) || !(h.ask>=h.bid) || !(h.age_s>=0&&h.age_s<=3) || !(s.greek_age_s>=0&&s.greek_age_s<=2) || !(side*h.delta>0&&side*h.delta<=1) || !(h.gamma>=0) || !(h.theta<=0)) return none('waiting for fresh prices');
      const paid=p.fill_entry*q+p.buy_fee, decay=h.theta*(last?375/1440:1)*MIN;
      const change=x=>{                                                               // gamma works only until the delta reaches 0 or 1
        const z=FORWARD*x, edge=x>0===side>0?side:0, d=h.gamma>0&&Math.abs(h.gamma*z)>Math.abs(edge-h.delta)?(edge-h.delta)/h.gamma:z;
        return h.delta*d+.5*h.gamma*d*d+(d===z?0:edge*(z-d));
      };
      return {why:null,minutes:MIN,cells:AT.map(x=>{
        const px=Math.max(.05,h.bid+change(x)+decay);
        return {x,px,net:px*q-sellFee(q,px*q,slice)-paid,band:(Math.abs(x)>=40?6.5:5)*q,first:up(stop)&&px<=stop?'stop':up(target)&&px>=target?'target':null};
      })};
    }
    // Five chips, in steps of 500 rupees: the band is five times that, and finer steps would only flicker.
    function html(v) {
      const rs=(n,step=100)=>(Math.abs(Math.round(n/step))*step).toLocaleString('en-IN'), sg=x=>x>0?'+':x<0?'−':'';
      if(!v) return '';
      if(!v.cells) return '<small>If Nifty moves: '+v.why+'</small>';
      return v.cells.map(c=>{
        const n=Math.round(c.net/500);
        return `<span class="lab-chip ${n>0?'up':n<0?'down':''}" title="Option about ₹${c.px.toFixed(2)}. 8 times in 10 the real figure was within ₹${rs(c.band)}."><small>${c.x?'Nifty '+sg(c.x)+Math.abs(c.x):'Nifty still'}</small><b>${sg(n)}₹${rs(c.net,500)}</b><small>${c.first?c.first+' first':'± '+rs(c.band)}</small></span>`;
      }).join(' ')+`<small> in ${v.minutes} min, after charges</small>`;
    }
    return Object.freeze({row,html});
  })();
  window.ApexIfNifty=IfNifty;
  // Only while the account holds. Redrawn every five seconds; a reading that fails keeps the last row for ten; a sale empties the box at once.
  const ifBox=el('labif'); let ifKept=null;
  function ifTick() {
    const s=state, p=s?.mode==='live'?s.pos:null;
    if(!ifBox) return;
    if(!p || p.unresolved || p.adjustment){ ifKept=null; set(ifBox,''); return; }
    const key=JSON.stringify([p.key,p.t_in,p.qty]), at=clockNow(), h=s.heroes?.find(x=>x?.rr===p.rr && x.strike===p.strike);
    if(ifKept?.key===key && at>=ifKept.at && at-ifKept.at<5) return;
    let lv=null; try{ lv=typeof tradeLevels==='function'?tradeLevels(p,h?.bid,s.spot,null):null; }catch{ /* the row works without them */ }
    const v=IfNifty.row(s,h,p,lv?.stop,lv?.target);
    if(v.cells) ifKept={key,at};
    else if(ifKept?.key===key && at-ifKept.at<=10) return;
    set(ifBox,IfNifty.html(v));
  }
'''
sub("  const setting='apex.marketEvidence.hidden';\n",ROW+"  const setting='apex.marketEvidence.hidden';\n")
a="    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }   // app.js calls this every 250 ms\n"
sub(a,a+"    try{ifTick();}catch{ if(ifBox) set(ifBox,''); }\n")
a="      try{saleTick();}catch{ /* the kept figure grows old */ }\n"
sub(a,a+"      try{ifTick();}catch{ if(ifBox) set(ifBox,''); }\n")
io.open('new/insights.js','w',encoding='utf8',newline='').write(s);print('ok')
