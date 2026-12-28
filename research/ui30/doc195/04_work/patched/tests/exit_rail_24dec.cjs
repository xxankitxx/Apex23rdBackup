// 23 Dec review: the exit clock with the 30-minute limit, and the opening-range stop, which never trails.
const assert=require('assert'),fs=require('fs'),path=require('path');
const app=fs.readFileSync(path.join(__dirname,'..','apex','static','app.js'),'utf8').replace(/\r\n/g,'\n');
const cut=(a,b)=>{const i=app.indexOf(a),j=app.indexOf(b,i);assert.ok(i>=0&&j>i,a);return app.slice(i,j);};
const el=()=>({style:{},dataset:{},className:'',textContent:'',cls:new Set(),classList:{toggle(){}}});
const E=new Proxy({},{get:(o,k)=>o[k]??=el()}),why=el();
const put=(e,t)=>{e.textContent=String(t);},nil=x=>x===null||x===undefined,fmt=(x,d=2)=>Number(x).toFixed(d),
  clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),hm=t=>60*(60*+t.slice(0,2)+ +t.slice(3,5)),mmss=x=>Math.floor(x/60)+':'+String(Math.round(x%60)).padStart(2,'0');
const f=new Function('E','put','$','hm','mmss','fmt','nil','clamp','spotNow','code','prEsc',
  cut('const fixedStop =','function ratchetMapHtml(')+cut('function exitClock(','// the rail: unchanged')+cut('function renderFixedRail(','function renderSpotRail(')+
  '\nreturn {exitClock,bandChips,renderFixedRail,effectivePlan,fixedStop};')
  (E,put,()=>why,hm,mmss,fmt,nil,clamp,s=>s.spot,r=>r.split(' ')[0],String);
const at=(p,now)=>{f.exitClock({},p,hm(now));return [E.posexit.textContent,why.textContent];};
assert.deepEqual(at({time_exit:'15:00',max_hold_s:1800,hold_s:300},'11:00'),['25:00','leaves after 30 minutes']);
assert.deepEqual(at({time_exit:'15:00',max_hold_s:1800,hold_s:60},'14:45'),['15:00','flat at 15:00']);
assert.deepEqual(at({time_exit:'15:00',hold_s:60},'14:00'),['60:00','flat at 15:00']);
assert.deepEqual(at({time_exit:'15:00',max_hold_s:1800,hold_s:1801},'11:00')[0],'closing');
assert.deepEqual(at({time_exit:'15:00',max_hold_s:1800},'11:00')[0],'—');
f.bandChips({},{pending:{reason:'STOP x'}});assert.match(E.pbchips.innerHTML,/exit pending · STOP/);

const p={src:'spot_orb45',on_spot:true,rr:'CE',dir:1,exit_plan:'source',entry:200,spot_in:25260,stop_spot:25180,target_spot:25300,hard_stop_pct:10,lock_pct:18,time_exit:'15:00',d_star:12};
let r=f.renderFixedRail({spot:25262},p);
assert.equal(E.raill.textContent,'STOP 25180.0');assert.equal(E.railr.textContent,'TARGET 25300.0');
assert.match(E.railcap.innerHTML,/<b>82\.0<\/b>.*NIFTY PTS TO STOP.*180\.00 \(−10%\)/);
assert.doesNotMatch(E.railcap.innerHTML+E.raill.textContent+f.effectivePlan(p),/trail/i);
assert.deepEqual(r,{near:false,locked:false,lock:null});
assert.equal(f.renderFixedRail({spot:25195},p).near,true);
const put1={...p,rr:'PE',dir:-1,spot_in:25170,stop_spot:25260,target_spot:null};
f.renderFixedRail({spot:25150},put1);assert.match(E.railcap.innerHTML,/<b>110\.0<\/b>/);assert.equal(E.railr.textContent,'');
assert.equal(f.effectivePlan(p),'Opening range · option −10% · far edge of the range · target Nifty 25300 · lock from +18% · 15:00');
assert.equal(f.fixedStop({src:'apex_edge',on_spot:true}),false);
console.log('exit clock and opening-range rail: ok');
