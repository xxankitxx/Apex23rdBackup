import fs from 'node:fs';
const want=process.argv.slice(3).map(Number),len=+process.argv[2];const L=(t,n)=>JSON.parse(fs.readFileSync(`logs/${t}_${n}.json`,'utf8'));
const D={h:L('held1920','openall'),f:L('flat1920','openall')};
for(const no of want){for(const k of ['h','f']){const x=D[k].rows.find(z=>z.no===no);if(!x||!x.shown){if(k==='f')console.log(`#${no} ${k}: not shown`);continue;}console.log(`#${no} ${k}: ${(x.vis||'').slice(0,len)}`);break;}}
