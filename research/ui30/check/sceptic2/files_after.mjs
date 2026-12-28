// How soon after a purchase do the other-books file and the trade card of that trade appear on the test server?
import path from 'node:path';import {pathToFileURL} from 'node:url';process.chdir('../sceptic');
const {feed,clock,hms}=await import(pathToFileURL(path.resolve('feed.mjs')).href);
for(const [tape,a,b] of [['apex','09:28:55','09:29:20'],['orb','10:00:11','10:00:36'],['loss','11:06:52','11:07:17']]){let t0=null,ag=null,ca=null,prev='';const steps=[];
  for(const {t,s,files} of feed(tape,hms(a),hms(b))){const p=s.pos;if(!p)continue;t0??=t;const m=v=>v?.trade&&Math.abs(v.trade.t_in-p.t_in)<.01;if(ag===null&&m(files.agree))ag=[t,files.agree.made];if(ca===null&&m(files.trade_card))ca=[t,files.trade_card.made];const k=String(files.agree?.made);if(k!==prev&&m(files.agree)){steps.push((t-p.t_in).toFixed(1));prev=k;}}
  console.log(tape,'first held publication',clock(t0),'| other-books file of this trade',ag?(ag[0]-t0).toFixed(1)+' s later':'none','| trade card',ca?(ca[0]-t0).toFixed(1)+' s later':'none','| the books file renewed at (s after the purchase)',steps.join(' '));}
