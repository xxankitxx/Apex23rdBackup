// K1: several whole trades, two pages at a time, each on its own clock (simserver.mjs, vclock.js). One server, one Chrome.
//   node multi.mjs jobs.json [--par 2] [--static DIR]      jobs.json: [{name, scenario, q, size, open, from, until, pics:[..], every, look, acts:[{at,js,shot}]}]
import {spawn, execFileSync} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; }, sleep = ms => new Promise(r => setTimeout(r, ms));
const JOBS = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), PAR = Number(arg('par', '2')), PORT = 8861, CP = 9861, OUT = path.join(HERE, 'logs'), PIC = path.join(HERE, 'pics'), WORK = path.join(HERE, 'work');
for (const d of [OUT, PIC, WORK]) fs.mkdirSync(d, {recursive: true});
const tag = path.basename(process.argv[2], '.json'), say = (...a) => { const l = new Date(Date.now() + 19800000).toISOString().slice(11, 19) + ' ' + a.join(' '); console.log(l); fs.appendFileSync(path.join(OUT, tag + '.progress'), l + '\n'); };
const INPAGE = fs.readFileSync(path.join(HERE, 'inpage.js'), 'utf8'), VCLOCK = fs.readFileSync(path.join(HERE, 'vclock.js'), 'utf8'), up = pid => { try { os.setPriority(pid, os.constants.priority.PRIORITY_ABOVE_NORMAL); } catch {} };
const profile = path.join(WORK, 'chrome_' + process.pid); fs.mkdirSync(profile, {recursive: true});
const server = spawn(process.execPath, [path.join(HERE, 'simserver.mjs'), '--port', String(PORT), '--work', path.join(WORK, 'sim'), ...(arg('static') ? ['--static', arg('static')] : [])], {stdio: ['ignore', fs.openSync(path.join(OUT, tag + '_server.log'), 'w'), fs.openSync(path.join(OUT, tag + '_server.err'), 'w')]}); up(server.pid);
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--remote-debugging-port=' + CP, '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--mute-audio', '--hide-scrollbars', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--window-size=1536,864', 'about:blank'], {stdio: 'ignore'}); up(chrome.pid);
let ws, n = 0, code = 0; const wait = new Map(), errs = new Map();
const send = (method, params = {}, s) => new Promise((ok, no) => { const id = ++n; wait.set(id, [ok, no]); ws.send(JSON.stringify({id, method, params, ...(s ? {sessionId: s} : {})})); });
const DAY = '2026-12-24', sec = x => Date.parse(`${DAY}T${x.split('.')[0]}+05:30`) / 1000 + (x.includes('.') ? Number('0.' + x.split('.')[1]) : 0), hm = t => new Date((t + 19800) * 1000).toISOString().slice(11, 21);
async function one(j) {
  const [W, H] = (j.size || '1536x864').split('x').map(Number), name = j.name; let S, tg, ctx; const js = async e => { const r = await send('Runtime.evaluate', {expression: e, returnByValue: true, awaitPromise: true}, S); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  const shot = async (file, q = 72) => { await js('window.__vt.paint()'); const r = await send('Page.captureScreenshot', {format: 'jpeg', quality: q}, S); fs.writeFileSync(file, Buffer.from(r.data, 'base64')); };
  try {
    ctx = (await send('Target.createBrowserContext')).browserContextId; tg = (await send('Target.createTarget', {url: 'about:blank', browserContextId: ctx, newWindow: true, width: W, height: H})).targetId; S = (await send('Target.attachToTarget', {targetId: tg, flatten: true})).sessionId; errs.set(S, []);
    await send('Runtime.enable', {}, S); await send('Page.enable', {}, S); await send('Emulation.setDeviceMetricsOverride', {width: W, height: H, deviceScaleFactor: 1, mobile: false}, S); await send('Emulation.setFocusEmulationEnabled', {enabled: true}, S);
    const sid = name + '_' + process.pid, o = await (await fetch(`http://127.0.0.1:${PORT}/k1/open?sid=${sid}&scenario=${j.scenario}${j.q ? '&' + j.q : ''}`)).json();
    await send('Page.addScriptToEvaluateOnNewDocument', {source: VCLOCK.replaceAll('__SID__', sid).replaceAll('__START__', String(o.start)) + (j.before ? '\n;' + j.before : '')}, S);
    await send('Page.navigate', {url: `http://127.0.0.1:${PORT}/`}, S); for (let i = 0; i < 1800; i++) { await sleep(100); try { if (await js('document.readyState==="complete"&&!!window.__vt&&!!window.ApexInsights')) break; } catch {} }
    try { for (const p of (await send('SystemInfo.getProcessInfo')).processInfo) up(p.id); } catch {}
    const openAll = async (first) => { if (j.open && !(first && j.open === 'late')) await js(`document.querySelectorAll('details').forEach(d=>{d.open=true})`); }; await openAll(true);
    const from = j.from ? sec(j.from) : o.t0 - 3, stop = j.until ? sec(j.until) : o.t1 - 1; const hash = (await import('node:crypto')).createHash('md5'); for (const x of ['index.html', 'style.css', 'live-card.js', 'score-trail.js', 'insights.js', 'insight-model.js', 'app.js', 'folds.js', 'panels.js', 'live-card.css']) { try { hash.update(fs.readFileSync(path.join(HERE, '../../../../apex/static', x))); } catch {} } say(name, 'page files', hash.digest('hex').slice(0, 8), 'open at', hm(o.start), 'recording', hm(from), 'to', hm(stop)); let r0 = performance.now();
    for (let t = o.start + 5; t < from; t += 20) await js(`window.__vt.run(${t})`); await js(`window.__vt.run(${from})`); say(name, 'history done in', ((performance.now() - r0) / 1000).toFixed(0), 's for', (from - o.start).toFixed(0), 's'); await openAll();
    if (j.look) await js(`window.__k1look=${j.look}`); say(name, 'recorder', await js(INPAGE));
    const f = fs.createWriteStream(path.join(OUT, `${name}.jsonl`)), pics = (j.pics || []).map(x => ({at: sec(x), tag: x.replace(/[:.]/g, '')})); if (j.every) for (let x = from + 5; x < stop; x += j.every) pics.push({at: x, tag: hm(x).slice(0, 8).replace(/:/g, '')});
    const acts = (j.acts || []).map(a => ({...a, at: sec(a.at)})), stops = [...new Set([...pics.map(p => p.at), ...acts.map(a => a.at), ...Array.from({length: Math.ceil((stop - from) / 5)}, (_, i) => Math.min(stop, from + 5 * (i + 1)))])].filter(x => x > from && x <= stop).sort((a, b) => a - b); r0 = performance.now(); let k = 0;
    for (const t of stops) {
      await js(`window.__vt.run(${t})`); for (const a of acts.filter(a => a.at === t)) say(name, hm(t), 'act', a.js?.slice(0, 80), '->', JSON.stringify(await js(a.js))); for (const p of pics.filter(p => p.at === t)) await shot(path.join(PIC, `${name}_${p.tag}.jpg`));
      const x = await js('JSON.stringify(window.__k1.take())'); f.write(x + '\n'); if (++k % 36 === 0) say(name, hm(t), 'real seconds', ((performance.now() - r0) / 1000).toFixed(0));
    }
    fs.writeFileSync(path.join(OUT, name + '_end.json'), await js('JSON.stringify({end:window.__k1.end(),st:window.__k1.st,spent:window.__vt.spent})')); f.end();
    if (j.full) try { const h = await js('Math.min(14000,document.documentElement.scrollHeight)'); await js('window.__vt.paint()'); const r = await send('Page.captureScreenshot', {format: 'jpeg', quality: 55, captureBeyondViewport: true, clip: {x: 0, y: 0, width: W, height: h, scale: 1}}, S); fs.writeFileSync(path.join(PIC, name + '_full.jpg'), Buffer.from(r.data, 'base64')); } catch (e) { say(name, 'full picture failed', e.message); }
    say(name, 'DONE:', (stop - from).toFixed(0), 's in', ((performance.now() - r0) / 1000).toFixed(0), 's;', await (await fetch(`http://127.0.0.1:${PORT}/k1/info?sid=${sid}`)).text(), 'messages', errs.get(S).length);
  } catch (e) { say(name, 'FAILED', e.stack); code = 1; }
  fs.writeFileSync(path.join(OUT, name + '_errors.json'), JSON.stringify([...new Set(errs.get(S) || [])].slice(0, 200), null, 1));
  try { await send('Target.closeTarget', {targetId: tg}); await send('Target.disposeBrowserContext', {browserContextId: ctx}); } catch {}
}
try {
  for (let i = 0; i < 200; i++) { await sleep(100); try { await fetch(`http://127.0.0.1:${PORT}/k1/info?sid=x`); break; } catch {} }
  let ver; for (let i = 0; i < 600 && !ver; i++) { await sleep(100); try { ver = await (await fetch(`http://127.0.0.1:${CP}/json/version`)).json(); } catch {} } if (!ver) throw Error('Chrome did not start');
  ws = new WebSocket(ver.webSocketDebuggerUrl); await new Promise((a, b) => { ws.onopen = a; ws.onerror = b; });
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const x = wait.get(d.id); wait.delete(d.id); d.error ? x[1](Error(d.error.message)) : x[0](d.result); return; } const E = errs.get(d.sessionId); if (!E) return;
    if (d.method === 'Runtime.exceptionThrown') E.push('EXC ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text)); else if (d.method === 'Runtime.consoleAPICalled' && ['error', 'warning', 'log'].includes(d.params.type)) E.push(d.params.type + ': ' + d.params.args.map(a => a.value ?? a.description).join(' ')); };
  const left = [...JOBS]; await Promise.all(Array.from({length: PAR}, async () => { while (left.length) await one(left.shift()); }));
} catch (e) { say('FAILED', e.stack); code = 1; }
try { await Promise.race([send('Browser.close'), sleep(1500)]); } catch {} await sleep(400);
try { execFileSync('powershell', ['-NoProfile', '-Command', `Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`], {stdio: 'ignore', timeout: 60000}); } catch {}
chrome.kill(); server.kill(); await sleep(400); try { fs.rmSync(profile, {recursive: true, force: true, maxRetries: 8, retryDelay: 250}); } catch {} say('all jobs done, code', code); process.exit(code);
