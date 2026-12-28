(()=>{const f0=window.fetch;window.fetch=async(u,o)=>{const r=await f0(u,o);const m=/live\/(trade_card|indicators)/.exec(String(u));if(!m)return r;const v=await r.json();
if(m[1]==='indicators')v.t='15:44';
if(m[1]==='trade_card'&&v.headline){const c={source:'held estimate',method:'summit_net_v1',basis:'pair',p:62.4,p_show:62,reason:'',book_n:29,book_won:16,book_p:55.2,trades:400,days:45,band:{lo:60,hi:70,happened:61,n:300},gain_pct:4.9};const h={...v.headline};delete h.run;h.net_odds=c;h.chance=c;v.headline=h;}
return new Response(JSON.stringify(v))};
const it=(key,time,tone,text)=>({key,time,tone,text,kind:'x',n:1,t:hms(time)});
const items=[it('w','10:14:05','warning','HDFCBANK is pulling the index against you (-3.2 pts) and 9 of the heavyweights now hurt — the move has lost its sponsors.'),it('p','10:12:00','praise','spot_orb45 took this one at a fair price. The rest is up to Nifty.'),it('t','10:09:00','information','Time decay has cost 1.4 points so far.'),it('c','10:05:00','caution','Volatility is doing 40 % of the work.'),it('i','10:01:00','information','Bought.')];
const mk=t=>({commentary:{items},pos:cur0.pos,now:cur0.now,trades:cur0.trades});
const cur0=window.__s||null;
const orig=window.renderCommentary;let n=0;
window.renderCommentary=(s,now)=>orig(s.pos?{...s,commentary:{items}}:s,now);
document.querySelectorAll('details.fold').forEach(d=>d.open=/trade|remarks|ind|books|before/.test(d.id));
document.querySelectorAll('.fold details').forEach(d=>d.open=false);return 1})()
