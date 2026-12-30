# 30 December 2026 · How the paper books traded

**NIFTY | IST | After the regular session, during the closing auction**  
Shadow24 was read at 15:39:03, the original books at 15:39:05 and the eight observers at 15:39:08. All were flat. A second pass through 15:43:43 confirmed unchanged trade counts and flat positions. The comparisons below use recorded paper sales and modeled charges. Each account has its own all-in cash path. Many books bought the same contract at the same instant. Adding the accounts would give a fictitious portfolio.

[Live account, display and system observations](LIVE_WATCH_30DEC_2026.md) · [24 comparisons](#all-24-pairs) · [Givebacks](#where-a-profitable-mark-became-a-loss) · [Eight observers](#eight-observer-accounts) · [All original books](#original-book-coverage)

## The decision this day supports

1. **The strongest result came from avoiding a reversal immediately before entry.** Of 23 usable comparisons, 18 improved, three deteriorated and two tied. Ten of the improvements repeated exactly the same pair of execution histories. Collapsing identical histories on both sides leaves **eight better, three worse, two tied**, including one inactive pair. Even these 13 share signals. Five modified histories finished positive, up from two. This is one session of evidence.
2. **The improvement was much narrower than the raw count suggests.** Across the 13 representative pairs, losses fell from 155/272 (57.0%) to 141/257 (54.9%). Winners also fell from 117 to 116. Losses that had shown positive full-size bids fell from 104 to 89. Losses with no observed positive full-size bid **rose from 51 to 52**. The second problem still needs work.
3. **Exit protection has a cost.** The same 25,200 put produced −₹1,272.70 in the protective observer and +₹12,000.76 in each of two longer-held observers. In the other direction, one fully depth-priced 25,150 call in Shadow24 went from an indicative +₹7,865.81 to a booked −₹9,498.03. Studying both paths matters more than counting how often a premature sale would have looked good.
4. **The rankings depend heavily on fill quality and a few trades.** Among the 13 modified histories, 227 of 257 trades used a top-of-book estimate on at least one leg. The most profitable S/R observer would show −₹337.99 if its single biggest win were subtracted while all other outcomes were held fixed. Neither an execution guarantee nor repeatability follows from today's ranking.

## Nine paper cash journals

The lead is `conductor`. Each journal includes realized sales only. Fees are already deducted from net. Touch counts a trade once when either leg used the best price without a verified full-quantity sweep.

| Journal | Trades | W | L | Fees ₹ | Net ₹ | Touch |
| --- | --- | --- | --- | --- | --- | --- |
| `conductor` | 5 | 3 | 2 | 1,342.95 | +3,220.05 | 5 |
| `conductor_y23` | 7 | 5 | 2 | 1,917.64 | −484.39 | 7 |
| `conductor_pf` | 5 | 3 | 2 | 1,262.64 | −10,200.14 | 4 |
| `conductor_p4` | 7 | 3 | 4 | 1,860.37 | −4,177.62 | 6 |
| `conductor_pp` | 5 | 3 | 2 | 1,408.07 | +8,738.43 | 4 |
| `conductor_pl` | 5 | 3 | 2 | 1,342.95 | +3,220.05 | 5 |
| `trial_summit` | 7 | 5 | 2 | 1,917.64 | −484.39 | 7 |
| `trial_plan_pressure` | 7 | 5 | 2 | 1,917.64 | −484.39 | 7 |
| `trial_entry` | 7 | 5 | 2 | 1,917.64 | −484.39 | 7 |

The lead booked +₹3,220.05 despite two stops totaling −₹20,464.16. The three trial journals and `conductor_y23` show the same seven sale times and net amounts.

### The same five entries produced three very different results

`conductor`, `conductor_pf` and `conductor_pp` all had three wins and two losses. Their five exact entry timestamps, contracts and purchase fills matched. The table separates the booked differences from the effect of having more or less cash available later. Lots are lead / PF / PP. Differences are relative to the lead.

| Entry IST | Option | Lots | Lead net ₹ | PF Δ ₹ | PP Δ ₹ | What changed |
| --- | --- | --- | --- | --- | --- | --- |
| 10:03:15 | 25,450 CE | 8 / 8 / 8 | −9,866.53 | 0.00 | 0.00 | Same stop at 10:25:54 |
| 11:09:11 | 25,400 PE | 7 / 7 / 7 | +5,482.29 | 0.00 | +6,669.17 | PP sold at 11:39:12 near ₹205.74 on its holding limit. Lead and PF locked at 11:41:39 at ₹191.05 |
| 11:48:06 | 25,400 PE | 8 / 8 / 8 | +18,077.22 | −16,452.35 | 0.00 | PF's +3% floor after +10% sold at 12:03:54 at ₹183.95. Lead and PP reached ₹215.65 at 12:10:27 |
| 14:00:45 | 25,150 PE | 9 / 8 / 10 | −10,597.63 | +1,172.27 | −1,172.27 | Exact same sale at ₹159.00. Different cash after previous trades changed all-in quantity |
| 14:18:15 | 25,100 CE | 8 / 7 / 9 | +124.70 | +1,859.89 | +21.48 | PF's floor sold at 14:39:48 near ₹181.19. Lead and PP sold at 14:48:15 at ₹177.05 |
| **Day** | | | **+3,220.05** | **−13,420.19** | **+5,518.38** | PF booked −₹10,200.14 and PP booked +₹8,738.43 |

PF's floor helped on the last call. On the preceding midday runner its cost was almost nine times that late benefit. The 14:00:45 loss difference is entirely explained by lots and charges. It should receive no credit as a better exit. A holding limit also helped PP on one trade and surrendered much of the final call's marked gain. These are two-sided tests for any proposed protection rule.

## All 24 pairs

The original here is the matched Shadow24 account with the source rule. Its counterpart has one additional entry check. Both start with ₹100,000. The original book panel also reports return percentages, which use a different denominator. The lead itself is separate from these 24 comparisons.

- Each arrow reads **original → modified**. Δ is modified net less original net. V/U counts vetoes and unknown evaluations on the modified path. Only a veto blocks the entry check. An allowed or unknown evaluation can still fail another condition.
- **G** counts closed losses with a strictly positive, earlier, full-quantity bid mark after costs. **B** is the subset with a mark of at least ₹1,000, a descriptive cut equal to 1% of starting cash. It does not change an exit. **Touch** counts trades with at least one best-price estimate.
- **F** checks failed thrust. **T** checks trend conflict. **R** checks unconfirmed recovery. All 751 closed trades are for the 5 January 2027 expiry. All 48 accounts were flat with no pending order.

| Pair | Rule | Original ₹ | Modified ₹ | Δ ₹ | Trades | Losses | G | B | Touch | V/U |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `conductor_alt` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_f2` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_f6` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 4/2 |
| `conductor_f8` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_fd` | F | +5,930.36 | +23,236.82 | +17,306.46 | 10 → 8 | 5 → 2 | 5 → 2 | 5 → 2 | 6 → 7 | 4/1 |
| `conductor_g3` | F | −8,400.99 | +16,430.11 | +24,831.10 | 6 → 5 | 4 → 1 | 4 → 1 | 4 → 1 | 5 → 5 | 3/0 |
| `conductor_m` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_p4` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_rt` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_ts` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_wp60` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `conductor_xs` | F | −4,177.62 | +22,699.07 | +26,876.69 | 7 → 6 | 4 → 1 | 4 → 1 | 4 → 1 | 6 → 6 | 3/0 |
| `n01_absorb` | F | 0.00 | 0.00 | 0.00 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0/0 |
| `spot_dc12_t12_first` | F | −27,276.64 | −27,276.64 | 0.00 | 52 → 52 | 33 → 33 | 22 → 22 | 16 → 16 | 44 → 44 | 0/6 |
| `conductor_four` | T | −4,177.62 | +6,420.01 | +10,597.63 | 7 → 6 | 4 → 3 | 4 → 3 | 4 → 3 | 6 → 5 | 2/0 |
| `conductor_rg` | T | −4,177.62 | +6,420.01 | +10,597.63 | 7 → 6 | 4 → 3 | 4 → 3 | 4 → 3 | 6 → 5 | 2/0 |
| `conductor_sl` | T | −3,446.94 | +7,150.69 | +10,597.63 | 6 → 5 | 3 → 2 | 3 → 2 | 3 → 2 | 6 → 5 | 2/0 |
| `n01_ctl_flow` | T | −25,270.79 | −27,135.85 | −1,865.06 | 22 → 22 | 14 → 15 | 9 → 10 | 5 → 6 | 18 → 17 | 1/0 |
| `conductor_fo` | R | −8,204.53 | −3,230.06 | +4,974.47 | 5 → 3 | 2 → 1 | 2 → 1 | 2 → 1 | 3 → 2 | 2/1 |
| `fade60` | R | −10,862.93 | −4,199.09 | +6,663.84 | 3 → 2 | 2 → 1 | 2 → 1 | 2 → 1 | 1 → 1 | 1/0 |
| `n06_ctl_breadth` | R | −23,050.96 | −12,685.66 | +10,365.30 | 82 → 82 | 41 → 40 | 20 → 19 | 12 → 12 | 75 → 75 | 2/10 |
| `p02_clock` | R | −44,481.25 | −56,691.96 | Withheld | 47 → 45 | 29 → 31 | 20 → 20 | 10 → 9 | 45 → 43 | 8/6 |
| `p05_adaptive` | R | +11,692.94 | −9,946.38 | −21,639.32 | 45 → 40 | 21 → 20 | 18 → 15 | 13 → 11 | 44 → 39 | 12/5 |
| `spot_dc12_t12_1130` | R | −35,468.51 | −38,547.38 | −3,078.87 | 27 → 26 | 22 → 22 | 11 → 12 | 4 → 5 | 22 → 21 | 2/2 |

**Why one change is withheld.** At 14:25:18 the exit forecast contained no scored contract for the 25,100 call held in modified `p02_clock`. Its original was flat. The worker reports a comparison-wide healthy flag but separately records this missing check. Both sale ledgers are shown to allow reconciliation. Their difference and the outcome of the pair are excluded from every comparative conclusion.

### How much duplication matters

| Population | Closed | Losses | G | B | Touch | G with both legs swept |
| --- | --- | --- | --- | --- | --- | --- |
| All 24, inventory only | 389 → 362 | 224 → 184 | 164 → 121 | 124 → 82 | 341 → 329 | 26 → 13 |
| 23 comparable | 342 → 317 | 195 → 153 | 144 → 101 | 114 → 73 | 296 → 286 | 25 → 12 |
| 13 distinct paired histories | 272 → 257 | 155 → 141 | 104 → 89 | 74 → 61 | 236 → 227 | 15 → 11 |

The ten identical paired histories were `conductor_alt`, `conductor_f2`, `conductor_f6`, `conductor_f8`, `conductor_m`, `conductor_p4`, `conductor_rt`, `conductor_ts`, `conductor_wp60` and `conductor_xs`. A further two were `conductor_four` and `conductor_rg`. Equality requires ordered contract, entry and exit timestamps, source, quantity, both fills and net to agree on **both** sides. Decisions can differ even if the executions coincide. The 13 groups still include overlapping trades, for example the same 12:43 call across several groups.

Across all 24, 198 original buys and 287 original sales used touch estimates. Modified accounts used them on 192 buys and 265 sales. The worker's touch counter counts legs. Only 48 original and 33 modified trades had sweeps on both legs. In the 13 representative histories, 22 → 18 losses had sweeps on both legs and 13 → 9 of those showed a prior mark of ₹1,000 or more. The smaller sample still shows meaningful reversals.

**Where to investigate entries first.** All 52 modified losses without an observed positive full-size bid came from five representative books. There were 21 in `n06_ctl_breadth`, 11 in `spot_dc12_t12_first`, 10 in `spot_dc12_t12_1130`, five in `p05_adaptive` and five in `n01_ctl_flow`. Of the 52, 45 relied on a touch estimate on at least one leg and seven were swept both ways. The conductor histories had a different failure pattern. Every recorded losing trade in those representative histories showed a positive bid at some point. How long that opportunity lasted remains unknown.

## What the three checks actually changed

The [frozen rules](../research/audits/doc210/rules.py) use observations at 60 seconds before, 30 seconds before and at the trigger. For direction, rising futures favor calls and falling futures favor puts.

| Check | Allow | Veto | Unknown | Better / worse / tied among 23 | Better / worse / tied among 13 |
| --- | --- | --- | --- | --- | --- |
| F · The first 30 seconds favored the trade but futures gave the whole move back | 162 | 38 | 9 | 12 / 0 / 2 | 3 / 0 / 2 |
| T · DIRECTIONAL or BREAKOUT points against the option | 46 | 7 | 0 | 3 / 1 / 0 | 2 / 1 / 0 |
| R · Both futures and bid weakened at −30 s. Recovery requires favorable movement since then and the trigger bid at least equal to the −30 s ask | 174 | 27 | 24 | 3 / 2 / 0 | 3 / 2 / 0 |

The 487 decisions include `p02_clock`. Counts were 382 allow, 72 veto, 33 unknown. A veto can alter what is held, which later entries are possible and the cash available. A veto count is a poor proxy for losing trades avoided.

### Separating trades lost, trades gained and later cash effects

Match by exact contract, source and entry timestamp within each pair. Old only and new only show counts with winners in parentheses. Both Δ measures the difference on entries shared by the two accounts. Exit changed counts shared entries whose sale timestamp changed. Every row satisfies **Δ = new-only net − old-only net + both Δ**. Fees appear independently for inspection and are already included in the net columns.

| Representative | Fees ₹ | Old only (W) | Net ₹ | New only (W) | Net ₹ | Both | Both Δ ₹ | Exit changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `conductor_alt` | 1,860.37 → 1,766.93 | 3 (0) | −22,425.91 | 2 (2) | +3,701.59 | 4 | +749.19 | 0 |
| `conductor_fd` | 2,948.64 → 2,473.93 | 4 (1) | −17,353.78 | 2 (2) | +3,701.59 | 6 | −3,748.91 | 1 |
| `conductor_fo` | 1,272.28 → 773.06 | 2 (1) | −4,974.47 | 0 (0) | 0.00 | 3 | 0.00 | 0 |
| `conductor_four` | 1,860.37 → 1,587.99 | 1 (0) | −10,597.63 | 0 (0) | 0.00 | 6 | 0.00 | 0 |
| `conductor_g3` | 1,556.49 → 1,487.14 | 3 (0) | −21,166.99 | 2 (2) | +3,701.59 | 3 | −37.48 | 0 |
| `conductor_sl` | 1,587.94 → 1,315.56 | 1 (0) | −10,597.63 | 0 (0) | 0.00 | 5 | 0.00 | 0 |
| `fade60` | 722.93 → 520.09 | 1 (0) | −6,050.73 | 0 (0) | 0.00 | 2 | +613.11 | 0 |
| `n01_absorb` | 0.00 → 0.00 | 0 (0) | 0.00 | 0 (0) | 0.00 | 0 | 0.00 | 0 |
| `n01_ctl_flow` | 5,267.04 → 5,185.35 | 1 (1) | +1,551.54 | 1 (0) | −1,126.68 | 21 | +813.16 | 0 |
| `n06_ctl_breadth` | 18,861.71 → 19,439.16 | 2 (1) | −1,751.68 | 2 (2) | +8,331.44 | 80 | +282.18 | 0 |
| `p05_adaptive` | 12,717.81 → 9,855.38 | 12 (7) | +2,784.23 | 7 (3) | −15,848.11 | 33 | −3,006.98 | 0 |
| `spot_dc12_t12_1130` | 6,072.26 → 5,706.13 | 2 (1) | +840.58 | 1 (0) | −2,139.21 | 25 | −99.08 | 0 |
| `spot_dc12_t12_first` | 11,374.39 → 11,374.39 | 0 (0) | 0.00 | 0 (0) | 0.00 | 52 | 0.00 | 0 |

- **F worked on three distinct conductor paths.** In `conductor_alt`, futures went 25,630 → 25,635 → 25,626 before the 10:03:15 call, 25,234 → 25,229 → 25,234.5 before the 14:00:45 put and 25,256.1 → 25,258 → 25,251.1 before the 14:16:50 call signal. The original positions lost ₹11,097.60, ₹10,597.63 and ₹730.68. Modified-only entries at 10:14:13 (25,550 put) and 14:18:15 (25,100 call) earned ₹3,533.92 and ₹167.67. Shared entries added ₹749.19 of difference overall, even though the common 10:45 call loss grew from ₹9,239.79 to ₹11,542.82. In contrast, F had no veto in 52 trades for `spot_dc12_t12_first` and left its ₹27,276.64 loss intact.
- **T removed one costly put in the conductors.** Two vetoes in `conductor_four` produced one fewer filled trade, worth ₹10,597.63. In `n01_ctl_flow` the 11:19:34 signal faced an opposing DIRECTIONAL regime. The 25,250 call earned ₹1,551.54 in the original. A later entry in the same contract at 11:20:44 lost ₹1,126.68. A delayed entry can be worse.
- **R helped breadth but missed a profitable path elsewhere.** At 13:11:19 in `n06_ctl_breadth`, futures moved 25,293.1 → 25,291.1 → 25,291.0. The option bid moved 173.65 → 172.10 → 172.60, enough to clear the earlier 172.55 ask. Futures still failed the recovery test. The original 25,150 call lost ₹3,785.80. The modified 25,250 put at 13:11:27 earned ₹4,988.97. Both trades involved touch estimates. Even after this improvement, the book lost ₹12,685.66.
- **Fewer losses can conceal serious damage.** R reduced `p05_adaptive` from 21 to 20 losses and saved ₹2,862.43 in fees, yet changed +₹11,692.94 to −₹9,946.38. Seven of 12 missing original entries were winners, including the 11:35:08 put worth ₹5,241.67. The seven new trades together lost ₹15,848.11. A new 09:51:54 call lost ₹5,685.78 and its best full-size mark was already −₹9.20. This case warrants checking the replacement trade immediately after a rejection.

## Where a profitable mark became a loss

For Shadow24, use `observed_peaks.full_bid.indicative_net` after purchase and strictly before sale. The indicative amount is quantity × (depth-weighted sale price − entry fill), less the purchase and hypothetical sale charges. All 751 trades had such a mark within the holding interval and zero recorded invalid peak observations. A peak shows a quote seen at one instant. A reaction, order and fill at that instant are unproved. A sale can exceed an earlier peak. The last traded print and the price available for the full quantity answer different questions.

| Modified book and trade | Earlier full-size net | Sale net | Decline ₹ | Exit | Pricing |
| --- | --- | --- | --- | --- | --- |
| `conductor_fd` 12:43:00 · 25,150 CE | +₹7,865.81 at 12:57:02 | −₹9,498.03 at 13:06:43 | 17,363.84 | Forward trail | sweep / sweep |
| `p05_adaptive` 09:37:07 · 25,500 CE | +₹3,188.08 at 09:38:17 | −₹2,216.02 at 09:39:41 | 5,404.10 | Forecast gone | sweep / sweep |
| `conductor_four` 14:16:51 · 25,100 CE | +₹3,515.40 at 14:22:42 | −₹730.68 at 14:31:52 | 4,246.08 | Stall | sweep / sweep |
| `conductor_alt` 14:18:15 · 25,100 CE | +₹11,034.26 at 14:32:57 | +₹167.67 at 14:48:15 | 10,866.59 | Holding limit | touch / sweep |

The last row was a small win, excluded from G. Only 1.5% of its best observed net remained. In the first row, 715 units bought at about ₹182.82273 saw a full-size bid near ₹194.34545 and sold near ₹170.01364. The best print-based estimate of +₹8,225.87 overstated the depth-based peak by ₹360.06. Both original and modified `conductor_fd` entered and exited at the same times. The original also reversed, from +₹7,151.17 to −₹8,636.21. This is a shared exit exposure.

A runner worth preserving was the 11:48:06 25,400 put in modified `conductor_alt`. It reached its premium target at 12:10:27 for +₹18,077.22. Its preceding bid mark was +₹18,073.97. The previous 11:09:11 put peaked at +₹16,960.39 and banked ₹6,268.96 on a lock. Both had a touch sale. A blanket tighter stop needs a separate accounting of runners it truncates.

## Eight observer accounts

All eight were flat with no pending orders. The 52 sales and fees match the eight event journals. For each book, signals = skipped + closed at this cutoff. G and B here use the observer's own recorded net `peak`. These readings have their own sampling schedule and coverage warnings. A missing peak is left unclassified.

| Observer | Signals | Skipped | Closed | W | L | Fees ₹ | Net ₹ | G | B | No peak |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `srPaper` | 8 | 4 | 4 | 1 | 3 | 1,028.29 | −5,172.04 | 1 | 1 | 0 |
| `srPaperWeighted` | 15 | 10 | 5 | 3 | 2 | 1,375.64 | +5,865.36 | 1 | 0 | 0 |
| `srLevel` | 44 | 20 | 24 | 6 | 18 | 5,847.63 | +4,926.12 | 10 | 8 | 1 |
| `srAgree` | 57 | 42 | 15 | 4 | 11 | 4,267.26 | +23,676.24 | 6 | 5 | 1 |
| `srTrap` | 2 | 1 | 1 | 0 | 1 | 270.00 | −5,691.00 | 1 | 1 | 0 |
| `labExpansion` | 126 | 125 | 1 | 1 | 0 | 284.24 | +12,000.76 | 0 | 0 | 0 |
| `labContinuation` | 126 | 125 | 1 | 1 | 0 | 284.24 | +12,000.76 | 0 | 0 | 0 |
| `labProtection` | 131 | 130 | 1 | 0 | 1 | 258.70 | −1,272.70 | 1 | 0 | 0 |

- **Raw versus coverage-weighted S/R.** Weighted outperformed raw by ₹11,037.40 and took one more trade. Its 09:32:31 call supplied ₹5,659.11 of the ₹5,865.36 net. The remaining recorded outcomes sum to ₹206.25. That arithmetic holds later quantities unchanged. With all-in compounding, a real omission would also change later exposure.
- **Level versus agreement.** Level booked 18 level-break exits in 24 trades. Its 15:02:02 call earned ₹15,873.31, leaving −₹10,947.19 across the other 23. Agreement skipped 30 signals on score disagreement, 10 on interruption or expiry and two on insufficient coverage. Eleven of its 15 sales were level breaks. Its 14:33:27 put made ₹24,014.23 at 15:00:09, more than the day's entire gain. Both books lacked a peak on the same 09:39:43–09:39:47 25,550 put that lost ₹1,900.16. Each missed peak could hide a reversal.
- **Trap.** Its only sale was the 10:08:11 25,500 call. The recorded peak was +₹5,866.52 at 10:11:39, with −₹5,691.00 booked at 10:15:53 on a break of the level. One trade cannot establish whether the rule is useful.
- **Three premium observers.** They bought 585 units of the 25,200 put at ₹153.90 at 12:42:54. Protection exited at 12:43:19 on a fading move after a peak of just ₹381.61. Expansion and continuation held to 13:12:56 and each earned ₹12,000.76. The observed difference was ₹13,273.46. These two wins came from a single market move and both longer holds carried coverage warnings.
- **Silence has several causes.** All three premium observers logged 37 skips apiece because the live account was occupied. Missing, stale or changed ladders accounted for 29, 29 and 33 skips respectively. Each had 18 median scenarios that failed costs. Level also recorded 18 interrupted or expired signals and two lacking a fresh full-size ask. Skipped signals can refer to the same opportunity across accounts. Profit on those skips is unknown.

### Limits on those readings

The observer snapshot recorded nine starts, three snapshot failures, 1,795 publication gaps and 118 age rejections. Seven books carried holding-period warnings. Only `labProtection` had an empty warning. A recorded peak is a lower bound on the best mark that a complete stream might have shown. The gap counters cannot establish exchange tick loss. The Shadow24 comparison separately reported a 5,240.3 ms maximum lag, six outages, 34 long steps and one torn observation. It reported zero gaps, dropped packets and packet errors on its own channel. Those counters cover different paths.

## Original book coverage

The variant stream identified 171 names including the lead. 159 traded and 12 were silent. Outside the lead there were **158 active rows, 121 books and 37 account rows, zero open positions and 1,556 closed trades**. All 1,556 had after-cost values. No row needed a gross-only fallback. The latest panel retains up to 12 trades per book. That omits 651 older sales across 27 rows. The day's incremental capture recovered those trades, with all 158 per-book counts matching the final snapshot.

- Gross positive trades numbered 767. After costs, **713 were positive and 843 were zero or negative**. Comparing rounded trade rows, at least 69 moved from strictly positive gross to strictly negative net. The differences in these two counts include shifts in both directions and rounding near zero.
- Net percentage sums were positive for 92 rows, negative for 65 and displayed as zero for `m2.0_s0.5_bookexit`. The published sums combine trade percentage points. They cannot be interpreted as compounded account gains.
- `ch_break` produced +110.7 percentage points in six trades, including one +75.8. `adv_expand` produced +79.0 in nine with one +69.0. `t28_fill` (+75.3 in 17, largest +12.2) and `conductor_nd` (+74.0 in 16, largest +10.4) depended less on a single trade. Compare their overlap before treating them as different ideas.
- `n06_ctl_breadth` went from +16.0 gross points to −22.5 after costs over 82 trades. `s03_recruit` returned −54.4 after 98 trades. `p02_clock` returned −61.3 in 47 trades. Original book panel data carry no comparable complete intratrade bid peak for the entire set. Giving the other books zero reversals would be misleading.
- The 12 silent names were `straddle_spike`, `n01_absorb`, `n01_release`, `spot_pb45_r002`, `gap3_s0.4_r002`, `thr_sis`, `thr_hw`, `fade60x`, `fade3x`, `rev_fbreak`, `mem_brk`, `itm_vw`. Zero closes and no open position establish inactivity. Those two fields alone cannot distinguish lack of a trigger, data gaps and downstream refusals.

## What to measure next

| Question | Evidence to collect on future live paper observations | Decision check |
| --- | --- | --- |
| Does a failed thrust identify bad timing? | At each trigger retain the three signed futures prices, full-size option bid, bid deterioration since the favorable reading, regime and first later eligible entry. Group repeated source signals before counting. | Report avoided losses, missing winners, replacement outcomes and cash effects separately by regime. Require improvement beyond the two recurring morning and afternoon signals. |
| Does the trade lack enough premium movement to cover costs? | Log the fresh full-size ask-to-bid round-trip cost and the premium move required to break even at the actual all-in quantity. Compare with the option's recent bid response per favorable futures point and current spread. | Track losses with no positive bid independently of reversals. A better exit alone cannot monetize a path that never offered a profitable bid. Separate stale quotes from poor price response. |
| When should a gain be protected? | At the first material net gain and each drawdown, retain how long the bid stayed profitable, futures follow-through, bid replenishment, spread, adverse stock-weight change and the next obtainable depth quote. | Compare exits only at observable later quotes. Charge both legs. Count runners impaired and compare against both the 12:43 reversal and the 12:42:54 early protective sale. Never credit the hindsight peak. |
| Why does a book go quiet or buy again after a veto? | Group evaluations by source, contract and trigger. Record rule result, data age, position conflicts, replacement entry, missed opportunity evidence and whether an interrupted observation resumed. | Separate uptime fixes from strategy changes. Measure the net of each sequence through the next close. Count an unavailable price as unknown. |

These are measurement priorities. The review changed no trading logic, all-in sizing, time window, routing, deployment or configuration. No replay or new feed request was used.

## Audit trail

**Independent cash check.** Recalculate quantity × (exit fill − entry fill) − logged fees, rounded to paise, on every sale. All 751 paired trades, 52 observer trades and 55 journal exits matched exactly. For the journals, quantity was recorded lots × 65 units. Some records represent the same market opportunity in different accounts.

1. For 30 December, read the active folder under `data/shadow24/2026-12-30/`. The ordered `trades.jsonl` and `decisions.jsonl` rows matched the session captures `paired_trades.jsonl` and `paired_decisions.jsonl`. Group by book and side. Check counts, wins, losses, fees, touch legs and net against `comparison.json`. Carry each recorded cash balance forward from ₹100,000 in paise. All 48 paths reconciled. This checks accounting consistency with the recorded fee model, without independent exchange execution or a broker statement.
2. In `data/evidence/*-2026-12-30.jsonl`, match every sold event to `observer_sales.jsonl`. Verify counts, fees, skips, latest ten sales and net cash change against `data/evidence/current.json`. In `data/paper/*_2026-12-30.jsonl`, compare sale time, contract, book, fills, fees and net against the session's `paper.jsonl` exits.
3. Reconcile `variants.jsonl` and `shadow_trades.jsonl` with `apex/static/live/shadow_books.json`. Each row has the expected number of priced trades, each retained trade appeared in the capture, and all net sums are consistent within the one-decimal display rounding allowance. The rolling files can change on subsequent sessions. Session captures are local monitoring outputs and may be temporary.
4. [Original shadow presentation](../apex/engine/indpanel.py#L366) sums unrounded per-trade percentages before display rounding. [After-cost calculation](../apex/engine/truefill.py#L43) uses net divided by (filled premium × quantity) for funded trades. Other trades use the recorded purchase ask and sale bid less both fees, divided by entry premium paid. These are different from the compounded cash paths in Shadow24.

<details>
<summary>All 158 original rows with trades, sorted by after-cost percentage sum</summary>

Gross Σ and Net Σ are sums of percentage points. W and ≤0 use unrounded net results. Best and worst are rounded single-trade net percentages. Account rows overlap with cash journals above.

| Book | Type | Closed | W | ≤0 | Gross Σ | Net Σ | Best net | Worst net |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ch_break` | book | 6 | 5 | 1 | +114.8 | +110.7 | +75.8 | -7.9 |
| `adv_expand` | book | 9 | 6 | 3 | +80.7 | +79.0 | +69.0 | -8.9 |
| `t28_fill` | book | 17 | 12 | 5 | +86.9 | +75.3 | +12.2 | -7.8 |
| `c20_8x` | book | 4 | 2 | 2 | +76.3 | +74.4 | +65.9 | -13.0 |
| `conductor_nd` | book | 16 | 12 | 4 | +85.5 | +74.0 | +10.4 | -7.8 |
| `edge_breakout` | book | 11 | 8 | 3 | +76.1 | +68.2 | +20.2 | -10.6 |
| `c20_9x_r004` | book | 2 | 2 | 0 | +65.6 | +65.6 | +59.0 | +6.6 |
| `c20_9t` | book | 3 | 2 | 1 | +60.6 | +59.0 | +59.0 | -7.4 |
| `c20_9x` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `c20_9e` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `c20_9h` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `c20_9y` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `fr_c20_9y` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `rx_c20_9y` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `tp_c20_9y` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `pgb_c20_9y` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `pm_c20_9y` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `lw_c20_9y` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `RAW` | book | 3 | 2 | 1 | +58.6 | +58.2 | +59.0 | -7.4 |
| `conductor_v1` | account | 3 | 2 | 1 | +58.6 | +58.1 | +59.0 | -7.4 |
| `t28_all` | book | 15 | 10 | 5 | +67.7 | +53.8 | +12.4 | -11.0 |
| `t28_d46_fill` | book | 15 | 10 | 5 | +65.2 | +51.5 | +12.4 | -11.0 |
| `t28_core_fill` | book | 15 | 10 | 5 | +62.8 | +48.8 | +12.4 | -11.0 |
| `spot_ft_prem10` | book | 20 | 13 | 7 | +50.2 | +46.1 | +10.7 | -12.6 |
| `conductor_f3` | account | 15 | 9 | 6 | +54.0 | +46.0 | +19.3 | -10.6 |
| `conductor_cy` | account | 7 | 3 | 4 | +35.7 | +33.6 | +59.0 | -10.6 |
| `fade_switch_r002` | book | 34 | 20 | 14 | +49.2 | +26.8 | +5.8 | -6.0 |
| `spot_pb45` | book | 4 | 1 | 3 | +21.0 | +20.1 | +52.1 | -13.8 |
| `spot_dual` | book | 4 | 1 | 3 | +21.0 | +20.1 | +52.1 | -13.8 |
| `spot_dual_rg` | book | 4 | 1 | 3 | +21.0 | +20.1 | +52.1 | -13.8 |
| `sq_expand` | book | 2 | 1 | 1 | +18.0 | +17.2 | +31.9 | -14.7 |
| `p05_adaptive` | book | 45 | 24 | 21 | +39.1 | +16.4 | +5.8 | -6.3 |
| `conductor_candidate` | account | 4 | 3 | 1 | +18.2 | +15.7 | +9.0 | -0.8 |
| `conductor_pp` | account | 5 | 3 | 2 | +16.7 | +13.6 | +19.3 | -10.6 |
| `c20_9v` | book | 4 | 3 | 1 | +12.5 | +12.2 | +9.0 | -7.4 |
| `conductor_fd` | account | 10 | 5 | 5 | +15.5 | +11.4 | +19.3 | -10.6 |
| `conductor_fl` | account | 8 | 4 | 4 | +13.7 | +10.0 | +19.3 | -10.6 |
| `c20_9x_r002` | book | 1 | 1 | 0 | +9.5 | +9.0 | +9.0 | +9.0 |
| `conductor_p1` | account | 13 | 6 | 7 | +13.4 | +8.1 | +19.3 | -10.6 |
| `spot_dc12_t12_r002` | book | 2 | 1 | 1 | +8.1 | +7.3 | +12.5 | -5.1 |
| `orbfade` | book | 1 | 1 | 0 | +6.4 | +6.9 | +6.9 | +6.9 |
| `spot_orb45` | book | 1 | 1 | 0 | +7.0 | +6.8 | +6.8 | +6.8 |
| `spot_orb45_r002` | book | 1 | 1 | 0 | +7.0 | +6.8 | +6.8 | +6.8 |
| `spot_orb45_r003` | book | 1 | 1 | 0 | +7.0 | +6.8 | +6.8 | +6.8 |
| `spot_orb45_r005` | book | 1 | 1 | 0 | +7.0 | +6.8 | +6.8 | +6.8 |
| `conductor_g4` | account | 1 | 1 | 0 | +6.5 | +6.7 | +6.7 | +6.7 |
| `n02_ctl_mr` | book | 73 | 38 | 35 | +35.1 | +5.8 | +4.9 | -4.7 |
| `conductor_pl` | account | 5 | 3 | 2 | +8.0 | +5.3 | +19.3 | -10.6 |
| `conductor_c9s` | account | 8 | 4 | 4 | +5.7 | +2.9 | +19.3 | -10.6 |
| `conductor_cxe` | account | 8 | 4 | 4 | +5.7 | +2.9 | +19.3 | -10.6 |
| `m2.0_s0.5_d20` | book | 2 | 2 | 0 | +2.5 | +2.5 | +2.4 | +0.1 |
| `conductor_s17` | account | 7 | 5 | 2 | +4.3 | +2.4 | +6.8 | -13.7 |
| `trial_summit` | book | 7 | 5 | 2 | +4.3 | +2.4 | +6.8 | -13.7 |
| `trial_plan_pressure` | book | 7 | 5 | 2 | +4.3 | +2.4 | +6.8 | -13.7 |
| `trial_entry` | book | 7 | 5 | 2 | +4.3 | +2.4 | +6.8 | -13.7 |
| `conductor_y23` | account | 7 | 5 | 2 | +4.3 | +2.4 | +6.8 | -13.7 |
| `s01_ctl_cash` | book | 6 | 4 | 2 | +4.0 | +2.3 | +3.5 | -3.1 |
| `fade20` | book | 2 | 2 | 0 | +3.4 | +2.3 | +1.2 | +1.1 |
| `conductor_av` | book | 7 | 4 | 3 | +4.0 | +1.4 | +19.3 | -10.6 |
| `conductor_alpha` | account | 7 | 4 | 3 | +4.0 | +1.4 | +19.3 | -10.6 |
| `t28_req` | book | 3 | 1 | 2 | +2.7 | +1.3 | +12.2 | -10.5 |
| `t28_cheap` | book | 3 | 1 | 2 | +2.7 | +1.3 | +12.2 | -10.5 |
| `conductor_sl` | account | 6 | 3 | 3 | +3.2 | +1.3 | +19.3 | -10.6 |
| `m1.5_s0.4` | book | 2 | 2 | 0 | -0.0 | +0.9 | +0.5 | +0.4 |
| `m2.0_s0.4` | book | 2 | 2 | 0 | -0.0 | +0.9 | +0.5 | +0.4 |
| `m2.5_s0.4` | book | 2 | 2 | 0 | -0.0 | +0.9 | +0.5 | +0.4 |
| `m1.5_s0.4_r003` | book | 2 | 2 | 0 | -0.0 | +0.9 | +0.5 | +0.4 |
| `m1.5_s0.5` | book | 2 | 2 | 0 | -0.3 | +0.7 | +0.5 | +0.1 |
| `m2.0_s0.5` | book | 2 | 2 | 0 | -0.3 | +0.7 | +0.5 | +0.1 |
| `m2.5_s0.5` | book | 2 | 2 | 0 | -0.3 | +0.7 | +0.5 | +0.1 |
| `m2.0_s0.5_ivinterp` | book | 2 | 2 | 0 | -0.3 | +0.7 | +0.5 | +0.1 |
| `m2.0_s0.5_novol` | book | 2 | 2 | 0 | +0.2 | +0.7 | +0.5 | +0.2 |
| `m2.0_s0.5_trend` | book | 2 | 2 | 0 | -0.3 | +0.7 | +0.5 | +0.1 |
| `m1.5_s0.4_r002` | book | 1 | 1 | 0 | -0.9 | +0.5 | +0.5 | +0.5 |
| `conductor_wp60` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_d1` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_xs` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_rt` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_m` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_f1` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_f2` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_f5` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_f6` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_ts` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_alt` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_f7` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_f8` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_rg` | book | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_four` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `conductor_p4` | account | 7 | 3 | 4 | +3.3 | +0.5 | +19.3 | -10.6 |
| `gap3_s0.4` | book | 1 | 1 | 0 | +0.3 | +0.4 | +0.4 | +0.4 |
| `gap3_s0.4_r003` | book | 1 | 1 | 0 | +0.3 | +0.4 | +0.4 | +0.4 |
| `m2.0_s0.5_bookexit` | book | 2 | 1 | 1 | +0.3 | +0.0 | +1.0 | -1.0 |
| `conductor_f4` | account | 11 | 5 | 6 | +4.0 | -0.3 | +19.3 | -10.6 |
| `m2.0_s0.5_tvfast` | book | 2 | 1 | 1 | -0.4 | -1.0 | +2.3 | -3.4 |
| `n06_lead` | book | 3 | 1 | 2 | -0.8 | -1.2 | +5.1 | -5.2 |
| `apex_edge` | book | 4 | 2 | 2 | +1.0 | -1.4 | +19.3 | -10.5 |
| `edge_bracket_only` | book | 4 | 2 | 2 | +1.0 | -1.4 | +19.3 | -10.5 |
| `gap5_s0.4` | book | 1 | 0 | 1 | -0.6 | -1.6 | -1.6 | -1.6 |
| `fade_switch` | book | 40 | 20 | 20 | +22.2 | -2.0 | +5.8 | -6.2 |
| `random_entry` | book | 5 | 2 | 3 | +0.2 | -2.1 | +6.9 | -5.2 |
| `conductor_g1` | account | 4 | 1 | 3 | +0.2 | -2.3 | +19.3 | -10.6 |
| `m1.5_s0.6` | book | 2 | 1 | 1 | -3.6 | -2.6 | +0.5 | -3.1 |
| `m2.0_s0.6` | book | 2 | 1 | 1 | -3.6 | -2.6 | +0.5 | -3.1 |
| `m2.5_s0.6` | book | 2 | 1 | 1 | -3.6 | -2.6 | +0.5 | -3.1 |
| `t28_fwd` | book | 4 | 2 | 2 | -1.5 | -3.7 | +8.5 | -10.8 |
| `ec_noise_brk` | book | 2 | 1 | 1 | -4.0 | -3.9 | +6.7 | -10.6 |
| `noise_brk` | book | 2 | 1 | 1 | -4.0 | -3.9 | +6.7 | -10.6 |
| `c20_9s` | book | 4 | 2 | 2 | -5.3 | -5.3 | +9.0 | -13.5 |
| `conductor_g3` | account | 6 | 2 | 4 | -3.7 | -6.2 | +19.3 | -10.6 |
| `t28_mh15` | book | 5 | 1 | 4 | -4.5 | -6.6 | +12.2 | -10.3 |
| `futures_only` | book | 8 | 3 | 5 | -6.1 | -7.4 | +6.7 | -4.7 |
| `p02_top1` | book | 13 | 5 | 8 | -1.8 | -7.4 | +6.6 | -6.0 |
| `conductor_fo` | account | 5 | 3 | 2 | -6.5 | -8.8 | +4.9 | -8.8 |
| `s01_ctl_sfut` | book | 6 | 1 | 5 | -5.3 | -9.1 | +3.5 | -5.5 |
| `conductor_pf` | account | 5 | 3 | 2 | -8.2 | -9.9 | +6.8 | -10.6 |
| `st15_c20_9y` | book | 3 | 1 | 2 | -9.1 | -10.9 | +3.4 | -13.5 |
| `ts_c20_9y` | book | 3 | 1 | 2 | -9.1 | -10.9 | +3.4 | -13.5 |
| `fade60` | book | 3 | 1 | 2 | -9.9 | -11.0 | +4.9 | -8.8 |
| `conductor_g2` | account | 5 | 1 | 4 | -10.3 | -12.9 | +19.3 | -10.6 |
| `summit_turn` | book | 4 | 1 | 3 | -11.0 | -12.9 | +19.8 | -11.7 |
| `s01_transmit` | book | 13 | 6 | 7 | -7.2 | -13.9 | +4.6 | -5.8 |
| `n02_relax` | book | 30 | 14 | 16 | -1.2 | -14.0 | +3.5 | -3.8 |
| `t28_dur20` | book | 4 | 1 | 3 | -13.7 | -15.0 | +12.2 | -10.5 |
| `t28_ivfall` | book | 4 | 1 | 3 | -13.7 | -15.0 | +12.2 | -10.5 |
| `edge_gate_trail` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `lvl_trail` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `lvl_trail_re` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `lvl_trail_rx` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `lvl_trail_rx_c10` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `lvl_trail_rx_be` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `lvl_trail_be` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_gap` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_ts` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_gap_ts` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_bidpile` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_st20` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_nohigh` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_cheapK` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `t28_tt8` | book | 5 | 1 | 4 | -13.5 | -15.4 | +12.2 | -10.5 |
| `fx_c20_9y` | book | 3 | 1 | 2 | -14.9 | -16.2 | +4.7 | -13.5 |
| `t28_core` | book | 4 | 1 | 3 | -13.8 | -17.2 | +12.4 | -11.1 |
| `t28_d46` | book | 5 | 1 | 4 | -13.5 | -17.5 | +12.4 | -11.1 |
| `n01_ctl_price` | book | 68 | 33 | 35 | +9.8 | -20.7 | +5.7 | -6.5 |
| `n01_ctl_price_ind` | book | 68 | 33 | 35 | +9.8 | -20.7 | +5.7 | -6.5 |
| `spot_dual_lvl` | book | 5 | 1 | 4 | -20.3 | -21.1 | +12.2 | -13.8 |
| `edge_gate_only` | book | 5 | 1 | 4 | -20.3 | -21.1 | +12.2 | -13.8 |
| `n06_ctl_breadth` | book | 82 | 41 | 41 | +16.0 | -22.5 | +7.5 | -6.3 |
| `spot_dc12_t12_first` | book | 52 | 19 | 33 | -18.9 | -29.2 | +13.5 | -5.4 |
| `n01_ctl_flow` | book | 22 | 8 | 14 | -18.9 | -29.5 | +5.3 | -5.6 |
| `spot_dc12_t12_first_r003` | book | 51 | 18 | 33 | -20.9 | -33.9 | +13.4 | -5.7 |
| `premium_momentum` | book | 10 | 2 | 8 | -31.4 | -35.4 | +4.5 | -6.7 |
| `p02_ctl_mom` | book | 32 | 14 | 18 | -24.5 | -37.8 | +6.2 | -6.4 |
| `spot_dc12_t12` | book | 27 | 5 | 22 | -29.6 | -45.1 | +13.3 | -5.6 |
| `spot_dc12_t12_1130` | book | 27 | 5 | 22 | -29.6 | -45.1 | +13.3 | -5.6 |
| `spot_dc12_t12_nolock` | book | 27 | 5 | 22 | -29.6 | -45.1 | +13.3 | -5.6 |
| `s03_recruit` | book | 98 | 29 | 69 | -13.7 | -54.4 | +4.8 | -6.1 |
| `p02_clock` | book | 47 | 18 | 29 | -42.1 | -61.3 | +5.1 | -6.0 |

</details>
