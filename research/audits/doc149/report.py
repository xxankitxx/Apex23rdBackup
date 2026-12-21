"""Generate a comparison from completed full engine sessions."""
from collections import Counter
from score import score, MAIN, NAMES, OUT, HERE, DOC, BASE, save, sha, data, ROOT, check_repeated_prefix
from analysis149 import summarize, reconcile, group, stats_for
from dashboard import render
from exitcheck import evaluate

def rs(v):
    return '—' if v is None else f'{v:+,.2f}' if v else '0'

def wl(r):
    return f"{r['wins']}/{r['losses']}"

def days3(r):
    return f"{r['green']}/{r['red']}/{r['flat']}"

def report():
    coverage,done,daily,trades,runs,vetoes,missing,checks=score()
    days=[r['day'] for r in runs if r["status"]=="scored"]
    if not days:
        print("No completed scoreable dates yet.")
        return
    idx={(r["day"],r["account"]):r for r in daily}
    common,summary,paired,attribution,overlap,runners=summarize(days,idx,trades)
    before,matches=reconcile(done,idx,trades)
    comparison=[]
    for run in runs:
        d=run["day"]
        row={"day":d,"status":run["status"],"expiry":run["near_expiry"]==d,
             "input_read_errors":len(run["packet_errors"] or []),"reported_drops":run["dropped"],
             "three_way_touch":d in common['touch'],"three_way_depth":d in common['depth']}
        for k in MAIN:
            r=idx[d,k]
            for key in ("trades","touch_wins","touch_losses","touch_won","touch_lost","gross","touch_charges",
                        "touch","depth","stress","touch_booked_peak","touch_from_peak"):
                v=r.get(key)
                row[NAMES[k]+"_"+key]=round(v,2) if isinstance(v,float) else v
            if k!=MAIN[0] and d in common["touch"]:
                row[NAMES[k]+"_vs_Summit"]=round(r["touch"]-idx[d,MAIN[0]]["touch"],2)
        for x in before:
            if x["account"]==MAIN[0] and x["day"]==d:
                row.update(recorded_trades=x['old_n'],recorded_gross=round(x['old_gross'],2),recorded_touch=round(x['old_net'],2))
        comparison.append(row)
    save("comparison",comparison)
    render(days,done,idx,trades,coverage)
    result={(x["account"],x["mode"],x["cohort"]):x for x in summary}
    def stats(k,m="touch",period="pooled"):
        return result[k,m,period]
    count=len(coverage["days"])
    complete=len(done)==count
    lead="All tapes processed" if complete else "**IN PROGRESS · Partial totals**"
    parts=[]
    add=parts.append
    def table(labels,rows):
        add('\n'.join('| '+' | '.join(map(str,v))+' |' for v in [labels,['---']*len(labels),*rows]))
    add("# 149 · Which entries improve Summit after execution costs?")
    add("[Side-by-side CSV with one row per day](../research/audits/doc149/results/comparison.csv)")
    add(f"{lead} · {len(done)} of {count} market tapes · 18 December 2026 rules · Simulated intraday NIFTY options · IST")
    add("[Open the interactive ledger](../research/audits/doc149/results/comparison.html) · [Daily gains, losses and charges](../research/audits/doc149/results/daily.csv) · [All trades](../research/audits/doc149/results/trades.csv) · [Replay manifest](../research/audits/doc149/results/runs.csv)")
    add(f"**{len(days)} completed dates qualify before pricing checks.** The table uses the same {len(common['touch'])} dates with valid ask and bid prices for all three strategies. Each session starts with ₹100,000. Every trade uses every affordable 65-unit lot, one position at a time. Figures are in rupees. There are no broker fills or contract notes for these counterfactual orders.")
    if not complete:
        add("The first batch deliberately includes recent and expiry dates. Incomplete sessions are never marked flat.")
    notes=HERE/"interpretation.md"
    if complete and notes.exists():
        add(notes.read_text("utf8"))
    add("## Same dates, engine and capital")
    add("**Summit** uses Leader, Opening Range, Apex Edge, Noise Breakout and Pullback Filler with the 18 December rules. **Pair** accepts the first available eligible trigger from Apex Edge and Opening Range. **Trio** adds Failed Break. The order here resolves simultaneous triggers. Pair and Trio mirror their chosen source until exit, including pending orders. Both keep general account delta and data checks and omit Summit-specific rules. This compares whole policies. A difference cannot be attributed to deleting one rule.")
    add("W/L counts closed trades after repricing. Up/down/flat counts days. Positive and negative amounts already include the charges on those trades. Net includes changes in the number of lots affordable on the next trade.")
    if common["touch"]:
        table(["Ask → bid + fees","Trades","W/L","Up/down/flat","Idle days","Winners","Losers","Charges","Net","Median day","Worst day"],
           [[NAMES[k],r['trades'],wl(r),days3(r),r['idle'],rs(r['won']),rs(r['lost']),f"{r['charges']:,.2f}",rs(r['pnl']),rs(r['median']),rs(r['worst'])] for k in MAIN for r in [stats(k)]])
        table(["Account","Up days ₹","Down days ₹","Best day","Remove best day","Remove best 3","Worst date","Peak-to-trough¹"],
            [[NAMES[k],rs(r["positive_days"]),rs(r["negative_days"]),rs(r["best"]),rs(r["ex_best"]),rs(r["ex_three"]),r["worst_day"],rs(-r['max_closed_drawdown'])] for k in MAIN for r in [stats(k)]])
        add("¹ Maximum drop in the running sum of end-of-day results. Capital resets daily. Intraday losses can be larger.")
    add("## Can the full order be filled at the displayed price?")
    table(["Execution assumption","Common days",*[NAMES[k] for k in MAIN]],
        [[label,len(common[m]),*[rs(stats(k,m)['pnl']) if common[m] else '—' for k in MAIN]] for m,label in
        [('gross','Engine last price, gross'),('fees','Last price + fees'),('touch','Buy ask, sell bid + fees'),('depth','Sweep visible five levels + fees'),('stress','Ask/bid + 25 bp adverse each way + fees')]])
    if common['depth']:
        ds=common["depth"]
        add("Thin markets can drop out of the five-level test. This next comparison keeps exactly those dates for both pricing methods.")
        table(["Account","Days","Ask/bid, same dates","Five levels","Difference","Depth W/L","Depth up/down/flat","Worst"],
            [[NAMES[k],len(ds),rs(touch),rs(r['pnl']),rs(r['pnl']-touch),wl(r),days3(r),rs(r['worst'])] for k in MAIN for r in [stats(k,'depth')] for touch in [sum(idx[d,k]['touch'] for d in ds)]])
    for k in MAIN:
        ts=[t for t in trades if t["day"] in common["touch"] and t["account"]==k]
        if not ts:
            continue
        issue=Counter(x["issue"] for x in missing if x["mode"]=="depth" and x["account"]==k and x["day"] in days)
        add(f"- **{NAMES[k]}**. {sum(t['touch_qty']>t['buy_top'] for t in ts)} of {len(ts)} entries and {sum(t['touch_qty']>t['sell_top'] for t in ts)} exits exceed top-level size at the touch-model quantity. Days with a depth pricing issue by first cause — "+(", ".join(str(n)+" × "+a for a,n in issue.items()) or 'none')+".")
    add("## Every completed day")
    add("Each cell gives **trades · wins/losses · net ₹** at the recorded ask and bid with fees. The last two columns compare to the same day’s Summit. A dash means incomplete pricing.")
    def cell(r):
        return f"{r['trades']} · {r['touch_wins']}/{r['touch_losses']} · {rs(r['touch'])}" if r["touch"] is not None else f"{r['trades']} · —"
    table(["Day",*[NAMES[k] for k in MAIN],"Pair Δ","Trio Δ"],
        [[d,*[cell(idx[d,k]) for k in MAIN],*[rs(idx[d,k]["touch"]-idx[d,MAIN[0]]["touch"]) if d in common["touch"] else '—' for k in MAIN[1:]]] for d in days])
    add("### Gross versus depth by day")
    add("Each cell gives **gross paper ₹ / five-level net ₹**. A missing depth figure never becomes a zero.")
    table(["Day",*[NAMES[k] for k in MAIN]],[[d,*[rs(idx[d,k]['gross'])+" / "+rs(idx[d,k]['depth']) for k in MAIN]] for d in days])
    excluded=[r for r in runs if r['status']!='scored']
    if excluded:
        add("### Excluded from all rankings")
        table(['Day','Reason',*[NAMES[k]+' trades · closed gross' for k in MAIN]],
            [[r['day'],r['status'],*[str(z['trades'])+' · '+rs(z['gross']) for k in MAIN for z in [idx[r['day'],k]]]] for r in excluded])
    add("## Does the advantage repeat?")
    clean=[r['day'] for r in runs if r["day"] in common["touch"] and not r["packet_errors"] and not r["dropped"]
            and r["independent_packets"]==r["packets"] and not r["missing_depth_matches"]]
    add("The file check removes dates with decompression errors, logged drops, inconsistent packet counts or mismatches in captured levels. A readable recording can still contain feed outages.")
    if clean:
        table(["File check","Dates","N","Up/down/flat","Ask/bid net","Median","Worst","Ex-best day"],
            [[NAMES[k],len(clean),r["trades"],days3(r),rs(r["pnl"]),rs(r["median"]),rs(r["worst"]),rs(r["ex_best"])] for k in MAIN for r in [stats_for([idx[d,k] for d in clean],"touch")]])
    add("The two combinations came from looking at the December data. Earlier dates have also been used in strategy development. None of these weeks is independent live validation.")
    table(["Segment","Strategy","Days","Trades","Up/down/flat","Net","Median","Worst"],
        [[r['cohort'],NAMES[r['account']],r['days'],r['trades'],days3(r),rs(r['pnl']),rs(r['median']),rs(r['worst'])] for r in summary if r['mode']=='touch' and r['cohort']!='pooled' and r['account'] in MAIN])
    add("The last column resamples daily paired differences in circular blocks of three consecutive sessions, 5,000 draws, seed 149. It shows sensitivity to which sessions recur. It cannot correct for strategy selection or a change in market conditions.")
    table(["Challenger vs baseline","Days","Better/worse/tied","Total Δ","Median Δ","Without best Δ","Mean Δ · central 95%"],
        [[NAMES[r['challenger']]+' vs '+NAMES[r['baseline']],r['days'],f"{r['better']}/{r['worse']}/{r['tied']}",rs(r['gain']),rs(r['median']),rs(r['gain_ex_best']),rs(r['block_low'])+' to '+rs(r['block_high'])] for r in paired if r['mode']=='touch'])
    add("### Which wins did the change sacrifice?")
    add("An entry matches only when source, contract and exact entry instant match. The change equals avoided losses minus missed wins plus the new trades and the change on shared trades. The last component includes account balance, lot count and differing exits. Runners are entries with a realized gross premium gain of at least 20% on the baseline.")
    table(["Change","Shared","Missed wins ₹","Avoided losses ₹","New entries ₹","Shared Δ","Runner entries kept","Total Δ"],
        [[NAMES[r['baseline']]+' → '+NAMES[r['challenger']],r['shared'],rs(-r['wins_missed']),rs(r['losses_saved']),rs(r['new_net']),rs(r['shared_change']),f"{sum(t['same_fill'] for t in g)}/{len(g)}",rs(r['gain'])] for r in overlap for g in [group(runners,baseline=r['baseline'],challenger=r['challenger'])]])
    add("### Where the results come from")
    add("Each row uses trades that actually obtained the account. Peak uses the source’s observed paper premium during the hold. It is a diagnostic with hindsight. An exit rule cannot assume a fill at this high.")
    table(["Account","Signal","N","W/L","Net","Peak <3%","Peak ≥10%, net loss","Booked ≥20%","Median seconds"],
        [[NAMES[r['account']],r['source'],r['trades'],f"{r['positive']}/{r['negative']}",rs(r['net']),r['never_3'],r['peak10_red'],r['book20'],r['median_seconds']] for r in attribution if r['account'] in MAIN])
    add("### What prevented an entry?")
    events=[]
    for k in MAIN:
        for name in ('occupied','pending','lost_priority','rule_block','release','integrity'):
            rows=[t for t in vetoes if t['day'] in common['touch'] and t['account']==k and t['event']==name]
            if rows:
                rets=[t['return_pct'] for t in rows if t['return_pct'] is not None]
                events.append([NAMES[k],name,len(rows),len(rets),sum(x>0 for x in rets),sum(x<0 for x in rets),sum(x>=20 for x in rets)])
    if events:
        table(["Account","Event","Events","Matched source fills","Positive","Negative","≥20%"],events)
    add("Matches require exactly one same-source and same-contract trigger within 1.5 seconds of the event. The source’s gross percentage tests whether the account passed up a winning idea. Signals overlap and the account is all-in. Summing them would double count capital.")
    add("## A test of traders being forced out")
    add("A fast reversal through a breached level can coincide with one side exiting. [Osler’s stop-loss research](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf) studies cascades in foreign exchange. It motivates a hypothesis. These NIFTY tapes do not identify trapped positions, stop orders or emotions.")
    add("1. Every five seconds, look back 15 minutes at the parity forward, requiring at least 810 fresh one-second rows. Calculate a scale of 1.4826 times the median absolute 15-second change, with a three-point minimum. Arm on a breach of the prior high or low by at least half that scale. Consume each side and rounded five-point level only once per day.\n2. Within 180 seconds require a return through that boundary by half a scale. Buy a put for a failed high or a call for a failed low with the existing strike selector targeting |delta| ≥0.52. The confirmed variant also requires the chosen bid above its ask 15 seconds earlier, opposite-side ask below its earlier bid at that strike, aligned futures movement, fresh parity and valid option quotes aged at most two seconds at both observations.\n3. Use bid targets of +20% and −10%, a 30-minute time exit and normal flattening. The engine trades on subsequent eligible prints. Slippage and gaps can exceed the stop. Test each extra source behind Trio and also alone. These are different trading paths since the strategies need not be free at the same time.")
    table(["Policy","Days","N","Up/down/flat","Ask/bid net","Median","Worst","Without best day"],
        [[NAMES[r['account']],r['days'],r['trades'],days3(r),rs(r['pnl']),rs(r['median']),rs(r['worst']),rs(r['ex_best'])] for r in summary if r['mode']=='touch' and r['cohort']=='pooled'])
    evaluate(done,trades,common,idx,add,table,rs)
    add("## What changed from the earlier audit?")
    rows=[]
    for k in MAIN:
        g=[x for x in before if x['day']>='2026-12' and x['day'] in common['touch'] and x['account']==k]
        if g:
            rows.append([NAMES[k],g[0]['before'],len(g),sum(x['old_n'] for x in g),sum(x['engine_n'] for x in g),rs(sum(x['old_net'] for x in g)),rs(sum(x['engine_net'] for x in g))])
    if rows:
        table(["Account","Doc 148 basis","Dec days","Prior N","Replay N","Prior net","Replay net"],rows)
    dec=[x for x in before if x['day']>='2026-12' and x['account']=='conductor' and x['day'] in days]
    if dec:
        table(["Date","Recorded trades","Replayed trades","Matched","Recorded paper net","Summit replay net","Difference"],
            [[r['day'],r['old_n'],r['engine_n'],r['matched'],rs(r['old_net']),rs(r['engine_net']),rs(r['engine_net']-r['old_net']) if r['engine_net'] is not None else "—"] for r in dec])
    add("Doc 148 used recorded, changing Conductor rules and a reconstruction from successful source fills. Here a pending order can reserve the account, a fill can fail and current rules apply retrospectively. Only 18 December is directly comparable to the current recorded Summit configuration. [Daily reconciliation](../research/audits/doc149/results/doc148_vs_engine.csv) and [order matches](../research/audits/doc149/results/live_matches.csv) use a two-second entry tolerance for the same book and contract.")
    live=group(before,day='2026-12-18',account='conductor')
    if live:
        r=live[0]
        add(f"18 December matched **{r['matched']} of {r['old_n']}** recorded entries to {r['engine_n']} replayed entries. Recorded gross {rs(r['old_gross'])}, replay gross {rs(r['engine_gross'])}.")
        table(["Source","Live in","Replay in","Live out","Replay out","Live gross","Replay gross"],
            [[x['source'],x.get('live_in') or '—',x.get('replay_in') or '—',x.get('live_out') or '—',x.get('replay_out') or '—',rs(x.get('live_pnl')),rs(x.get('replay_pnl'))] for x in matches if x['day']=='2026-12-18'])
    if live and (HERE/'sampling.md').exists():
        add((HERE/'sampling.md').read_text('utf8'))
    add("## Audit trail and limits")
    verified=[r for r in runs if r['independent_packets'] is not None]
    flags=[r for r in runs if r['packet_errors'] or r['log_warnings'] or r['dropped'] or r['missing_depth_matches'] or r['skipped_checks'] or r['failed_checks']]
    add(f"- An independent pass read {len(verified)} tapes. Of these, {sum(r['independent_packets']==r['packets'] for r in verified)} matched engine packet counts. There were {sum(r['missing_depth_matches'] for r in verified)} discrepancies between captured nonempty depth arrays and their raw packet. Both the price quote and depth packet must be at most five seconds old to price the five-level scenario. The table flags missing Summit readings, damaged or incomplete input and replay warnings. The normal engine skips an unavailable Summit reading. It resumes at the next part after an early end. Missing time is never reconstructed.")
    if flags:
        table(["Date","Parts","Read errors","Reported drops","Warning lines","Missing rule observations","Failed evaluations"],
            [[r['day'],r['parts'],len(r['packet_errors'] or []),r['dropped'],r['log_warnings'],str(r['skipped_checks']),r['failed_checks']] for r in flags])
    repeated=check_repeated_prefix(done)
    if repeated:
        same=sum(r['same_worker'] and r['same_inputs'] and r['identical_prefix'] for r in repeated)
        add(f"- A computer restart interrupted {len(repeated)} sessions. The report uses complete reruns only. The captured order and depth records from the interrupted portions total {sum(r['captured'] for r in repeated)}. For {same} of {len(repeated)} sessions their entire sequence was byte-identical with the same input hashes and worker as the rerun. [Restart comparison](../research/audits/doc149/results/restart_check.csv)")
    add(f"- The {len(done)} completed replays used {sum(r['steps'] for r in runs):,} calls to Engine.tick including finalization, {sum(r['packets'] or 0 for r in runs):,} applied packets and {sum(r['parts'] for r in runs)} input files. Packet parts pass through the registry and engine at 100 ms intervals. Sessions run separately and all accounts on the same day share one market stream. Replay cannot recreate the exact scheduling or latency of the live process.")
    add("- No market packets on "+", ".join(sorted(coverage["empty"]))+". The 19 October tape is quarantined under the project’s D-095 defect for frozen call quotes and mid-session changes. Unresolved main accounts are excluded as a group. A completed tape can still contain outages or start late.")
    add("- The private code snapshot enables the Breakout rest, applies the level check to all members and disables the volatility floor. The isolated c20_9x copy also uses its later floor switch. The 115 crowd books stay fixed. The replay seeds historical days, clock data, levels and ranges from earlier dates and the dated noise profile for the session. The historical ranges supplement uses the project’s reconstruction. Older sessions cannot establish prospective performance.")
    add("- The main net model buys at the recorded ask and sells at the bid at the engine fill instants. It assumes the full quantity is available there. The depth model walks five displayed prices and checks size and age. A missing or stale quote, inadequate size or an unaffordable lot leaves the rest of that scenario unpriced. Charges affect quantity and cash. They do not rewrite the engine’s signal, stop, rest or exit decisions. The stress case adds 0.25% on each side to the touch price.")
    add("- Illustrative intraday tariffs from [Zerodha](https://zerodha.com/charges/) and [NSE levies](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies). ₹20 per executed order per 3,510-unit slice on each side, exchange 0.03553% and SEBI 0.0001% of premium turnover, GST 18% of these charges including brokerage, buy stamp duty 0.003% and sell STT 0.15%. No exercise, broker-specific extras or invoice rounding. The model cannot observe market impact, the queue, order rejection, replenishment or partial fills.")
    add(f"- Checks reported {len(checks)} sizing or depth-capture issues, {sum(x['log_warnings'] for x in runs)} log lines matching the warning scan, {sum(x['failed_checks'] for x in runs)} failed rule evaluations and {len(missing)} first pricing interruptions across all accounts and modes. See runs.csv for missing Summit readings, unpriced.csv for pricing interruptions and checks.csv for audit issues where present. The optional mem_brk book lacks its nightly levels in isolation. It belongs to neither Summit’s fixed crowd nor any of the tested entry pools.")
    add("- From the repository root, run `py -3.13 research/audits/doc149/report.py` to rescore the retained runs. `py -3.13 research/audits/doc149/batch.py --go` resumes unfinished days using the frozen snapshot. Input and engine hashes, start settings, pulses and raw paper output live under `data/replay/batch/doc149`. No account, live strategy or sizing setting was switched.")
    add("[Paired differences](../research/audits/doc149/results/paired.csv) · [Runner ledger](../research/audits/doc149/results/runners.csv) · [Trade overlap](../research/audits/doc149/results/overlap.csv) · [Fill depth](../research/audits/doc149/results/depth.csv) · [Decision log](../research/audits/doc149/results/decisions.csv) · [Source contributions](../research/audits/doc149/results/sources.csv)")
    DOC.write_text("\n\n".join(parts)+"\n","utf8")
    print("Completed",len(done),"sessions. Valid",len(days),"touch",len(common['touch']),"depth",len(common['depth']),"checks",len(checks))
    for k in NAMES:
        if (k,'touch','pooled') in result:
            r=stats(k)
            print(k,r['days'],r['trades'],r['green'],r['red'],r['pnl'])


if __name__=="__main__":
    report()
