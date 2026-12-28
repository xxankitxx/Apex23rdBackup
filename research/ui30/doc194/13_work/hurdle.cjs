// Cash hurdle: what it costs to buy AND sell the whole quantity now. New function, meant for insight-research.js beside proceeds(). Display only.
const fs=require('fs'),assert=require('assert'),vm=require('vm');
const src=fs.readFileSync(__dirname+'/../../../../apex/static/insight-research.js','utf8');
const NEW=`
  function cashHurdle(asks,bids,qty,slice,delta,ask,bid){
    const out={qty:units(qty)?qty:null,rs:null,pct:null,points:null,atLeast:false,why:null};
    if(!units(qty)||!units(slice))return {...out,why:'Quantity unknown'};
    let a=walk(asks,qty,true),b=walk(bids,qty,false);
    if(!a||!b||a.left||b.left){                       // no whole ladder: the top quote gives the least it can cost, and says so
      if(!positive(ask)||!positive(bid)||bid>=ask)return {...out,why:'No fresh bid and offer'};
      a={money:ask*qty};b={money:bid*qty};out.atLeast=true;
    }else if(bids[0][0]>=asks[0][0])return {...out,why:'No fresh bid and offer'};
    const rs=a.money-b.money+fees(qty,a.money,true,slice)+fees(qty,b.money,false,slice);
    return {...out,rs:price(rs),pct:price(100*rs/a.money),points:ok(delta)&&Math.abs(delta)>=.05?price(rs/(qty*Math.abs(delta))):null};
  }
`;
assert.ok(src.includes('  // Mirror funded_buy'));
const patched=src.replace('  // Mirror funded_buy',()=>NEW+'  // Mirror funded_buy').replace('walk,proceeds,','walk,proceeds,cashHurdle,');
const load=s=>{const w={};vm.runInNewContext(s,{window:w,console,Math,Number,Object,Array,Map,Set,Date,JSON});return w.ApexResearch;};
assert.equal(load(src).cashHurdle,undefined);const R=load(patched);
let h=R.cashHurdle([[154.05,2000]],[[153.65,2000]],845,1755,-.556);console.log('24 Dec 11:06:54',h);
const f=1.18*(40+(154.05+153.65)*845*.0003563)+154.05*845*.00003+153.65*845*.0015;assert.ok(Math.abs(h.rs-(338+f))<.02);
h=R.cashHurdle([[100,65],[101,65]],[[99,65],[98,65]],130,1755,.5);assert.ok(h.rs>260);          // walks both sides
assert.equal(R.cashHurdle([[100,65]],[[99,650]],130,1755).rs,null);h=R.cashHurdle([[100,65]],[[99,650]],130,1755,.5,100,99);assert.equal(h.atLeast,true);assert.ok(h.rs>130);assert.equal(R.cashHurdle(null,null,65,1755,.5,99,99).rs,null);
assert.match(R.cashHurdle([[99,650]],[[99,650]],65,1755).why,/No fresh/);assert.match(R.cashHurdle(null,null,65,1755).why,/No fresh/);assert.match(R.cashHurdle([],[],0,1755).why,/Quantity/);
for(const [n,q,a,b,d] of [['23 09:24',520,173.9,173.6,.549],['23 09:33',520,171.55,171.2,.546],['23 10:22',585,182.55,182.15,.572],['23 14:16',650,147.9,147.65,.535],['24 09:28',715,135.7,135.35,.528],['24 10:00',780,149.9,149.5,.565],['24 11:45',845,138.6,138.25,.542]]){const x=R.cashHurdle([[a,1e5]],[[b,1e5]],q,1755,d);console.log(n,q,x.rs,x.pct+'%',x.points+' pts');}
console.log('ok');
