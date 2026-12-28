"""Turns the first draft of the page test into the one that reads the row from insights.js, through the fake page."""
import io
s=io.open('mirror/tests/if_nifty_195.cjs',encoding='utf8').read()
a=s.index("const box={ApexLevels");b=s.index("test('sixty recorded moments")
s=s[:a]+'''const ROWS=JSON.parse(fs.readFileSync(path.join(__dirname,'if_nifty_195.json'),'utf8')),TR=JSON.parse(fs.readFileSync(path.join(__dirname,'even_price_195.json'),'utf8'));
// the page itself, with the fake document of live187_panel.cjs; the row comes from the file the browser loads
const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),log=console.log;console.log=()=>{};
const {page,memory,data,pos,heldState,sideFiles}=new Function('require','__dirname',js.slice(0,js.indexOf("test('fold closed: word"))+';return {page,memory,data,pos,heldState,sideFiles}')(require,__dirname);console.log=log;
const R=page(memory(),false).w.ApexIfNifty;
const buyFee=(q,px)=>1.18*(20*Math.ceil(q/SLICE)+px*q*.0003563)+px*q*.00003;
const at=(day,hm)=>Date.parse(day+'T'+hm+':00+05:30')/1000;
const state=(r,hm='10:30')=>({now:r.day+'T'+hm+':00',w0:r.expiry?r.day:'2026-12-31',published_s:at(r.day,hm),greek_age_s:.4,expiry_close:'15:30',fo_close:'15:45',slice_limit:SLICE});
const hero=r=>({strike:r.strike,rr:r.rr,bid:r.bid,ask:r.ask,age_s:.3,delta:r.delta,gamma:r.gamma,theta:r.theta,vega:r.vega,iv:r.iv});
const fill=(px,q,o={})=>({qty:q,entry:px,true_fill:true,fill_entry:px,buy_fee:buyFee(q,px),fill_in:'sweep',...o});
const row=(r,o={},s)=>R.row(s||state(r),{...hero(r),...o},fill(r.ask,r.qty));

'''+s[b:]
s=s.replace("const v=row(r);A.equal(v.why,null);","const v=row(r);A.equal(v.why,null,String(v.why));")
s=s.replace("const r=ROWS[0],hb=R.heldBasis({entry:t.paid,true_fill:true,fill_entry:t.paid,buy_fee:t.buyFee,fill_in:t.fillIn},t.qty,SLICE);\n  const v=R.ifMove(state(r),{...hero(r),bid:t.sold,ask:t.sold+.05,theta:0},hb,t.qty,SLICE);","const r=ROWS[0];\n  const v=R.row(state(r),{...hero(r),bid:t.sold,ask:t.sold+.05,theta:0},fill(t.paid,t.qty,{buy_fee:t.buyFee,fill_in:t.fillIn}));")
s=s.replace("none(R.ifMove(state(r),hero(r),R.heldBasis({entry:100,true_fill:true},r.qty,SLICE),r.qty,SLICE));none(R.ifMove(state(r),undefined,paid(r.ask,r.qty),r.qty,SLICE));","none(R.row(state(r),hero(r),{qty:r.qty,entry:100,true_fill:true}));none(R.row(state(r),hero(r),{qty:r.qty,entry:100}));none(R.row(state(r),hero(r),fill(r.ask,r.qty,{fill_in:'ltp'})));none(R.row(state(r),undefined,fill(r.ask,r.qty)));")
s=s.replace("R.ifRow(null)","R.html(null)").replace("R.ifRow(","R.html(").replace("v=R.ifMove(state(r),hero(r),paid(r.ask,r.qty),r.qty,SLICE,r.bid-12,r.bid+12)","v=R.row(state(r),hero(r),fill(r.ask,r.qty),r.bid-12,r.bid+12)")
a=s.index("// through the page itself");b=s.index("function held(clock");s=s[:a]+"// the publication in, the box out\n"+s[b:]
s=s.replace("buy_fee:R.fees(t.qty,100.5*t.qty,true,SLICE)","buy_fee:buyFee(t.qty,100.5)").replace("{delta:.55,gamma:.0012,theta:-.06,vega:11,iv:11},o)","{bid:99.95,ask:100,age_s:.3,delta:.55,gamma:.0012,theta:-.06,vega:11,iv:11},o)")
assert 'ifMove' not in s and 'heldBasis' not in s and 'R.fees' not in s,[k for k in ('ifMove','heldBasis','R.fees') if k in s]
io.open('mirror/tests/if_nifty_195.cjs','w',encoding='utf8',newline='\n').write(s)
