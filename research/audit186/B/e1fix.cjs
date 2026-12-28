const {model,held,closedRow,flatWith,data,pos,run,first,brief}=require('./hfix.cjs');
const P='SUMMIT opposing pressure';
const show=(n,m)=>console.log(n,JSON.stringify(brief(first(m))));
console.log('pos',JSON.stringify(pos));
// 1 baseline pressure
show('1 baseline',run(held(103),held(104),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})])));
// 2 pressure with reading exactly at signal + readings between (wait several steps)
show('2 wait 4.9s',run(held(103),held(103.2),held(104),held(105),held(106),held(107),held(108),flatWith(108.5,[closedRow({t_out:108.1,exit_trigger_t:104.2,pressure_delay:4.9,reason:P})])));
// 3 rounding: true delay 1.40004 -> rounded 1.4 ; t_out 104.60004
show('3 rounding',run(held(103),held(104),flatWith(105,[closedRow({t_out:104.60004,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})])));
// 3b rounding at .00005 exactly + epoch magnitudes
{const S=1766464983.2,tout=S+1.40005;const d=Math.round((tout-S)*1e4)/1e4;console.log('3b epoch delay',d,'resid',tout-d-((S+1)-1),'S+1-1===S',(S+1)-1===S);}
// 4 missing delay (older closed row / different publisher)
show('4 no delay',run(held(103),held(104),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,reason:P})])));
// 5 inconsistent delay
show('5 bad delay',run(held(103),held(104),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:2.4,reason:P})])));
// 6 reason changed between (superseded): pending recorded then closed with other trigger
show('6 superseded pending',run(held(102),held(103,{pending:{since:102.5,reason:'STOP x'}}),held(104),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.3,reason:'TRAIL y'})])));
// 6b same but TIME close without exit_trigger_t
show('6b TIME close',run(held(102),held(103,{pending:{since:102.5,reason:'STOP x'}}),held(104),flatWith(105,[closedRow({t_out:104.6,reason:'TIME (15:40 flatten)'})])));
// 7 pressure armed open (pressure_at published) then pressure sale; open pos has pressure_at
show('7 pressure_at open',run(held(103),held(103.2,{pressure_at:103.2}),held(104,{pressure_at:103.2}),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})])));
// 8 stream break between signal and sale: reading at 103 (pre-signal), reconnect at 104
{const s2={...held(104),reconnects:1,blackout:{on:false,gaps_today:0}};const a={...held(103),reconnects:0,blackout:{on:false,gaps_today:0}};
 const f={...flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})]),reconnects:1,blackout:{on:false,gaps_today:0}};
 show('8 break after signal',run({...held(102),reconnects:0,blackout:{on:false,gaps_today:0}},a,s2,f));}
// 9 sale on session boundary: closed row arrives only on DONE publication, t_out == published
{const f={...flatWith(104.6,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})]),feed:'DONE',phase:'CLOSED'};
 show('9 terminal same instant',run(held(103),held(104),f));}
// 9b terminal where pos is still present in the DONE publication and closed row never comes
{const f={...held(105),feed:'DONE',phase:'CLOSED'};const m=run(held(103),held(104),f);show('9b terminal still held',m);}
// 10 late publication: closed row appears 20 s later
show('10 late row',run(held(103),held(104),flatWith(105,[]),flatWith(125,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})])));
// 11 late row after 900 s
show('11 >900s',run(held(103),held(104),flatWith(105,[]),flatWith(1006,[]),flatWith(1007,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})])));
