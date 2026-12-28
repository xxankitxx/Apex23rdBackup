// Agent 03: what the pair's card prints at 45 s, 20 s and with too few past trades. node words.cjs <app.js>
const fs=require('fs'),assert=require('assert');const app=fs.readFileSync(process.argv[2],'utf8').replace(/\r\n/g,'\n');
const cut=(a,b)=>{const i=app.indexOf(a),j=app.indexOf(b,i);assert.ok(i>=0&&j>i,a);return app.slice(i,j);};
const esc=x=>String(x??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const hud=new Function('S','prEsc','REF_BOOK','fmt','sgn','tone','dur','dmy','put','ratchetMapHtml',cut('function refreshNet(','function probHud(')+'\nreturn w=>netHud({src:"apex_edge",win_chance:w},w,"","");')
 ({conductor:{policy:'pair'}},esc,{apex_edge:'Pullback'},(x,n=0)=>Number(x).toFixed(n),(x,n=0)=>(x>0?'+':'')+Number(x).toFixed(n),()=>'',s=>s+' s',d=>d.slice(8)+'/'+d.slice(5,7),(e,v)=>{e.textContent=v;},()=>'');
const o={method:'summit_net_v1',basis:'pair',book_n:69,book_won:36,book_p:52.2,trades:98,days:30,first:'2026-11-09',last:'2026-12-23'};
const say=h=>h.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim().slice(0,330);
console.log('45 s   ',say(hud({...o,source:'held estimate',p:35.8,p_show:35.8,model_p:33,paid:100,bid:97,gain_pct:-3,held_s:45,age:.4,band:{lo:20,hi:40,n:53,won:19,days:28,happened:35.8,low:25,high:46}})));
console.log('20 s   ',say(hud({...o,source:'entry reference',p:52.2,p_show:52.2})));
console.log('too few',say(hud({...o,source:'unavailable',p:null,p_show:null,band:null,reason:'Only 12 past trades like this, too few to count'})));
