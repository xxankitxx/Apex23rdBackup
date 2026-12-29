"""Private Doc 239 worker comparison. Generated-only, no market or engine access."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from observer238 import ROOT, TRACE, Recorder, progress, stats, phases, matched

HELD = r"""
      const state=JSON.parse(p.split('\t')[1]),open=t-i/4;
      const pos={id:2,key:'NIFTY|OPT|'+testDay+'|25000|CE',rr:'CE',expiry:testDay,
        strike:25000,qty:975,entry:100.25,trigger_t:open+99.5,t_in:open+100,src:'apex_edge',
        win_chance:{p_show:51+i%10},conviction:{chips:[[0,0],[0,28],[0,32]]}};
      // Closed trades already known before this window. All IDs are distinct.
      state.trades=Array.from({length:22},(_,j)=>{
        const u=open-60*(j+1);
        return {...pos,t_in:u,trigger_t:u-1,t_out:u+30,exit_trigger_t:u+29,exit:97,pnl_rs:-3168.75,reason:'Test'};
      });
      state.voice.t=t;
      state.voice.hold={cond:{readings:[{dir:1},{dir:-1}]}};
      state.forecast={t,expiry:testDay,rows:[{tag:'held',side:'CE',strike:25000,up:55,down:32}]};
      if(i>=400&&i<1176)state.pos=pos;
      if(i>=1176)state.trades.unshift({...pos,t_out:open+294,exit_trigger_t:open+293.5,
        exit:125,pnl_rs:24131.25,reason:'Test close'});
      p=2*(i+1)+'\t'+JSON.stringify(state);
"""
CLOSED = r"""
    const stages=rows.flatMap(row=>row.vectors||[]).filter(x=>!x.missing).map(x=>x.stage);
    for(const k of ['before','signal','fill','sale'])assert.ok(stages.includes(k),k+': '+JSON.stringify(stages));
    const actual=snap.journal.stages.at(-1)?.[1];
    assert.ok(actual?.fill&&actual.decision&&!actual.decision.gap&&actual.close&&!actual.close.gap);
    assert.equal(actual.close.at-actual.fill.at,193.75);
    assert.equal(actual.decision.at-actual.fill.at,193.5);
    assert.equal(rows.filter(r=>r.trade).length,194);
    tradeCheck={stages,fill:actual.fill.sequence,decision:actual.decision.sequence,sale:actual.close.sequence};
"""


def make_script(script, trace, hold):
    if trace:
        phases(script)
        s=script.read_text(encoding='utf8')
    else:
        s=TRACE.read_text(encoding='utf8')
        for rel in ('./observer_compare234.cjs','../../tests/observer187.cjs'):
            s=s.replace("require('"+rel+"')","require("+json.dumps(str((TRACE.parent/rel).resolve()))+")")
        s=s.replace("path.resolve(__dirname,'../..')",json.dumps(str(ROOT)))
    s=s.replace('let snap,checkpoints=0;', 'let tradeCheck=null,snap,checkpoints=0;')
    s=s.replace('const out={variant,','const out={tradeCheck,summary:observer.err.find(s=>s.includes("work over")),variant,')
    if hold:
        s=s.replace('      inputs.update(a)',HELD+'      inputs.update(a)')
        s=s.replace('    assert.ok(snap.labExpansion.closed>=1);\n    assert.ok(snap.opportunity.quoted>=1&&snap.opportunity.marked>=1);',CLOSED)
        assert CLOSED in s and HELD in s
    script.write_text(s,encoding='utf8')


def run(args,folder):
    node,reason=Recorder.runtime()
    assert node,reason
    cmd=Recorder.command(node)
    flags=cmd[1:cmd.index(str(Recorder.SCRIPT))]
    archive=json.loads((ROOT/'docs/evidence238/final1.json').read_bytes())
    baseline_hash=next(t['sourceHash'] for t in archive['trials'] if t['variant']=='after')
    order=['before','after','after','before'] if not args.reverse else ['after','before','before','after']
    if args.baseline:
        order=['before']
    cases={'flat':[(8,False,False)],'depth':[(8,True,False)],'held':[(8,True,True)],
           'ten':[(10,True,True)],'wide':[(150,True,True)]}
    report=dict(generated_only=True,matched=args.matched,trials=[])
    for k,case in enumerate(args.cases):
        width,later,held=cases[case][0]
        script=folder/(case+'.cjs')
        make_script(script,args.trace,held)
        def command(v):
            return [node,*flags,str(script),str(width),v,str(ROOT if v=='after' else args.original.resolve()),
                    '--inspect236','--samples',*(['--later'] if later else []),*(['--trace'] if args.trace else [])]
        for i,label in enumerate(order):
            progress(len(report['trials']),len(order)*len(args.cases),f'{case} · {width} options · {label}')
            if args.matched:
                if i%2==0:
                    pair=matched([command(v) for v in order[i:i+2]])
                t=next(pair)
            else:
                t=json.loads(subprocess.check_output(command(label),cwd=ROOT))
            assert t['variant']==label and len(t['times'])==721 and bool(t['tradeCheck'])==held
            if label=='before':
                assert t['sourceHash']==baseline_hash
            t['case']=case
            if held:
                t['hold']=stats(t['times'][:696])
                t['firstFlat']=t['times'][696]
            report['trials'].append(t)
            print(case,label,t.get('hold',t['timed']),flush=True)
        trials=report['trials'][-len(order):]
        ref=next(t for t in trials if t['variant']=='before')
        if not held:
            prior=next(t for t in archive['trials'] if t['variant']=='after' and t['width']==width and t['testDay']==ref['testDay'])
            assert prior['proof']==ref['proof']
        for t in trials:
            assert t['tradeCheck']==ref['tradeCheck']
            for field in ('inputs','accounts','snapshots','normalizedFiles','publications','checkpoints','gaps'):
                assert t['proof'][field]==ref['proof'][field],field
        args.output.write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf8')
    progress(len(report['trials']),len(report['trials']),'All accounts, checksums and stages verified')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('cases',nargs='+',choices=['flat','depth','held','ten','wide'])
    for k in ('trace','matched','reverse','baseline'):
        p.add_argument('--'+k,action='store_true')
    args=p.parse_args()
    assert not(args.baseline and args.matched)
    with tempfile.TemporaryDirectory(prefix='generated239-') as td:
        run(args,Path(td))
