"""Rebuild the results and decision document from complete engine runs."""
import csv
import json
import statistics
from collections import Counter, defaultdict
from score import score, NAMES, MAIN, ALL, BASE, OUT, DOC, HERE, save, data
from metrics import stats_for, compare
from dashboard import render
from outcomes import analyze

C, F = MAIN
def rs(x):
    if x is None:
        return "—"
    return f"{x:+,.2f}" if abs(x)>.00499 else "0"

def signature(t):
    return tuple(t.get(k) for k in ('src','key','trigger_t','t_in','entry','entry_ask','qty','t_out','exit','exit_bid','pnl_rs','reason'))

def evidence(done):
    gates, pressure, controls = [], [], []
    for d,p in done.items():
        old=next((BASE.parent/'doc149').glob(d+'*/engine.json')).parent
        def extract(z):
            raw=data(z/'paper'/(d+'.json'))
            return {k:list(map(signature,v['trades'])) for k,v in raw.items() if isinstance(v,dict) and 'trades' in v}
        previous,current=extract(old),extract(p)
        a,b=previous[C],current[C]
        common=previous.keys() & current.keys()
        changes=sorted(k for k in common if previous[k]!=current[k])
        control=dict(day=d,previous=len(a),now=len(b),identical=a==b,
                     old=round(sum(t[-2] for t in a),2),new=round(sum(t[-2] for t in b),2),
                     previous_p05=len(previous['p05_adaptive']),current_p05=len(current['p05_adaptive']),
                     p05_identical=previous['p05_adaptive']==current['p05_adaptive'],
                     shared_books=len(common),different_books=" ".join(changes))
        for completed in sorted((BASE.parent/'doc150_control').glob(d+"*/complete.json")):
            standalone=extract(completed.parent)
            control.update(standalone_dir=completed.parent.name,
                           standalone_trades=len(standalone[C]),standalone_matches=standalone[C]==b,
                           standalone_p05_matches=standalone['p05_adaptive']==current['p05_adaptive'],
                           standalone_differences=" ".join(sorted(k for k in standalone.keys() & current.keys() if standalone[k]!=current[k])))
        controls.append(control)
        for line in (p/'gates.jsonl').read_bytes().splitlines():
            g=json.loads(line)
            ratio=(.5*g['gamma']*g['variance']/abs(g['theta'])) if g.get('theta') and g.get('gamma') and g.get('variance') is not None else None
            gates.append(dict(day=d,**g,ratio=ratio))
        for k in ALL:
            for line in (p/'paper'/f'{k}_{d}.jsonl').read_bytes().splitlines():
                r=json.loads(line)
                if r['event'] in ('opposing_turn','pressure_expired','pressure_unfilled','management') or (
                        r['event']=='exit' and r.get('reason')=='SUMMIT opposing pressure'):
                    pressure.append(dict(day=d,account=k,**r))
    save("gate_readings",gates)
    save("management",pressure)
    save("baseline_check",controls)
    return gates,pressure,controls

def contrast(days,idx,ledger):
    rows=[]
    orders=defaultdict(list)
    for x in ledger:
        orders[x['day'],x['account']].append(x)
    for d in days:
        r=dict(day=d,status=idx[d,C]['status'],expiry=d==idx[d,C]['near_expiry'])
        for k in MAIN:
            t=idx[d,k]
            for field in ('trades','touch_wins','touch_losses','gross','touch_won','touch_lost','touch_charges','touch',
                          'touch_booked_peak','touch_from_peak','depth','stress'):
                val=t.get(field)
                r[('Summit' if k==C else 'Combined')+'_'+field]=round(val,2) if isinstance(val,float) else val
        for mode in ('touch','depth','stress','gross'):
            if all(idx[d,k][mode] is not None for k in MAIN):
                r[mode+'_delta']=round(idx[d,F][mode]-idx[d,C][mode],2)
        for k in ALL[1:-1]:
            r[k+'_touch']=idx[d,k]['touch']
        def trade_id(t):
            return t['source'],t['contract'],t['tin'],t['tout'],t['entry'],t['exit'],t['qty']
        for i in range(max(len(orders[d,C]),len(orders[d,F]))):
            a,b=[orders[d,k][i] if i<len(orders[d,k]) else None for k in MAIN]
            if not a or not b or trade_id(a)!=trade_id(b):
                r.update(first_different_trade=i+1)
                for k,t in zip(('reference','combined'),(a,b)):
                    if t:
                        r.update({k+'_'+name:t[name] for name in ('source','entry_time','exit_time','contract','reason')})
                break
        rows.append(r)
    save("comparison",rows)
    return rows

def report():
    coverage,done,daily,trades,runs,events,missing,checks=score()
    ds=[t["day"] for t in runs if t["status"]=="scored"]
    if not ds:
        return
    idx={(x['day'],x['account']):x for x in daily}
    diffs=contrast(done,idx,trades)
    gates,pressure,controls=evidence(done)
    render(ds,done,idx,trades,coverage)
    valid=[d for d in ds if all(idx[d,k]['touch'] is not None for k in ALL)]
    features,outcomes=analyze(valid,idx,trades)
    clean={x['day'] for x in runs if not x['packet_errors'] and not x['dropped'] and x['packets']==x["independent_packets"] and not x['missing_depth_matches']}
    def summary(ks,days,mode,tag):
        use=[d for d in days if all(idx[d,k][mode] is not None for k in ks)]
        if not use:
            return []
        rows=[]
        for k in ks:
            a=[idx[d,k] for d in use]
            s=stats_for(a,mode)
            bleed=sum(x.get(mode+'_booked_peak',x['booked_peak'])>0 and x[mode]<0 for x in a)
            rows.append(dict(cohort=tag,mode=mode,account=k,positive_then_red=bleed,**s))
        return rows
    allrows=summary(ALL,ds,'touch','all eight')
    samples={'Comparable':valid,'Intact files':[d for d in valid if d in clean],
             'Expiry':[d for d in valid if d==idx[d,C]['near_expiry']],
             'Other dates':[d for d in valid if d!=idx[d,C]['near_expiry']],
             'October–November':[d for d in valid if d<'2026-12'],'December':[d for d in valid if d>='2026-12']}
    sensitivity=[(mode,summary(MAIN,ds,mode,'main')) for mode in ('gross','fees','touch','depth','stress')]
    cohorts={tag:summary(MAIN,days,'touch',tag) for tag,days in samples.items()}
    other=[a for mode in ("fees","depth","stress","gross") for a in summary(ALL,ds,mode,"all eight")]
    subgroups=[a for tag,days in samples.items() if tag!="Comparable" for a in summary(ALL,days,"touch","all eight / "+tag)]
    save('summary',allrows+[a for mode,rows in sensitivity for a in rows]+[a for rows in cohorts.values() for a in rows]+other+subgroups)
    paired=[compare(valid,idx,"touch",C,k) for k in ALL[1:]] if valid else []
    save('paired',paired)
    parts=[]
    add=parts.append
    def table(labels,rows):
        add('\n'.join('| '+' | '.join(map(str,v))+' |' for v in [labels,['---']*len(labels),*rows]))
    add('# 150 · Do the three Summit changes improve profitability and consistency?')
    add(f"**{len(done)} of {len(coverage['days'])} market recordings complete** · {len(ds)} scored · 18 December 2026 reference policy · Indian rupees · IST")
    add("[Open the interactive trade comparison](../research/audits/doc150/results/comparison.html) · [Day-by-day CSV](../research/audits/doc150/results/comparison.csv) · [All accounts and charges](../research/audits/doc150/results/daily.csv) · [Every trade](../research/audits/doc150/results/trades.csv)")
    if len(done)<len(coverage['days']):
        add("**Partial results.** Dates ran in a nonchronological order. Unfinished sessions are absent, never counted as zero.")
    elif (HERE/"decision.md").is_file():
        add((HERE/"decision.md").read_text('utf8'))
    add("## What I implemented")
    add("Each of the eight accounts independently steps through its own orders, active position, exits, account history, Summit rests and future eligibility in the full engine. The three changes create seven possible nonempty combinations. All were specified before the scored batch. No new time-of-day entry ban, partial position or loss-based position sizing was added.")
    add("1. **Clock.** An independent Apex Edge book uses integer-second spot closes from received, trusted quotes. It averages squared 60-second returns over the last 30 minutes across all available starting seconds. It requires five minutes of observations, fresh endpoints and at least 90% valid pairs. Later observations cannot revise a closed second. The threshold stays 0.50. The original account retains the prior estimator. This stabilizes the variance input. Other trigger calculations still depend on the observations the engine receives.")
    add("2. **Plan.** For an actual impulse pullback, the account manages its option independently of whether Apex Edge or the Pullback Filler won the entry. Non-expiring pullbacks use the existing −10%/+20% premium bracket and 30-minute limit. Expiring pullbacks use the existing underlying impulse invalidation, extension target and profit lock. Expiry retests and other setups keep their source’s exit. The account retains emergency exits and the Summit late take.")
    add("3. **Pressure.** A separate signal book watches a 15-minute range break that reverses within 180 seconds. It requires agreement from futures and crossing of the old option spreads in opposite directions over 15 seconds. When the book fills on the opposite side, the held bid must be below its entry ask and at least two of the heavyweight basket, Bank Nifty futures and Fin Nifty must move against the trade over 60 seconds. Both endpoints require quotes no older than five seconds. The basket requires 70% of its weight. Missing values do not vote. To exit, a new quote must arrive one to five seconds later and show sufficient size at the bid or through five levels. An already pending source exit takes precedence. These prices are a proxy for a possible unwind. They do not reveal traders’ intentions.")
    add("## The eight account results")
    add("The main comparison uses the same sessions and prices buys at the ask and sales at the bid plus charges. W/L counts trades. Up/down/flat counts days. A reversal day closed negative after at least one profitable account balance earlier in the day. Drawdown is the largest drop in the cumulative sum of daily results measured at session close.")
    table(["Features","Dates","Trades","W/L","Up/down/flat","Net","Median","Worst","Drawdown","Reversal days"],
          [[NAMES[x['account']],x['days'],x['trades'],f"{x['wins']}/{x['losses']}",f"{x['green']}/{x['red']}/{x['flat']}",rs(x['pnl']),rs(x['median']),rs(x['worst']),rs(-x['max_closed_drawdown']),x['positive_then_red']] for x in allrows])
    add("## Day by day")
    add("All three changes versus current Summit. Each W/L is measured after modeled costs. The CSV includes total money earned by winning trades, total money lost, maximum booked gains, giveback, charges, quantities in the linked ledger and the first different trade on each date.")
    def wl(t):
        return f"{t['touch_wins']}/{t['touch_losses']}" if t["touch"] is not None else "—"
    table(["Day","Summit N","W/L","Summit net","All three N","W/L","All three net","All three Δ","Plan net","Plan + Pressure net"],
        [[d,x['trades'],wl(x),rs(x['touch']),y['trades'],wl(y),rs(y['touch']),rs(y['touch']-x['touch']) if d in valid else '—',
          rs(idx[d,'trial_plan']['touch']),rs(idx[d,'trial_plan_pressure']['touch'])] for d in ds for x,y in [(idx[d,C],idx[d,F])]])
    for d in done:
        if d not in ds:
            x,y=idx[d,C],idx[d,F]
            add(f"**Excluded {d}** · {x['status']} · Summit {x['trades']} trades ({wl(x)}), raw simulation {rs(x['touch'])} · All three {y['trades']} trades ({wl(y)}), raw simulation {rs(y['touch'])}. Figures shown only to reconcile the files.")
    add("## Which change affected the result?")
    add("Each row measures the change in net profit from adding one feature. Alone compares it to Summit. Last adds it to the other two. The average assigns interactions by averaging its contribution across all six possible orders of adding the three features. Those averages sum to the combined difference before rounding. Up and down count dates by the sign of that average.")
    table(["Feature","Alone","Last","Average contribution","Up / down"],
          [[x['feature'].title(),rs(x['alone']),rs(x['last']),rs(x['average']),f"{x['up']} / {x['down']}"] for x in features])
    add("The following table measures whether the strategy preserved large winners. A runner closed at least 20% above its engine entry price. Kept counts the original runners that still closed up at least 20% for the same contract and entry instant. Money and loss classification use ask/bid after charges. The three loss characteristics overlap. Premium movements use the paper prices. Giveback sums declines from the highest realized net profit to the closing result on days that had been positive.")
    table(["Policy","Net winners ₹","Net losers ₹","Runners","Kept","Losses with peak <3%","Losses ≥15 min","Losses down ≥10%","Giveback ₹"],
          [[NAMES[x['account']],rs(x['won']),rs(x['lost']),x['runners'],f"{x['retained']}/{x['baseline_runners']}",x['stalled_losses'],x['long_losses'],x['deep'],rs(x['giveback'])] for x in outcomes])
    add("[Entry-by-entry matches](../research/audits/doc150/results/entry_pairs.csv) · [Net impact by date and type](../research/audits/doc150/results/impact.csv) · [Feature contributions by date](../research/audits/doc150/results/contributions.csv) · [Runner and loss counts](../research/audits/doc150/results/outcomes.csv)")
    add("## Did the differences persist across sessions?")
    add("Differences are compared within each date against Summit. The last column is a descriptive central 95% interval for the mean daily change using 5,000 paired circular resamples of three consecutive sessions. The observations are reused development dates. The interval cannot establish independent future performance or correct for choosing among many variants.")
    table(["Change","Better/worse/tied","Net Δ","Median Δ","Δ without best date","Mean Δ range"],
          [[NAMES[r['challenger']],f"{r['better']}/{r['worse']}/{r['tied']}",rs(r['gain']),rs(r['median']),rs(r['gain_ex_best']),rs(r['block_low'])+" to "+rs(r['block_high'])] for r in paired])
    table(["Session group","Dates","Summit","All three","Δ","Red before/after"],
          [[s,a['days'],rs(a['pnl']),rs(b['pnl']),rs(b['pnl']-a['pnl']),f"{a['red']}/{b['red']}"] for s,g in cohorts.items() if g for a,b in [g]])
    add("### Execution and cost sensitivity")
    table(["Assumption","Common dates","Summit","All three","Δ","Red before/after"],
          [[mode,a['days'],rs(a['pnl']),rs(b['pnl']),rs(b['pnl']-a['pnl']),f"{a['red']}/{b['red']}"] for mode,g in sensitivity if g for a,b in [g]])
    add("For the two exit alternatives, these totals use dates available to all eight accounts. The second figure in each cell is the number of losing days.")
    alt=["trial_plan","trial_plan_pressure"]
    alt_rows=[]
    for s in ["Intact files","Expiry","Other dates","October–November","December","depth","stress"]:
        z={x['account']:x for x in other+subgroups if (x['mode']==s or x['cohort']=='all eight / '+s)}
        if z:
            alt_rows.append([s,z[C]['days']]+[rs(z[k]['pnl'])+" · "+str(z[k]['red']) for k in [C]+alt])
    table(["Sample or pricing","Dates","Summit","Plan","Plan + Pressure"],alt_rows)
    add("**Gross** uses the engine’s own fills. **Fees** adds modeled charges at those prices. **Touch** assumes all units at the ask on entry and bid on exit. **Depth** instead walks up to five visible levels with independently matched depth timestamps, matching top price, freshness within five seconds and enough size. A pricing failure leaves that scenario unknown for the rest of the day. The depth comparison is a subset and can exclude especially active dates. **Stress** adds another 0.25% adverse fill on each side to touch.")
    add("Every day starts with ₹100,000. Each account buys the maximum affordable whole 65-unit lots, one position at a time. The net ledger recalculates affordability after buy charges and compounds subsequent lot counts within the day. Decisions and stop levels use the engine’s original fills. Only the cost ledger changes quantities after fees. The total is the sum of daily results with replenished capital. The tape cannot prove actual order execution, market impact, a broker-specific bill or queue priority.")
    add("The modeled intraday schedule follows [Zerodha](https://zerodha.com/charges/) and [NSE levies](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies). ₹20 brokerage per 3,510-unit slice per side, 0.03553% exchange fee, 0.0001% SEBI, 18% GST on those services, 0.003% buy stamp duty and 0.15% sell STT on premium. No exercise or invoice rounding.")
    add("### How often did the changes actually fire?")
    observed=[]
    for k in ALL:
        ts=[t for t in trades if t['day'] in valid and t['account']==k]
        ev=[t for t in pressure if t['day'] in valid and t['account']==k]
        opposite=[x for x in ev if x['event']=='opposing_turn']
        observed.append([NAMES[k],sum(x['instance']=='edge_clock' for x in ts),sum(x['plan']=='premium' for x in ts),sum(x['plan']=='structure' for x in ts),len(opposite),sum(bool(x.get('losing')) for x in opposite),sum(bool(x.get('losing') and x.get('agreed')) for x in opposite),sum(x['reason']=='SUMMIT opposing pressure' for x in ts)])
    table(["Policy","Clock entries","Premium plan","Structure plan","Opposite alerts","Losing bid","Peer confirmation while losing","Pressure exits"],observed)
    add("The pressure filter is stricter than Doc 149’s retrospective exit experiment. Its signal book uses the original failed-break design with a breach and return of half the scale, where scale is the greater of three points and 1.4826 times the median absolute 15-second forward move. It consumes a level once per side and rounded five-point bucket. A new exposure can appear only when the signal book is free. All-in size is checked at the execution decision. Net impact of freeing the account includes later changed entries.")
    add("## Coverage and audit trail")
    add(f"Full 100 ms engine replay across {sum(x['parts'] for x in runs)} files, {sum(x['steps'] for x in runs):,} engine calls including finalization and {sum(x['packets'] or 0 for x in runs):,} applied packets. {sum(x['packets']==x['independent_packets'] for x in runs)} independent packet counts agree. {sum(r['identical'] for r in controls)} of {len(done)} reference account ledgers matched the previous full replay on source, contract, trigger, entry, exit, both quotes, quantity, gross P&L and reason. The input snapshot includes the previously reconstructed prior ranges and the current c20_9x floor date override only in the replay copy. Missing optional mem_brk nightly inputs are outside the five sources and the 115-book crowd.")
    add("No market packets on "+", ".join(sorted(coverage["empty"]))+". The known frozen call quotes on 19 October disqualify that whole tape. Damaged files are read up to the last readable packet and the next part is processed if available. The intact comparison removes decompression failures, logged drops, count mismatches and unmatched depth levels. No missing time is synthesized.")
    flags=[r for r in runs if r['status']!='scored' or r['packet_errors'] or r['log_warnings'] or r['dropped'] or r['failed_checks'] or r['skipped_checks'] or r['missing_depth_matches']]
    if flags:
        table(["Day","Status","Parts","Damaged","Reported drops","Skipped Summit readings across accounts","Failed checks","Level mismatches"],
            [[r['day'],r['status'],r['parts'],len(r['packet_errors'] or []),r['dropped'],str(r['skipped_checks']),r['failed_checks'],r['missing_depth_matches']] for r in flags])
    add(f"Recorded {len(checks)} sizing or depth capture issues and {len(missing)} first pricing interruptions across all dates, accounts and pricing scenarios. The logs and CSVs retain the quarantined date. No live account was switched.")
    add("[Engine runs](../research/audits/doc150/results/runs.csv) · [Reference checks](../research/audits/doc150/results/baseline_check.csv) · [Gate observations](../research/audits/doc150/results/gate_readings.csv) · [Exit decisions](../research/audits/doc150/results/management.csv) · [Missing prices](../research/audits/doc150/results/unpriced.csv) · [Reproduction](../research/audits/doc150/README.md)")
    DOC.write_text("\n\n".join(parts)+"\n","utf8")
    print("Complete",len(done),"scored",len(ds),"priced",len(valid),"reference matches",sum(x['identical'] for x in controls),"issues",len(checks))
    for r in allrows:
        print(r["account"],r["trades"],r["green"],r["red"],r["pnl"])

if __name__=='__main__':
    report()
