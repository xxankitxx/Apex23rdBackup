import fs from 'node:fs';
const get=n=>{const h=JSON.parse(fs.readFileSync('eight/'+n+'.json')),b=fs.readFileSync('eight/'+n+'.bin'),a=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));return [h,a];};
const [h,a]=get('px_2026-12-24'),[g,b]=get('n_2026-12-24');let diff=0,max=0,both=0;
if(h.n!==g.n)console.log('lines',h.n,g.n);
for(let i=0;i<Math.min(a.length,b.length);i++){if(i%20<2)continue;if(Number.isNaN(a[i])!==Number.isNaN(b[i])){diff++;continue;}if(Number.isNaN(a[i]))continue;both++;max=Math.max(max,Math.abs(a[i]-b[i]));}
console.log('values compared',both,'missing on one side',diff,'largest difference',max,'seconds',h.seconds,g.seconds,'same',h.same,g.same,'tested',h.tested,g.tested);
