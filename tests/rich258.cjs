'use strict';
// Synthetic post-December rules. The caller owns and dates positions and
// completed trades. The underlying premium232 factory supplies the lead bid.
const {day:origin}=require('./observer187.cjs');
const day='2027-01-05',offset=(Date.parse(day)-Date.parse(origin))/1000;
const tick=x=>Math.round(x*20)/20;
const ratio=(a,b)=>Math.round(100*(a-b)/(a+b))/100;

function enrich(s,packet,width,i,hz){
  const t=s.published_s+=offset,sec=i/hz,at=t-.1,made=t-.05;
  const lead=s.heroes[0].bid,atm=s.atm,lot=s.lot_size;
  const pulse=Math.sin(sec/6),drift=Math.round(5*pulse);
  s.now=day+s.now.slice(10);
  s.w0=day;
  s.fut_trade_stamp_s=at;
  s.fut_bid=tick(s.fut_ltp-.05);
  s.fut_ask=tick(s.fut_ltp+.05);
  s.fut_depth_age_s=.1;
  s.fut_book={ttq:lot*(6000+4*i),imb_q:drift/20,imb_o:drift/25,sbo:50+drift,sso:50-drift};

  // One-second candles and separate primary quotes. Use a fresh array as
  // the baseline generator shares its input equity array between frames.
  const candle=Math.floor(at);
  s.eq=Array.from({length:50},(_,j)=>({
    sym:'S'+j,id:500+j,wn:[1,2,3,2,2][j%5],age_s:.1,
    ltp:tick(150+j+.1*Math.sin((candle%60)/6+j))
  }));
  Object.assign(packet,{day,made,stream:'generated',status:'Streaming',asof:day,
    weights_source:'dated_csv',resolved:50,
    stocks:s.eq.map(q=>[q.sym,q.wn,'G'+(q.id%5),candle,q.ltp])});
  const depth={},terms={},marks={FUT:[s.fut_ltp,at]};
  Object.assign(packet.anchors,{day,made,expiry:day,marks,context:{depth,terms:{[day]:terms},
    markets:{'BANKNIFTY|FUT':[55000+2*(s.fut_ltp-atm),at]}}});
  const poll=Math.floor(sec/30);
  s.chain_expiry=day;
  s.pressure={chain_age:sec-poll*30+.1,pair_skew_s:0};
  s.chain_stamp_s=at-(sec-poll*30);
  s.chain=Array.from({length:21},(_,j)=>[atm+(j-10)*50,lot*(900+j+poll),lot*(950-j+2*poll)]);
  s.heroes=Array.from({length:width},(_,j)=>{
    // Both ATM sides, one strike either way, then both second ITMs before
    // the second OTMs. The first eight cover all eight learning slots.
    const rr=j%2?'PE':'CE',dir=rr==='CE'?1:-1,pair=j>>1;
    const k=pair===3?-2*dir:pair===4?2*dir:pair%2?-(pair+1)/2:pair/2;
    const strike=atm+k*50,name=strike+'|'+rr,id=j+2;
    // The varying queues remain within one size regime. A halving of
    // displayed supply would create a second independent purchase setup.
    const wave=dir*pulse,tilt=dir*Math.round(2*pulse);
    const timeValue=100/(1+Math.abs(k)/4);
    const bid=j===0?lead:tick(timeValue+Math.max(0,-dir*k*50)+.35*wave);
    const ask=tick(bid+.25),ttq=lot*(1000+j+2*i);
    // Five price levels in the active band. The lead's top stays large
    // enough for its expected 975-unit fill. Neighbours require a sweep.
    const top=j===0?26:8,orders=j===0?12:6;
    const side=(sign,price)=>Array.from({length:5},(_,n)=>[
      tick(price-sign*n*.05),lot*(top+n+sign*tilt),orders+n+sign*tilt]);
    const bqty=lot*(top+tilt),aqty=lot*(top-tilt);
    const sb=bqty*5+10*lot,ss=aqty*5+10*lot;
    const sbo=(orders+tilt)*5+10,sso=(orders-tilt)*5+10;
    if(Math.abs(k)<=2){
      depth[name]={rowId:id,stamp:at,received:at,volume:ttq,bids:side(1,bid),asks:side(-1,ask)};
      terms[name]=[bid,ask,at];
      marks[name]=[bid,at];
    }
    return {id,rr,strike,expiry:day,key:'NIFTY|OPT|'+day+'|'+name,
      bid,ask,ltp:bid,bqty,aqty,age_s:.1,depth_age_s:.1,depth_bid:bid,depth_bqty:bqty,
      sb,ss,sbo,sso,imb_q:ratio(sb,ss),imb_o:ratio(sbo,sso),ttq,
      agg_b:35+tilt*5,agg_s:35-tilt*5,iv:15+Math.abs(k)*.1,delta:dir*.5,
      gamma:.001,theta:-.2,vega:4};
  });
}
module.exports={enrich,day,offset};
