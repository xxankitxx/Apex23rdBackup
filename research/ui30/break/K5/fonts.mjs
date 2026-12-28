// K5: takes the page's two fonts out of an earlier test browser's cache on this laptop (no outside request: every other host is blocked).
import {spawn} from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), sleep = ms => new Promise(r => setTimeout(r, ms)), OUT = path.join(HERE, 'copy/fonts'); fs.mkdirSync(OUT, {recursive: true});
const link = /<link href="(https:\/\/fonts\.googleapis[^"]+)"/.exec(fs.readFileSync(path.join(HERE, 'copy/static/index.html'), 'utf8'))[1].replaceAll('&amp;', '&');
const html = `<!doctype html><link rel="stylesheet" href="${link}"><body>` + ['Barlow', 'Chakra Petch'].flatMap(f => [400, 500, 600, 700].map(w => `<p style="font:${w} 30px '${f}'">Pullback after 123 ₹ +− ▲ é ő</p>`)).join('');
const srv = http.createServer((q, r) => { r.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'}); r.end(html); }).listen(8865, '127.0.0.1');
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--remote-debugging-port=9865', '--user-data-dir=' + path.join(HERE, 'work/fontprofile'), '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', 'about:blank'], {stdio: 'ignore'});
let ws, n = 0; const wait = new Map(), ids = new Map(), send = (m, p = {}) => new Promise((ok, no) => { const id = ++n; wait.set(id, [ok, no]); ws.send(JSON.stringify({id, method: m, params: p})); });
try {
  let pg; for (let i = 0; i < 600 && !pg; i++) { await sleep(100); try { pg = (await (await fetch('http://127.0.0.1:9865/json')).json()).find(x => x.type === 'page'); } catch {} }
  ws = new WebSocket(pg.webSocketDebuggerUrl); await new Promise((a, b) => { ws.onopen = a; ws.onerror = b; }); const log = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const x = wait.get(d.id); wait.delete(d.id); d.error ? x[1](Error(d.error.message)) : x[0](d.result); } else if (d.method === 'Network.responseReceived') { ids.set(d.params.response.url, d.params.requestId); log.push([d.params.response.url.slice(0, 120), d.params.response.status, d.params.response.fromDiskCache]); } else if (d.method === 'Network.loadingFailed') log.push(['FAILED', d.params.errorText, d.params.requestId]); };
  await send('Network.enable'); await send('Page.enable'); await send('Page.navigate', {url: 'http://127.0.0.1:8865/'}); await sleep(6000);
  let css = ''; for (const [url, id] of ids) { if (!/^https:/.test(url)) continue; const c = await send('Network.getResponseBody', {requestId: id}).catch(e => ({err: e.message})); console.log(url.slice(0, 90), c.err || (c.base64Encoded ? 'b64 ' : 'text ') + c.body.length); if (c.err) continue; if (/googleapis/.test(url)) css = c.base64Encoded ? Buffer.from(c.body, 'base64').toString('utf8') : c.body; else fs.writeFileSync(path.join(OUT, path.basename(new URL(url).pathname)), Buffer.from(c.body, 'base64')); }
  fs.writeFileSync(path.join(OUT, 'fonts.css'), css.replace(/https:\/\/fonts\.gstatic\.com\/[^)]*\//g, '/k5fonts/')); console.log('css', css.length, JSON.stringify(log).length);
  console.log((await send('Runtime.evaluate', {expression: 'JSON.stringify([...document.fonts].filter(f=>f.status!=="unloaded").map(f=>[f.family,f.weight,f.status,f.unicodeRange.slice(0,24)]))', returnByValue: true})).result.value);
  await send('Browser.close').catch(() => {});
} catch (e) { console.log('FAILED', e.stack); }
await sleep(500); chrome.kill(); srv.close(); process.exit(0);
