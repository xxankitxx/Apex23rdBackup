// Redirect reads of insight-model.js (and optionally app.js) to a mutated scratch copy. Nothing in the workspace is touched.
const fs=require('fs'),path=require('path');const real=fs.readFileSync;
const map={}; if(process.env.MUT_MODEL)map['insight-model.js']=process.env.MUT_MODEL; if(process.env.MUT_APP)map['app.js']=process.env.MUT_APP; if(process.env.MUT_PANEL)map['session-panel.js']=process.env.MUT_PANEL;
fs.readFileSync=function(f,...a){const b=typeof f==='string'?path.basename(f):'';if(map[b]&&/apex[\\/]static/.test(f))return real.call(fs,map[b],...a);return real.call(fs,f,...a);};
