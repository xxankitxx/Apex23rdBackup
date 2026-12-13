const fs = require("fs");
const file = process.argv[2];
const els = {};
const mk = (id) => els[id] || (els[id] = { id, innerHTML: "", textContent: "", hidden: false, clientWidth: 1000, querySelector: () => null, addEventListener() {} });
global.document = { getElementById: (id) => (["mmap", "mmapbody", "mmaphint"].includes(id) ? mk(id) : null), readyState: "complete", visibilityState: "visible", addEventListener() {} };
global.location = { port: "8809" };
let n = 0;
global.fetch = (u) => { n++; return Promise.resolve({ ok: true, json: () => Promise.resolve(JSON.parse(fs.readFileSync(file, "utf8"))) }); };
global.setTimeout = (f, ms) => 0; global.clearTimeout = () => {};
require("D:/ApexOptions/apex/static/panels.js");
setImmediate(() => setImmediate(() => {
  const strip = (h) => h.replace(/<\/(div|tr|p)>/g, "\n").replace(/<\/t[dh]>/g, " | ").replace(/<[^>]+>/g, "");
  console.log("HINT:", els.mmaphint.textContent);
  const t = strip(els.mmapbody.innerHTML);
  console.log(process.argv[3] ? t : t.split("\n").slice(0, 9).join("\n"));
  console.log("bad tokens:", (t.match(/undefined|NaN|null|Infinity/g) || []).join(","));
}));
