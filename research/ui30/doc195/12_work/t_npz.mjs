import {npz} from './npz.mjs'; const t=performance.now();
const z=npz('D:/ApexOptions/research/books25dec/px/2026-12-24.npz'); console.log(Object.keys(z),z.a.shape,z.age.shape,z.base.data,z.keys.data.length,z.keys.data.slice(-2),(performance.now()-t).toFixed(0)+' ms');
const k=z.keys.data.indexOf('NIFTY|SPOT'); console.log(z.a.data[k*24600*5+5*3000],z.age.data[k*24600+3000]);
