// one look at the first full state of a rig tape: which fields feed the futures chart
import fs from 'node:fs'; import zlib from 'node:zlib';
const dir='D:/ApexOptions/research/ui30/rig/tape/orb/';
const lines=zlib.gunzipSync(fs.readFileSync(dir+'0947.gz')).toString('utf8').split('\n');
console.log(lines.length, lines[0].slice(0,300)); console.log(lines[1].slice(0,600));
const h=JSON.parse(fs.readFileSync(dir+'head.json','utf8')); console.log(Object.keys(h));
