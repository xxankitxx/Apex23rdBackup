// docs/184 second pass (183 C-02): the page side of the four smaller surfaces. The expressions are cut from the real
// files, never retyped. Rows come on stdin from tests/test_ideas184_surfaces.py (engine-built); run alone, a
// constructed copy of the docs/183 worked example is used.
'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const root=path.join(__dirname,'..','apex','static'),read=f=>fs.readFileSync(path.join(root,f),'utf8');
const cut=(src,from,to)=>{const a=src.indexOf(from);assert.ok(a>=0,'marker missing: '+from);const b=src.indexOf(to,a+from.length);assert.ok(b>a,'end missing: '+to);return src.slice(a,b);};
let input='';if(process.argv.includes('--stdin'))input=fs.readFileSync(0,'utf8');   // only when asked: a bare run never waits
const rows=input.trim()?JSON.parse(input):{
  new:{day:{trades:1,won:1,pnl_rs:5850,net_rs:-1576.25,won_net:0,lost_net:1,net_trades:1,estimated:false},
    trade:{true_fill:true,net_rs:-1576.25,pnl_rs:5850,ret_pct:6.19,pnl_pts:6,time_out:'10:02:40',reason:'TEST exit',hold_s:60},held:{true_fill:true,fill_entry:100.17,entry:97}},
  old:{day:{trades:1,won:1,pnl_rs:5850},trade:{pnl_rs:5850,ret_pct:6.19,pnl_pts:6,time_out:'10:02:40',reason:'TEST exit',hold_s:60},held:{entry:97}}};
const inr=x=>'₹'+Math.round(x).toLocaleString('en-IN'),sinr=x=>(x<0?'−':'+')+'₹'+Math.abs(Math.round(x*100)/100).toLocaleString('en-IN');
const sgn=(x,d=2)=>(x>=0?'+':'−')+Math.abs(x).toFixed(d),esc=x=>String(x),nil=x=>x==null||Number.isNaN(x),tone=x=>x>0?'up':x<0?'down':'',dur=s=>s+'s';
let n=0;const ok=(name,fn)=>{try{fn();n++;}catch(e){console.log('FAIL '+name+'\n'+e.message);process.exit(1);}};

// 1 · voice card day line
const voiceDay=new Function('inr','return '+cut(read('voice.js'),'d => d.net_trades > 0','\n  const side').replace(/;\s*$/,''))(inr);
ok('voice card: a true-fill day shows the loss count and money after charges, rule figure beside it',()=>{
  const s=voiceDay(rows.new.day);
  assert.match(s,/^0 won · 1 lost after charges, /);assert.match(s,/1,576/);assert.match(s,/signal prices ₹5,850$/);assert.doesNotMatch(s,/est\./);
  assert.match(voiceDay({...rows.new.day,estimated:true}),/ est\. · signal prices/);
  assert.match(voiceDay({...rows.new.day,net_rs:null}),/cash unknown/);
});
ok('voice card: an older day draws exactly the old words',()=>assert.equal(voiceDay(rows.old.day),'1 won, ₹5,850'));
ok('voice card: a day mixing true-fill and other rows keeps the old words (no partial claim)',()=>
  assert.equal(voiceDay({...rows.new.day,trades:2}),'1 won, ₹5,850'));

// 2 · commentary review card
const block=cut(read('commentary.js'),'const acct = rc.true_fill === true','\n    return;');
const review=(rc,t)=>{const el={cmtreviewrs:{},cmtreviewret:{}};new Function('rc','t','$','sinr','sgn','tone','nil','dur',block)(rc,t,k=>el[k],sinr,sgn,tone,nil,dur);return el;};
ok('review card: the big figure is the account loss in the loss colour; the rule gain is labelled',()=>{
  const t=rows.new.trade,el=review({pnl_rs:t.pnl_rs,ret_pct:t.ret_pct,net_rs:t.net_rs,true_fill:true},t);
  assert.match(el.cmtreviewrs.textContent,/^−₹1,576\.25 after charges$/);assert.equal(el.cmtreviewrs.className,'cmt-review-rs down');
  assert.match(el.cmtreviewret.textContent,/^signal price \+₹5,850 · \+6\.\d % on the premium before charges/);
});
ok('review card: an unknown account result is said, never shown as the rule figure',()=>{
  const t=rows.new.trade,el=review({pnl_rs:t.pnl_rs,ret_pct:t.ret_pct,net_rs:null,true_fill:true},{...t,net_rs:null});
  assert.equal(el.cmtreviewrs.textContent,'account result unknown');assert.equal(el.cmtreviewrs.className.trim(),'cmt-review-rs');
});
ok('review card: an older trade draws as before',()=>{
  const t=rows.old.trade,el=review({pnl_rs:t.pnl_rs,ret_pct:t.ret_pct},t);
  assert.equal(el.cmtreviewrs.textContent,'+₹5,850');assert.equal(el.cmtreviewrs.className,'cmt-review-rs up');
  assert.doesNotMatch(el.cmtreviewret.textContent,/signal price|before charges/);
});

// 3 · agreement panel closed line
const line=cut(read('panels.js'),'h += `<p class="ph-line">Sold at ${esc(t.time_out)}','\n').replace(/^h \+= /,'return ');
const sold=t=>new Function('t','esc','sgn',line)(t,esc,sgn);
ok('agreement panel: the percentage is uncoloured rule price, the account result carries the colour',()=>{
  const t=rows.new.trade,s=sold({...t,true_fill:true});
  assert.match(s,/<b class="">\+6\.\d+ %<\/b> at signal prices, before charges\. Account <b class="dn">−₹1,576 after charges<\/b>/);
  assert.match(sold({...t,true_fill:true,net_rs:-0.3}),/>\+₹0 after charges<\/b>/);
  assert.match(sold({...t,true_fill:true,net_rs:null}),/Account <b class="">result unknown<\/b>/);
});
ok('agreement panel: an older trade draws as before',()=>{
  const s=sold(rows.old.trade);assert.match(s,/<b class="up">\+6\.\d+ %<\/b>\. TEST exit/);assert.doesNotMatch(s,/Account|signal prices/);
});

// 4 · Lab what-if note
const note=cut(read('app.js'),'const ap = typeof S','\n  const blocks');
const paid=(pos,hd)=>new Function('S','hd','labRs','labSRs',note+';return paidNote;')({pos},hd,x=>'₹'+x.toFixed(2),x=>(x>=0?'+':'−')+'₹'+Math.abs(x).toFixed(2));
ok('Lab what-if: says what the account paid and how far its result is from the figures shown',()=>{
  const h=rows.new.held,s=paid(h,{entry:h.entry});
  assert.match(s,/signal price ₹97\.00; the paper purchase cost ₹100\.17/);assert.match(s,/−₹3\.17 a unit/);
  assert.equal(paid(rows.old.held,{entry:97}),'');assert.equal(paid(null,{entry:97}),'');assert.equal(paid(h,null),'');
  assert.equal(paid({true_fill:true,fill_entry:97},{entry:97}),'');assert.equal(paid({true_fill:true,fill_entry:null},{entry:97}),'');
});
console.log('PASS '+n+' smaller-surface cases (ideas184_surfaces)'+(input.trim()?' on engine-built rows':''));
