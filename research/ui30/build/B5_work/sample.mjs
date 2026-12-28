import fs from 'node:fs';import zlib from 'node:zlib';import {patch} from '../../rig/patch.mjs';
const D=process.argv[2]||'apex',at=Number(process.argv[3]||0);
const dir=new URL('../../rig/tape/'+D+'/',import.meta.url);const h=JSON.parse(fs.readFileSync(new URL('head.json',dir)));
let made={t:0,s:null,f:{}},out=null;
for(const m of h.minutes){for(const l of zlib.gunzipSync(fs.readFileSync(new URL(m[1]+'.gz',dir))).toString().split('\n')){if(!l)continue;const r=JSON.parse(l);let f=made.f;if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}made={t:r.t,s:r.s?patch(made.s,r.s):made.s,f};
 if(made.s.pos&&made.s.pos.hold_s>=at&&made.f.trade_card?.held&&made.f.agree?.trade?.open){out=made;break;}}if(out)break;}
fs.writeFileSync(new URL('./sample_'+D+'.json',import.meta.url),JSON.stringify(out));
console.log(out&&out.s.now,Object.keys(out.f),h.trades);
