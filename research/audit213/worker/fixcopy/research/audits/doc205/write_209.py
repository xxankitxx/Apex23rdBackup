"""Publish shadow-book analysis after full-date reconciliation, with all underlying decisions."""
import collections
from report205 import B, money
from shadow_report import rows,eligible
from write_208 import D, REF, table, cash, link

def generate():
    choices={t['book']:t for t in rows('shadow_choices')}
    native={t['book']:t for t in rows('native_summary') if t['sample']=='verified_ex_defect'}
    comp={(x['book'],x['rule'],x['sample']):x for x in rows('shadow_comparison')}
    context={(x['book'],x['sample']):x for x in rows('context_summary')}
    names=['conductor','trial_summit','trial_plan_pressure','trial_entry','conductor_y23','conductor_s17','conductor_p4','apex_edge','spot_orb45','spot_pb45','ts_c20_9y','noise_brk','fade20']
    labels=dict(trend_conflict='Opposing trend',failed_thrust='Reversed thrust',premium_refusal='Premium lag',spread_toll='Spread',unconfirmed_recovery='Weak recovery',failed_followthrough='Early sale')
    assert len(choices)==len(native)==171 and len(comp)==171*6*5
    good=[(name,x['selected'])for name,x in choices.items()if x['verdict']=='repeated improvement']
    assert len(good)==24
    assert not any(float(comp[k,r,'all']['net'])>0 and float(comp[k,r,'later']['net'])>0 for k,r in good)
    assert len(rows('shadow_daily'))==46494 and len(rows('native_daily'))==7866
    assert sum(int(r['orders'])for r in rows('shadow_checks'))==16555
    def num(d):return {k:float(v)if v and k not in ('book','rule','sample','dates')else v for k,v in d.items()}
    every=[]
    for (name,rule,s),x in comp.items():
        if s!='all':continue
        l=num(comp[name,rule,'later'])
        if eligible(num(comp[name,rule,'early']),22)and eligible(l,23) and l['exBest']>0 and float(comp[name,rule,'laterStrict']['delta']or 0)>0:
            every.append((name,rule,float(x['net']),l['net']))
    assert len(every)==37 and [(n,k)for n,k,x,y in every if x>0 and y>0]==[('fade20','unconfirmed_recovery')]
    lines=[
    '# 209 · How to improve the individual shadow and live books',
    f'[Search all 171 books]({REF}Books-207.html) · [46-date engine comparison](208_ENGINE_REPLAY_AND_DAILY_RESULTS.md) · [Selection rules](207_SHADOW_BOOK_PROTOCOL_27DEC.md) · [Every proposal, risk and test]({REF}tables/results_shadow_choices.csv)',
    '**The most valuable change is to distinguish the source opportunity from the account that bought it.** In isolation the 166 Spot Pullback orders lost ₹228,085.77 after repricing. Summit took 12 of its signals and earned ₹229,498.09 on them. It would be a mistake either to include every Spot Pullback trade or to discard that source on its standalone record. Selection, prior cash, competing claims on the slot and separate exits all differ.',
    'I originally tested the five changes around the pair and left the other books as controls. That did not test modifications to every shadow strategy. This follow-up measures six independent changes for each book on the fresh engine order stream, plus a separate prior-regime experiment. It also maps each book to a specific code proposal. The new proposals have not been deployed or independently rerun through the full engine.',
    '## What survived',
    'The first 22 non-defect dates ended on 20 November. The remaining 23 began on 23 November. A book could nominate only one of the six rules using its earlier dates. We required a net gain, fewer losses, no increase in red days, preservation of the number of 20% winners, positive extra-cost difference and changes on at least three dates. The later period additionally had to survive removal of the strongest improvement and show gains on the stricter recordings.',
    '- **24 books passed relatively.** Fourteen did so by avoiding a fully retraced futures thrust, six by checking for a price recovery and four by refusing an opposing trend. Those 24 have only 18 distinct sequences of later daily profit differences. Several accounts copied the same orders. Counting them as 24 independent confirmations would inflate confidence.',
    '- **None of those 24 ended positive both over its overall sample and over the later dates.** Loss reduction alone is insufficient. Of the remaining books, 50 nominations failed on the later dates, 96 never qualified and fade60x had no priced entries.',
    '- **A useful exploratory exception emerged after looking across all rules.** Of 1,026 book and rule combinations, 37 would have passed the relative checks without restricting each book to one nomination. Only fade20 with the weak-recovery check was also positive overall and later. The originally nominated fade20 rule was the opposing-trend check. It failed later. Choosing the other rule now uses hindsight.',
    '## The specific changes worth distinguishing',
    '### 1. Do not buy a fade before the counter-option recovers',
    'The fade20 source opposes a large 20-minute move. At the trigger compare futures and the intended premium at −60 s, −30 s and now. If both worsened in the first half-minute, require futures to turn in the trade direction and the current bid to be at least the offer seen 30 seconds ago. Keep the original decision when a required reading is absent. For puts, use declining futures as favorable. This is a refusal test at the trigger. It does not pretend a lower future offer was already available.',
    'Over 44 priced dates the original 28 closes lost ₹54,434.83. The proposed 10 closes made ₹3,602.16. Losses fell from 17 to 6 and red days fell by five. It preserved the one 20% winner but sacrificed seven other winners. The earlier modified account still lost ₹33,888.06. The later gain over baseline was ₹35,698.69 on six affected dates, with only five purchases remaining. The 24 December exit could not be priced. Test the first higher low and quote recovery in the original fade transition before treating this as a reliable improvement.',
    '### 2. Separate a failed breakout from a pullback',
    'For the four-source conductor_p4, a favorable futures move from −60 s to −30 s that was fully lost by the trigger identified trades worth questioning. It improved the same-order path by ₹101,612.94 over 44 priced dates. Trades fell from 301 to 277, losses from 145 to 129 and 20% winners stayed at 21. Its later net still lost ₹115,643.58. The identical test cost Summit ₹83,998.40 over its 45 dates. Apply the test to the initiating setup and preserve the competing order in the experiment so that its opportunity cost can be measured.',
    'For Leader (ts_c20_9y), refusing entries against a directional or breakout regime improved ₹48,880.06 overall but only ₹3,369.07 later. Removing the best later date makes the difference −₹11,198.82. Reversed thrust saved ₹40,835.39 overall on eight changed dates. It preserved the 20% count but still cost three wins. Neither observation establishes that all countertrend entries should disappear.',
    '### 3. Protect the large moves that paid for the losing trades',
    'In the full engine the 27 October 09:28:03 22,600 call made ₹19,289.92 for the pair. The premise exit sold at 09:33:00 for a ₹7,218.08 loss. On 23 November the 09:27:25 25,850 put was cut after 21 seconds for a ₹6,847 loss. The original exit made ₹17,413.07. These are matched entries at the same exposure. Earlier exits need better evidence of invalidation than an adverse premium path alone.',
    'The separate test waits for consecutive negative full-size liquidation marks and weakening futures, protects earlier observed profitable marks and requires a fresh executable bid. It still cost Summit ₹173,412.16 and added 12 losses. The better experiment for Plan + Pressure is to change only its loss reference to all-lot sale proceeds less entry cost and both fees. Keep the peer vote, confirmation and original source exits fixed. Reject it if the gain comes from one date or if more profitable entries become losing exits.',
    '### 4. Measure the opportunity that an account actually bought',
    'On the 45 comparable dates, Summit took 127 Leader orders for ₹659,837.85, 43 Pullback orders for ₹186,467.06, 35 Opening Range orders for ₹151,716.75, 12 Spot Pullbacks for ₹229,498.09 and 27 Noise Break orders for ₹7,178.53. These contributions reconcile to ₹1,234,698.28. Profit per copied order is conditional on selection, so it cannot be applied to rejected orders.',
    'Leader bought by Summit made ₹410,641.57 in DIRECTIONAL and ₹273,736.65 in WARMING, but lost ₹72,025.82 in UNCERTAIN. In COMPRESSION it lost ₹19,992.85 across 22 entries. The earlier 31-date snapshot suggested a much worse ₹120,665.33 loss. Pair Pullback earned ₹124,972.41 on 25 COMPRESSION trades. The final numbers argue against a blanket regime ban. A warming label also indicates that the classifier is not fully established.',
    '### 5. Fix the audit trail before assigning a cause to silence',
    'In apex/engine/paper.py, evaluate_orb stores the direction in orb_done at the signal. On 30 November the ordinary spot_orb45 call direction was consumed without a recorded purchase. Its r002 variation had 40 such direction records, r003 had six and r005 had one. Some variants intentionally reject a later condition. This evidence proves consumption without a fill, not the profit of an imaginary second attempt. Separate signal seen, confirmation passed, pending, bought, lapsed and rejected. Test a single rearm only after a true return inside the range and a fresh break. Preserve the original one-fill-per-side condition.',
    'There were 251 closed account records where the sign of the raw source result and the sign after execution and fees disagreed. The pair’s 29 October 10:58:29 Pullback read +₹812.50 gross but −₹779.56 net. In P4 on 18 November, the 11:33:22 Leader trade read +₹321.75 gross but −₹213.78 net. Some rules deliberately use the source outcome. To test whether this is costly, compare those specific retry decisions against an account-net loss flag and trace the replacement trade. The discrepancies alone do not prove a bug in an intentionally gross rule.',
    '## All six independent changes',
    'Values are changes in rupees after costs versus the same book’s repriced original path. A positive number improves the comparison. The table does not imply the ending account was profitable. Different books can have different priced dates. See the interactive view for each denominator.',
    table(['Book']+list(labels.values()),[[name]+[cash(comp[name,k,'all']['delta'])for k in labels]for name in names]),
    'An opposing trend means a DIRECTIONAL or BREAKOUT regime in the other direction at the trigger. A reversed thrust fully gives up a favorable first half-minute. Premium lag requires two favorable futures moves but no advance in either side of the premium quote. Spread refuses a spread of at least 1% of the offer. Weak recovery and early sale are described above. The full definitions are in [the policy implementation](../research/audits/doc205/shadow_policies.py).',
    '### All 24 relative improvements',
    'The earlier and later differences compare the nominated fixed rule against that same book. Negative loss changes mean fewer losses. Net columns report the actual sign of the modified result. Missing dates do not receive a zero.',
    table(['Book','Nominated rule','Days','Earlier Δ','Later Δ','Later losses Δ','Later net','Overall net'],
       [[n,labels[k],x['days'],cash(e['delta']),cash(l['delta']),l['lossChange'],cash(l['net']),cash(x['net'])]for n,k in sorted(good) for x,e,l in [(comp[n,k,'all'],comp[n,k,'early'],comp[n,k,'later'])]]),
    '## Does a book learn which regimes to avoid?',
    'The seventh test asks whether repeated losses in the same source and trigger regime justify requiring extra confirmation. It uses only earlier daily observations from an unchanged reference. A single large loser cannot trigger it. The exact conditions were set after seeing interim results. It was not eligible for the six-rule selection.',
    table(['Account','Priced dates','Net change','Losses Δ','Red days Δ','Later change','Stricter change'],[[k,z['days'],cash(z['delta']),z['lossChange'],z['redChange'],cash(context[k,'later']['delta']),cash(context[k,'strict']['delta'])]for k in names+['conductor_pp','spot_orb45_r003']for z in [context[k,'all']]]),
    'This check added ₹7,987.29 for the pair with no later gain. It cost Summit ₹19,903.57. The PP account gained ₹19,599.70, but its gain disappears without the best affected day. The ₹10,351.79 gain for spot_orb45_r003 was entirely one skipped 10 December RANGE trade. None of those outcomes supports turning this into a universal rule.',
    '## What exactly was measured',
    'All 7,866 native book-days were inspected, containing 74,203 closes. All 414 control account-days reconciled, with zero unmatched copied source entries. The 127 signal books keep a gross record, whereas the 44 account books model execution and fees. They must not be ranked by mixing the two. Five native account-days had an unpriced fill. The separate fixed-order pricing test retained 7,749 book-days including the defective date for diagnostics. It excluded 117 book-days, comprising 97 unpriced or unresolved sales, 12 missing or stale exits, three missing or stale buys and the five unpriced native fills. See the exact exclusion ledger below.',
    'For every retained path, the handling of signals and original exits stays fixed unless a tested rule declines a trade or sells earlier. Quantity and subsequent cash are recalculated, using a ₹100,000 reset per date, maximum affordable whole lots, fresh five-level quotes when available, best-quote fallback and dated charges. There are 46,494 comparisons across six rules before removing 19 October. The regime-history test has 7,617 book-days. Each book is a separate hypothetical account. Never sum these profits or counts as if they were one portfolio.',
    'The independent baseline matched 16,515 of 16,555 native account closes on quantity, prices and net. Of the 40 differences, 38 were sale prices and two were quantities after a changed cash path. Four additional orders used different basis labels but matched in money. The pair and Summit each differed by −₹12.97 over matched dates. On 27 November the engine used ₹198.95 at the bid for a 520-unit order. The reconstructed depth averaged ₹198.925. Rebuilding displayed depth does not recreate every internal guard or snapshot. The engine ledger is authoritative for the main comparison. The additional tests always measure their own internally consistent baseline.',
    '### Evidence for reviewers',
    ' · '.join(link(k,label)for k,label in [('native_summary','Native totals'),('native_regime','Recorded regimes'),('native_adoptions','Which source was actually bought'),('shadow_coverage','Repriced days'),('shadow_comparison','Every rule'),('shadow_choices','All 171 decisions and proposed changes'),('shadow_orders','Every changed order'),('shadow_regimes','Repriced regimes'),('shadow_exclusions','All exclusions'),('shadow_differences','Price differences'),('context_checks','Historical decisions'),('context_orb','ORB attempts'),('context_loss_sign','Gross versus net')]),
    '## Code-level handover for every book',
    'These are proposals for full-engine testing. Their outcome is unknown unless separately identified in the measured tables. No capital, time-window, live deployment or routing change has been applied.']
    for name in sorted(choices):
        x=choices[name];role='Account' if native[name]['basis']=='account_after_fees' else 'Signal book'
        lines.extend([f"### {name} · {x['family']}",f"{role} · {x['verdict']} · {x['code']}",x['mechanic'],f"**Proposed test**  \n{x['change']}",f"**Risk and rejection condition**  \n{x['risk']} {x['check']}"])
    return '\n\n'.join(lines)+'\n'
if __name__=='__main__':
    path=D/'209_SHADOW_BOOK_FINDINGS.md';assert not path.exists()
    body=generate();path.write_text(body,'utf8')
    print(path,len(body))

