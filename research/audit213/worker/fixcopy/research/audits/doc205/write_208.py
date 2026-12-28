"""Generate the complete daily and audit tables. Refuse to publish any incomplete dates."""
from pathlib import Path
import collections,sys,math,statistics
from report205 import PRIMARY,PAIR,SUMMIT,B,read
from shadow_report import rows
D=B.parents[3]/'docs'
REF='../data/replay/batch/doc205/'
names=dict(zip(PRIMARY,['Current pair','Summit','A · Premise','B · Premium room','C · Regime','D · Slot','E · Trade state','All five']))
names['combined_plus']='All five + Leader'
def cash(x):
    if x in ('',None):return '—'
    x=float(x);return ('−'if x<0 else '')+f'{abs(x):,.2f}'
def table(header,data):
    return '\n'.join('| '+' | '.join(map(str,values))+' |'for values in [header,[':---']+['---:']*(len(header)-1),*data])
def link(n,label):
    return f'[{label}]({REF}tables/results_{n}.csv)'
def generate():
    cov=rows('coverage');assert len(cov)==46 and all(x['verified']=='True' and x['controlMatch']=='True' for x in cov)
    assert not any(r['severity']!='excluded'for r in rows('errors'))
    p={x['sample']:{}for x in rows('comparison')};c={}
    for x in rows('comparison'):
        c[x['base'],x['variant'],x['sample']]=x
        if x['base']==PAIR:p[x['sample']][x['variant']]=x
    b=p['balanced'];n=int(b[PAIR]['days']);good=set(b[PAIR]['sampleDates'].split('|'))
    day=rows('by_date');fills=rows('fills')
    t=[f'# 208 · All-in engine comparison across 46 recorded dates',
       f'[Interactive trade and day comparison]({REF}Daily-205.html) · [Original design](205_FULL_ENGINE_PROTOCOL_27DEC.md) · [Book-by-book tests](207_SHADOW_BOOK_PROTOCOL_27DEC.md) · [All 46 dates in CSV]({REF}tables/results_by_date.csv)',
       '**The five changes together made the pair worse.** On all 46 dates the pair earned ₹220,917.37, Summit earned ₹1,308,901.52 and the combination lost ₹17,065.43. Removing the defective recording still leaves the combination ₹228,807.30 behind the pair. On these 45 dates it took 34 fewer trades, recorded ten additional losses and gave up five of ten net 20% winners. I would not treat this combination as an improvement.\n\n| All 46 dates, including 19 October | Net ₹ | Trades | Wins | Losses | Red days | ≥20% |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n| Current pair | 220,917.37 | 171 | 84 | 87 | 19 | 10 |\n| Summit | 1,308,901.52 | 255 | 156 | 99 | 16 | 26 |\n| A · Premise | 159,618.42 | 172 | 79 | 93 | 21 | 8 |\n| B · Premium room | 124,371.30 | 151 | 71 | 80 | 20 | 9 |\n| C · Regime | 238,806.93 | 157 | 79 | 78 | 18 | 9 |\n| D · Slot | 220,917.37 | 171 | 84 | 87 | 19 | 10 |\n| E · Trade state | 27,152.27 | 173 | 53 | 120 | 21 | 7 |\n| All five | −17,065.43 | 137 | 39 | 98 | 23 | 5 |\n\n### What explains the difference\n\n- **Trade selection mattered more than exit refinement.** On the 45-date sample, ₹928,731.77 of Summit’s ₹1,015,622.12 advantage came from orders unique to Summit. Orders missing from Summit saved ₹80,534.33 net. Shared entries contributed the remaining ₹6,356.02. This decomposition includes the effect of prior decisions on what could be purchased.\n- **The exits saved smaller amounts than they surrendered.** The combination helped 20 of 36 earlier sales at identical entry exposure, saving ₹134,781.43. The other 16 cost ₹251,342.65. Even an exit rule that helps more often than it hurts can destroy net profit.\n- **The filters removed too many winners.** Of the pair’s 35 explicitly refused orders, 16 losses were avoided and 19 winners were surrendered. The net cost was ₹84,721.72. The remaining damage came from different subsequent exposure and a replacement loss.\n- **The most promising of the five was C alone.** Restricting the opening-range filter to its specified regimes added ₹17,889.56 and removed nine losing trades. It also removed five wins, including one 20% winner. Removing its two biggest incremental gains turns the advantage into a ₹5,488.17 deficit. D had no eligible ranked conflict, so its equality to the pair supplies no evidence for the ranking method.\n- **The extra source did not rescue the package.** Adding Leader produced ₹68,816.18 on 160 trades with 110 losses. It recovered some of the combined loss and still trailed the original pair by ₹150,259.98.\n- **Check the existing Plan + Pressure account as a separate candidate.** It earned ₹1,270,481.19 on 244 trades with 95 losses and 16 red days, ₹35,782.91 above Summit. Only six dates differed. Removing its two best incremental gains leaves a ₹1,577.43 deficit. This is a reason to examine the few changed sales, with little evidence for a general advantage.\n\nThe account-by-account investigation, including what the engine did and which modifications were estimated on existing orders, is in [Doc 209](209_SHADOW_BOOK_FINDINGS.md).',
       f'All 46 tapes completed. The main comparison uses {n} dates shared by the two controls, A through E and the combination. The known defective 19 October recording is shown separately in the calendar. No strategy has been promoted or changed in production.',
       'Each date and account starts afresh at ₹100,000. Purchases use all affordable 65-unit lots after buy charges. Values below are rupees after modeled fees unless stated otherwise. Summing daily results does not model a continuously compounded account. No account totals are added to another account.',
       '## What paid and what lost',
       table(['Account','Net ₹','vs pair','vs Summit','Trades','Won','Lost','Loss %','Green / red / idle','≥20%','Fees ₹'],
         [[names[k],cash(v['net']),cash(v['delta']),cash(c[SUMMIT,k,'balanced']['delta']),v['trades'],v['wins'],v['losses'],v['lossPct'],f"{v['green']} / {v['red']} / {v['quiet']}",v['runners20'],cash(v['fees'])] for k in PRIMARY for v in [b[k]]]),
       'A runner here means the realized net gain was at least 20% of the option premium paid. A market high that could not be sold is not counted. Idle means no closed trade. A flat day with trades goes in neither the green nor red count.',
       '## Do the results depend on a few sessions?',
       'All changes below are differences from the pair on the same dates. The two halves are chronological, not a blind holdout. The best two are removed separately for each strategy using its incremental gains. The interval resamples whole paired dates 2,500 times and does not adjust for testing multiple policies.',
       table(['Policy','Better / worse','First half','Later half','Without two best gains','Paired 95% interval','Extra costs Δ'],
        [[names[k],v['better']+' / '+v['worse'],cash(v['first']),cash(v['second']),cash(v['exBestTwo']),cash(v['CI025'])+' to '+cash(v['CI975']),cash(v['stressDelta'])]for k in PRIMARY[1:]for v in [b[k]]]),
       'These are net amounts after costs for each sample. The stricter sample requires start at or before 09:15, end at or after 15:30, no damaged file, no reversed packet clock, no gap longer than 60 seconds and no known defect. Shorter outages remain possible. Extra cost adds 25 basis points on each leg at the recorded quantity. It does not resize subsequent orders.',
       table(['Account',f"Stricter ({p['balanced_unbroken'][PAIR]['days']})",'Without 17 Nov and 8 Dec','Extra cost net','Median day','Worst day','Peak to trough','Touch legs / total'],
        [[names[k],cash(p['balanced_unbroken'][k]['net']),cash(sum(float(d[k+'_profit'])for d in day if d['day']in good-{'2026-11-17','2026-12-08'})),cash(v['stressAtFixedSize']),cash(v['median']),cash(v['worst']),cash(v['drawdown']),v['touchLegs']+' / '+str(2*int(v['trades']))]for k in PRIMARY for v in [b[k]]]),
       'Peak to trough uses the chronological sum of daily reset profits at the closes. It cannot measure an intraday drawdown. A touch prices the whole quantity at the best quote because the depth data did not establish a full sweep. It can overstate executable profit.',
       '## Day by day',
       'Each account cell shows net ₹, then wins / losses / total trades. A blank is unavailable, never zero. The tape column identifies a known defect, a failed quality check or a pass on the stricter checks. Every reported day includes the entire readable recording, including time after 15:30.',
       table(['Date','Tape','Current pair','Summit','All five','vs pair','vs Summit'],[
         [v['day'],'Defect'if v['knownDefect']=='True'else 'Pass'if v['whole']=='True'else 'Check',
          *[cash(v[k+'_profit'])+' · '+v[k+'_wins']+'/'+v[k+'_losses']+'/'+v[k+'_trades'] if v[k+'_profit'] else '—' for k in (PAIR,SUMMIT,'combined')],cash(v['combined_deltaPair']),cash(v['combined_deltaSummit'])]for v in day]),
       '### Each change separately',
       'Net ₹ followed by closed trades. All five use the original pair. The last column alone also allows Leader under the specified conditions.',
       table(['Date','A · Premise','B · Room','C · Regime','D · Slot','E · State','All five + Leader'],[[v['day'],*[cash(v[k+'_profit'])+' · '+v[k+'_trades'] if v[k+'_profit'] else '—'for k in (*PRIMARY[2:-1],'combined_plus')]]for v in day]),
       '## Why the profit changed',
       'Compare by source, contract and entry timestamp. A missing order is attributed to a veto only when its trigger matches a recorded rejection. Earlier sales are compared directly only at identical quantity, entry cost and buy fee. Previous results change the cash available for later lots, so the remaining differences have their own row.',
       table(['Combined vs pair','Orders','Helped','Hurt','Gains','Damage','Net change','Lost ≥20%','New ≥20%'],[[x['kind'],x['count'],x['helped'],x['hurt'],cash(x['help']),cash(x['cost']),cash(x['net']),x['lost20'],x['gained20']]for x in rows('effects')if x['account']=='combined']),
       table(['Account','Removed losers','Missed winners','New winners / losers','Earlier, same size','Help / hurt','Win to loss','Saved ₹','Cost ₹'],
         [[names[k],r['avoidedLosers'],r['skippedWinners'],r['newWinners']+' / '+r['newLosses'],r['sameExposureEarlier'],r['earlierImproved']+' / '+r['earlierHurt'],r['earlierWinToLoss'],cash(r['earlierSavedNet']),cash(r['earlierCostNet'])]for k in PRIMARY[2:]for r in [b[k]]]),
       '### Largest differences on individual orders',
       'A missing amount means the account did not take the trade. A later lot change and an exit change can appear on the same order.',
       table(['Date','Time','Source','Contract','Regime','Difference type','Pair','All five','Δ ₹'],[
         [x['day'],x['start'],x['book'],' '.join(x['key'].split('|')[-2:]),x['regime'],x['kind'],cash(x['pair_net']),cash(x['policy_net']),cash(x['delta'])] for x in sorted((x for x in rows('order_changes')if x['account']=='combined'and x['balanced']=='True'),key=lambda r:-abs(float(r['delta'])))[:15]]),
       '### What the entry and slot experiments actually observed']
    seen=[r for r in rows('model_coverage')if r['account']=='combined'and r['day']in good]
    activity=[r for r in rows('activity')if r['day']in good]
    slot=[r for r in rows('slots')if r['account']==PAIR and r['day']in good]
    def cnt(name):return sum(int(x[name])for x in seen)
    f=[x for x in slot if x['firstPair_rivalNet']]
    t+=[f"The combined model checked {cnt('eligibleChecks')} entries, with {cnt('estimable')} measurable headroom estimates and {cnt('rejected')} actual refusals. Its history-based price scenarios are conditional estimates, not probabilities. D found {sum(int(x['ties'])for x in activity)} simultaneous ranked pair signals. Of {len(slot)} pair positions, {len(f)} had a priced competing pair signal while occupied or pending. In {sum(float(x['firstPair_rivalMinusHeld'])>0 for x in f)} of these, the first priced rival would have earned more. That information was unknown at entry. Rival trades can overlap and their profits are never added to the account.",
       '## Evidence and boundaries',
       f"Processed {sum(int(x['applied'])for x in cov):,} packets in {sum(int(x['parts'])for x in cov)} files with {sum(int(x['steps'])for x in cov):,} engine ticks, including the final stop ticks. The native pair matched its separate copy on every date. All {len(fills):,} closed records across the 17 tracked ledgers were checked for fees, prices, timing, whole lots and running balances. Many ledgers copy the same order. They do not represent independent opportunities.",
       'Source and account testing are different. The 171 original books feed the engine unchanged, with nine original accounts used as controls. The new accounts run outside the native voting and forecast inputs. A and E can sell earlier than the source under their evidence rules. B tests remaining net premium upside, C targets Opening Range in RANGE and EXHAUSTION, D ranks simultaneous alternatives. No new time blocks or risk sizing were applied.',
       'Only captured packets are knowable. Best-quote fills, missed ticks, queue position, market impact and broker invoices cannot be proved by these files. Dated application costs use ₹20 per order slice plus the configured turnover terms, taxes and rounding. The order size limit used by the model is 3,510 units for the October dates and 1,755 from 2 November. No cash transfer between dates is modeled.',
       'The offline adapter suppresses dashboard observers, intermediate restart saves and repeated calculations. It keeps the full native source roster and 100 ms feed clock. Historical matching below only checks the overlapping part of earlier attempts. Repeating an order cannot establish live execution.',
       table(['Earlier closes','Checked','Different','Missing','Pending'],[[r.get('source',r.get('reference',r.get('label',str(list(r.values())[0])))),r['match'],r['changed'],r['missing'],r['pending']]for r in rows('prefix_summary')]),
       'The October and November zero-packet parts were checked explicitly. The first 16 sessions used the initial power-aware worker. All subsequent launches removed the battery gate at the user’s request. The entry, exit, account and speed adapter hashes stayed identical. Only the worker cancellation check differed between completed batches. Partial sessions saved during the outages were never added to the totals.',
       '### Excluded account results',
       table(['Date','Account','Reason'],[[r['day'],r['account'],r['reason']]for r in rows('errors')]),
       '### Supporting records',
       ' · '.join(link(k,title)for k,title in [('coverage','Tape integrity'),('prefix_fills','Earlier-run matches'),('gains_losses','Positive and negative totals'),('fills','Every close'),('comparison','All comparisons'),('order_changes','Trade differences'),('refusals','Refused entries'),('states','Exit observations'),('alternatives','Displaced trades'),('native_summary','171 original books')])]
    return '\n\n'.join(t)+'\n'
if __name__=='__main__':
    path=D/'208_ENGINE_REPLAY_AND_DAILY_RESULTS.md'
    body=generate();assert not path.exists()
    path.write_text(body,'utf8')
    print(path,len(body))

