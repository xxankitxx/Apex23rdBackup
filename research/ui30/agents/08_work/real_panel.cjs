// Runs the REAL apex/static/session-panel.js against the recorded publication and observer times. Snapshot content is synthetic; only timing is tested.
const fs=require('fs'),vm=require('vm');const [,,day,limitArg]=process.argv;
let src=fs.readFileSync('D:/ApexOptions/apex/static/session-panel.js','utf8');
if(limitArg)src=src.replace('s.published_s-p.at>2.2||!Array','s.published_s-p.at>'+limitArg+'||!Array');
const rows=JSON.parse(fs.readFileSync(__dirname+'/at_'+day+'.json')).filter(r=>!r[3]);
let clock=0,land=0;const el=id=>els[id]??={hidden:true,addEventListener(){},parentElement:{addEventListener(){}},querySelector(){return null},open:false};const els={};
const D='2026-12-'+day,open=Date.parse(D+'T09:15:00+05:30')/1000;
const st=(t,atm)=>({mode:'live',now:D+' 10:00:00',w0:'2026-12-29',atm,reconnects:0,blackout:{gaps_today:0},feed:'LIVE',phase:'OPEN',published_s:t,gateway_time_s:t+.05,champion:'c',conductor:{},health:{lag_s:0},trades:[],book:{}});
const id=s=>{const p=s.pos;return JSON.stringify([s.mode,s.now.slice(0,10),s.w0,s.atm,s.reconnects,s.blackout?.gaps_today,p?.key,p?.t_in,p?.trigger_t,p?.src,p?.qty,s.trades?.[0]?.t_in,s.book?.capital,s.feed,!!s.blackout?.on,p?.entry,s.book?.capital_exact,s.book?.funded_cash,!!p?.unresolved,!!s.conductor?.inputs?.paused,!!p?.mark_stale]);};
const ser=n=>({n,expected:n,paused:0,full:0,depth:0,complete:0,factors:[0,0,0,0,0,0]});
const snap=r=>{const at=r[0]-.001,sec=Math.floor(at),n=Math.max(1,sec-open+1),s=st(at,r[2]);return {version:1,build:'171.1',day:D,at,tx:id(s),journal:{scope:'apex.evidence.v5.'+JSON.stringify(['live','c',D,null,[],false]),entries:[]},candidates:[],
 health:{starts:1,skipped:0,failures:0,bytes:1},analysis:{paused:false,rows:[],warnings:[],distress:[],counts:{...ser(n),last:sec,first:Math.min(open,sec),open,missing:0,byReference:{CE:ser(n),PE:ser(n),held:ser(0)}}}};};
const win={ApexEvidence:{validLag:()=>true},DashboardHealth:{receive(h,p,e){if(e)errs[e]=(errs[e]||0)+1}}};const errs={};
const ctx=vm.createContext({window:win,document:{getElementById:el,hidden:false},performance:{now:()=>clock*1000},AbortController,setTimeout:()=>0,clearTimeout(){},console,
 fetch:async()=>({ok:true,headers:{get:k=>k==='X-Apex-Build'?'171.1':'running'},json:async()=>snap(rows[land])})});
vm.runInContext(src,ctx);
(async()=>{const P=win.SessionPanel,calc={merge(){},review:()=>[]};let n=0,blank=0,sw=0,prev=null,run=0,longest=0;
 const base=rows[0][0];
 for(let i=1;i<rows.length;i++){const gap=rows[i][0]-rows[i-1][0];const pubs=gap>.8&&gap<1.4?[(rows[i][0]+rows[i-1][0])/2,rows[i][0]]:[rows[i][0]];
  for(const t of pubs){clock=t-base+.05;while(land+1<rows.length&&rows[land+1][1]+.02<=t+.05)land++;
   const s=st(t,t===rows[i][0]?rows[i][2]:rows[i-1][2]);P.load(s,calc);const f=P.choose(s,{current:{at:t,side:'CE',strike:s.atm,rows:[]}},calc);
   n++;const ok=!!f.pack;if(!ok)blank++;if(prev!==null&&ok!==prev)sw++;prev=ok;for(let k=0;k<8;k++)await null;}}
 console.log(day,'limit',limitArg||'as shipped 2.2','publications',n,'panels blank',blank,(100*blank/n).toFixed(1)+'%','on/off switches',sw,errs);})();
