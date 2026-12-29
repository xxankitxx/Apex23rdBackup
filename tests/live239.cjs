'use strict';
// Generated dashboard messages, in offline Chrome. No market feed or tape.
// Pass --baseline PATH/app.js to compare the old quote redraws and output.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const { chromium } = require('playwright');
const src = path.join(__dirname, '../apex/static');
const origin = 'http://127.0.0.1:43826';
const i = process.argv.indexOf('--baseline');
const before = i === -1 ? null : process.argv[i + 1];
if (i >= 0) assert.ok(before && fs.existsSync(before));

async function probe(browser, original) {
  const page = await browser.newPage({offline:true, reducedMotion:'reduce', viewport:{width:1440, height:960}});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  try {
    await page.route('**/*', route => {
      const u = new URL(route.request().url());
      if (u.origin !== origin) return route.abort();
      const file = u.pathname === '/' ? 'index.html' :
        /^\/static\/[\w.-]+\.(js|css)$/.test(u.pathname) ? path.basename(u.pathname) : null;
      if (!file) return route.abort();
      return route.fulfill({path: original && file === 'app.js' ? before : path.join(src,file)});
    });
    await page.addInitScript(() => {
      window.ms = Date.parse('2026-12-30T10:10:00+05:30');
      Date.now = () => window.ms;
      window.contract = {id:3, key:'NIFTY|OPT|2027-01-05|25000|CE', strike:25000, rr:'CE', expiry:'2027-01-05'};
      window.sockets = {};
      window.fetch = async url => url === '/api/instruments'
        ? new Response(JSON.stringify({items:[contract], version:12})) : new Response('{}',{status:404});
      window.WebSocket = class {
        constructor(url) {
          this.readyState = 1;
          sockets[new URL(url).pathname.split('/').at(-1)] = this;
          queueMicrotask(() => this.onopen?.());
        }
        close() { this.readyState = 3; }
        send() {}
      };
      window.chart = {draws:0, lines:0, words:[]};
      const proto = CanvasRenderingContext2D.prototype;
      for (const key of ['clearRect','lineTo','fillText']) {
        const method = proto[key];
        proto[key] = function (...args) {
          if (this.canvas.id === 'posline') {
            if (key === 'clearRect') { chart.draws++; chart.words = []; }
            if (key === 'lineTo') chart.lines++;
            if (key === 'fillText') chart.words.push(args[0]);
          }
          return method.apply(this,args);
        };
      }
    });
    await page.goto(origin, {waitUntil:'load'});
    const result = await page.evaluate(async () => {
      const at = () => Date.now()/1000;
      const pos = {...contract, t_in:at()-780, trigger_t:at()-781, src:'apex_edge', side:'CE', entry:100, last:100,
        best_prem:100, qty:975, lots:15, hold_s:780, true_fill:true, fill_in:'sweep', fill_entry:100, buy_fee:50,
        max_hold_s:1800, dir:1, time_in:'09:57:00', g:{delta:.5}, win_chance:{p_show:58,age:1}};
      const by = id => document.getElementById(id);
      const fold = by('fold-trade');
      const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
      const post = (target, obj) => sockets[target].onmessage({data:JSON.stringify(obj)});
      const publish = (p = pos) => {
        window.ms += 250;
        post('state', {day:'2026-12-30', now:new Date(Date.now()+19800000).toISOString().slice(0,19).replace('T',' '),
          published_s:at(),gateway_time_s:at(),engine_age_ms:2,feed_age_ms:3,
          mode:'live',feed:'LIVE',phase:'CTS',champion:'conductor',w0:pos.expiry,health:{lag_s:.01},blackout:{on:false,gaps_today:0},
          lot_size:65,slice_limit:1755,spot:24980,fut:25000,fut_ltp:25000,atm:25000,
          book:{capital:100000,capital_exact:100000},books:[],trades:[],pos:p,
          conductor:{policy:'pair',parallel:[],refused_n:0},voice:{books:[]},reconnects:0,params:{},heroes:[]});
      };
      const push = (...prices) => {
        window.ms += 8;
        post('ticks', {v:12, gateway_time_s:at(), r:prices.map(px => [3,px,px-.1,px+.1,2100,1700,10000,200,1])});
      };
      async function toggle(open) {
        const toggled = new Promise(resolve => fold.addEventListener('toggle',resolve,{once:true}));
        fold.open = open;
        await toggled; await frame();
      }
      const readings = {};
      function record(label) {
        const view = ApexTrade.view();
        readings[label] = {draws:chart.draws, lines:chart.lines, words:chart.words, width:by('posline')?.width,
          last:by('poslast')?.textContent, peak:by('pospeak')?.textContent, pnl:by('pospnl')?.textContent,
          money:view.netRs, high:view.premiumHigh, low:view.premiumLow, now:view.now, state:view.state, status:view.status};
        chart.draws = chart.lines = 0;
      }
      publish(); push(); await frame(); await frame();
      // Populate the real bounded chart directly, without any past market data.
      for (let j=0;j<2800;j++) pushPnl(36000+j/5, Math.sin(j/9));
      publish(); record('closed');
      await toggle(true); record('opened');
      publish(); record('state');
      push(137,85,118); await frame(); record('peak');
      for (let n=0;n<16;n++) { push(101+n); await frame(); }
      record('ordinary');
      publish({...pos, lock_armed:true, lock_floor:103}); record('floor');
      by('posline').style.setProperty('width','140px','important');
      window.dispatchEvent(new Event('resize')); await frame(); record('resize');
      await toggle(false);
      push(149,79,110); await frame(); publish(); record('hidden');
      await toggle(true); record('reopened');
      publish({...pos,mark_stale:true});
      push(290); await frame(); await toggle(false); await toggle(true); record('stale');
      publish(); push(126); await frame(); record('recovered');
      push(155); publish(null); await frame(); await toggle(false); await toggle(true); record('sale');
      return readings;
    });
    assert.deepEqual(errors, []);
    return result;
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']});
  try {
    const old = before && await probe(browser,true);
    const r = await probe(browser,false);
    for (const key of ['closed','ordinary','hidden','stale','sale']) assert.equal(r[key].draws,0,key);
    for (const key of ['opened','state','peak','floor','resize','reopened','recovered']) assert.ok(r[key].draws>0,key);
    assert.ok(r.peak.lines>5500);
    assert.deepEqual(r.ordinary.words,r.peak.words);
    assert.deepEqual([r.peak.high,r.peak.low,r.peak.now],[137,85,118]);
    assert.deepEqual([r.ordinary.now,r.ordinary.money],[116,15550]);
    assert.notEqual(r.ordinary.pnl,r.peak.pnl);
    assert.match(r.ordinary.last,/116/);
    assert.match(r.floor.words.join(' '),/floor .*3/);
    assert.notEqual(r.resize.width,r.floor.width);
    assert.deepEqual([r.hidden.high,r.hidden.low,r.hidden.now],[149,79,110]);
    assert.match(r.reopened.words.join(' '),/best .*49/);
    assert.notEqual(r.stale.state,'live');
    assert.equal(r.stale.high,149);
    assert.equal(r.recovered.now,126);
    assert.notEqual(r.sale.status,'held');
    if (old) {
      assert.equal(old.ordinary.draws,16);
      for (const key of Object.keys(r)) {
        for (const field of ['last','peak','pnl','money','high','low','now','state','status'])
          assert.equal(r[key][field],old[key][field],key+' '+field);
      }
      for (const key of ['state','peak','ordinary','floor','resize','recovered']) assert.deepEqual(r[key].words,old[key].words,key);
    }
    const counts = x => x && {draws:x.ordinary.draws, lineTo:x.ordinary.lines};
    console.log(JSON.stringify({cases:Object.keys(r).length,ordinaryFrames:16,original:counts(old),updated:counts(r)}));
  } finally { await browser.close(); }
})().catch(e => {console.error(e);process.exitCode=1;});
