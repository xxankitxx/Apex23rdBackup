'use strict';
// docs 194 section 4 idea 1: the owner's 15m, futures, 5m, 1m sequence shown as four lights. Copy to tests/.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const src=process.env.LEVELS||path.join(__dirname,'../apex/static/insight-levels.js'),w={};
new Function('window',fs.readFileSync(src,'utf8'))(w);
const day='2026-12-22',expiry='2026-12-29',t=100000;
const C=['25000|CE','24950|CE','24900|CE','25050|CE'],P=['25000|PE','25050|PE','25100|PE','24950|PE'];
const s={now:day+' 10:13:05',feed:'LIVE',mode:'live',published_s:t,reconnects:1,w0:expiry,blackout:{on:false,gaps_today:0},eq:[],atm:25000,fut_age:.1,fut_trade_age_s:.1};
function read({buy={},sell={},fut=25015,noStage=false,side='CE'}={}){
  const marks={FUT:[fut,t]},options={},rows={},days={};
  for(const k of [...C,...P]){const up=k.endsWith('CE');
    marks[k]=[up?105:95,t];options[k]=up?[101,100,99]:[99,100,101];rows[k]={minutes:45,pivots:[]};
    days[k]={bars:58,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',sig:[],sig_at:'10:13'};
    if(!noStage)days[k].stages=up?{at:'10:13',span:58,run:0,chart:false,bounce:{t:'10:10',ref:'prior',follow:true,held:true,grid:true},
        c5:{t:'10:10',ref:'prior',follow:true,held:true,looks:300,one:60},...buy}:
      {at:'10:13',span:58,run:28,chart:true,since:'09:45',bounce:false,c15:[['10:00',900,60]],c5:false,...sell};}
  const p={day,made:t,stream:'cash',anchors:{day,expiry,generation:1,previous:'2026-12-21',second:'2026-12-18',made:t,marks,options,
    swings:{through:'10:13',rows,days},future:{today:fut>25000?25010:24990,previous:25000,second:fut>25000?24980:25020,expiry,pivots:[],earlier:[]}}};
  w.ApexLevels.reset();w.niftyBreadth=[p];return w.ApexLevels(s,side,{}).anchor;
}
const L=o=>read(o).facts.steps?.map(x=>x.state).join(' ');
assert.equal(L(),'pass pass pass pass');
assert.equal(read().pending,false);
assert.equal(L({buy:{bounce:false,c5:false}}),'pass pass wait wait');
assert.equal(L({buy:{bounce:false,c5:false},sell:{run:0,chart:false,c15:undefined,since:undefined}}),'fail pass wait wait');
assert.equal(L({buy:{bounce:false,c5:false},sell:{run:9,chart:false,c15:undefined,since:'10:04'}}),'wait pass wait wait');
assert.equal(L({buy:{c5:{t:'10:10',ref:'prior',follow:false,held:true,looks:300,one:60},bounce:{t:'10:10',ref:'prior',follow:false,held:true,grid:true}}}),'pass pass fail fail');
assert.equal(L({noStage:true}),'blind pass blind blind');
assert.equal(L({fut:24985}).split(' ')[1],'fail');
assert.equal(read({side:'PE'}).facts.steps[0].label,'15m call below');
assert.equal(L({side:'PE'}).split(' ')[0],'fail');
console.log('ok four lights');
