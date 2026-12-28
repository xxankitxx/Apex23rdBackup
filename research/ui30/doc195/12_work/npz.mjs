// read a numpy .npz (zip of .npy) without Python: keys, a (float32), age (float32), base
import fs from 'node:fs'; import zlib from 'node:zlib';
export function npz(file){
  const b=fs.readFileSync(file); let e=b.length-22; while(b.readUInt32LE(e)!==0x06054b50) e--;
  let p=b.readUInt32LE(e+16); const n=b.readUInt16LE(e+10), out={};
  for(let i=0;i<n;i++){
    const m=b.readUInt16LE(p+10), cs=b.readUInt32LE(p+20), nl=b.readUInt16LE(p+28), xl=b.readUInt16LE(p+30), cl=b.readUInt16LE(p+32), off=b.readUInt32LE(p+42);
    const name=b.toString('latin1',p+46,p+46+nl).replace(/\.npy$/,'');
    let size=cs; if(size===0xffffffff){let q=p+46+nl;const end=q+xl;while(q<end){const id=b.readUInt16LE(q),l=b.readUInt16LE(q+2);if(id===1){let k=q+4;if(b.readUInt32LE(p+24)===0xffffffff)k+=8;size=Number(b.readBigUInt64LE(k));break;}q+=4+l;}}
    const lnl=b.readUInt16LE(off+26), lxl=b.readUInt16LE(off+28), s=off+30+lnl+lxl, raw=b.subarray(s,s+size);
    out[name]=npy(m===8?zlib.inflateRawSync(raw,{maxOutputLength:1<<30}):raw); p+=46+nl+xl+cl;
  }
  return out;
}
function npy(b){
  const v=b[6], hl=v===1?b.readUInt16LE(8):b.readUInt32LE(8), h=b.toString('latin1',v===1?10:12,(v===1?10:12)+hl), d=(v===1?10:12)+hl;
  const type=/'descr': '([^']+)'/.exec(h)[1], shape=(/'shape': \(([^)]*)\)/.exec(h)[1].match(/\d+/g)||[]).map(Number), n=shape.reduce((a,x)=>a*x,1);
  if(/fortran_order': True/.test(h)) throw Error('fortran');
  const body=b.buffer.slice(b.byteOffset+d,b.byteOffset+b.length);
  if(type==='<f4') return {shape,data:new Float32Array(body,0,n)};
  if(type==='<f8') return {shape,data:new Float64Array(body,0,n)};
  if(type==='<i8') return {shape,data:[...new BigInt64Array(body,0,n)].map(Number)};
  if(type.startsWith('<U')){const w=+type.slice(2), u=new Uint32Array(body,0,n*w), r=[];for(let i=0;i<n;i++){let s='';for(let k=0;k<w;k++){const c=u[i*w+k];if(!c)break;s+=String.fromCodePoint(c);}r.push(s);}return {shape,data:r};}
  throw Error('type '+type);
}
