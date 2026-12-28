# 206 · What happened in the first 16 mornings

**Partial replay evidence, 27 December 2026, IST. Zero complete sessions at this snapshot.**  
[Interactive account comparison](../data/replay/batch/doc205/interim/Partial-205.html) · [Frozen protocol](205_FULL_ENGINE_PROTOCOL_27DEC.md) · [Day-wise ledger](../data/replay/batch/doc205/interim/tables/results_partial_daywise.csv) · [Fill audit](../data/replay/batch/doc205/interim/tables/results_partial_fills.csv)

**The five changes performed worse in the observed mornings.** They surrendered ₹34,674.56 more than the current pair on booked trades. Four entries that made money in the pair closed at a loss with the combined exits. Those four differences alone cost ₹92,103.28, partially offset by smaller losses elsewhere. The evidence rules out a claim that these changes preserve all winners. It cannot settle the full-day comparison.

## Coverage and costs

The engine processed all 171 native books, the native 100 ms clock, both baseline accounts and seven other native accounts. The eight research accounts were kept outside the original forecast and voting inputs. The unchanged external control matched the pair in the 16 partial records. Each portfolio had ₹100,000 at the start of the day, invested in all affordable whole 65-unit lots. The fees in these figures are the application's dated transaction cost model. A touch fallback does not establish whole-quantity execution at that price.

The 16 parallel workers reached 973,504 engine steps and 11,821,607 packets at their last pulses. The captured market clocks ranged from 10:04:54 to 10:25:35 IST. Each date's rows use the same saved account snapshot. No unrealized P&L or later trade has been included. A zero means no closed result, and an order could still be outstanding. There are 463 closed account entries, including repeated copies of the same source trades. The other 30 tapes had not started.

| Account | Net ₹ | Trades | Won | Lost | Fees ₹ | Both sides swept |
|---|---:|---:|---:|---:|---:|---:|
| Current pair | −59,399.67 | 26 | 8 | 18 | 7,077.92 | 10 |
| Summit | +77,979.72 | 28 | 14 | 14 | 8,902.53 | 9 |
| A · Premise | −78,932.47 | 26 | 7 | 19 | 7,019.72 | 11 |
| B · Premium room | −73,906.50 | 25 | 7 | 18 | 6,748.50 | 10 |
| C · Regime | −58,160.05 | 24 | 7 | 17 | 6,566.30 | 9 |
| D · Slot priority | −59,399.67 | 26 | 8 | 18 | 7,077.92 | 10 |
| E · Trade state | −101,990.48 | 28 | 3 | 25 | 7,314.73 | 17 |
| Combined | −94,074.23 | 24 | 2 | 22 | 6,291.73 | 14 |
| Combined + Leader | −122,732.53 | 27 | 2 | 25 | 7,035.78 | 15 |

Summit’s ₹77,979.72 includes ₹66,152.78 on 1 December and ₹46,081.88 on 15 December. Those two partial dates account for more than the total. Without them, Summit would be down ₹34,254.94. There is no basis for changing the live account on these figures.

## What the interventions actually did

**A and E · exits.** Of 23 entries closed in both the pair and the combined account, four changed from a winner to a loss and none changed from a loss to a winner. The same rule sometimes reduced a large loss. These are matched entries. Later changes to available cash also affect the number of lots.

| Date and entry IST | Pair net ₹ | Combined net ₹ | Decision |
|---|---:|---:|---|
| 24 Dec 09:28:35 | +18,745.89 | −5,974.80 | Premise lost |
| 8 Dec 09:32:05 | +20,417.17 | −2,162.63 | Premise lost |
| 1 Dec 09:27:11 | +18,445.22 | −4,089.17 | Giveback |
| 22 Dec 09:29:59 | +17,436.54 | −4,831.86 | Early failure |
| 1 Dec 09:32:52 | −14,944.75 | −2,314.95 | Giveback |
| 23 Dec 09:54:21 | −13,067.63 | −932.73 | Giveback |
| 22 Dec 09:32:05 | −12,753.16 | −2,798.01 | Early failure |
| 17 Nov 09:35:05 | −9,651.93 | −1,273.30 | Premise lost |

The 24 December entry was particularly instructive. The new rule observed a peak net mark near +10.27%. By the time the underlying broke the reference and reversal evidence persisted, its sampled mark was already −5.65%. It sold on later depth at 09:36:28.2. The original position recovered and reached its target at 09:45:45. Confirmation can arrive too late to protect the gain and still be too early to distinguish a reversal from a temporary dip. A trigger-price proxy was used where the source had no exact structured level. This remains a material limitation.

**B · premium room.** Among 31 combined eligibility checks, 20 had usable estimates. Ten lacked enough completed disjoint paths and one lacked a fresh prior quote. The remaining-room veto refused a 17 November call that earned ₹17,087.77 in the pair. A low modeled three-minute opportunity can miss a sharp move. No threshold has been changed after seeing that result.

**C · regime.** In the recorded combined decisions, the Opening Range filter avoided a ₹9,470.54 loss on 12 November and missed a ₹8,230.92 winner on 21 October. A third refused opportunity on 24 December did not have a booked baseline result at this cut. The small apparent gain in the standalone version is not reliable.

**D · competing opportunities.** There was no simultaneous pair tie in the saved observations. D therefore made the same trades as the control. The parallel price probes recorded 134 competing account and signal combinations, of which 105 had closed and 29 remained open. The individual alternatives overlap and must never be summed. They answer how another source would have performed with the occupied account's available cash and source exit. They cannot reconstruct the full subsequent account balance if the first decision changed.

**Combined attribution.** At this cut the 23 shared closed entries accounted for −₹13,642.11 of the difference. The three closed only in the pair had a combined +₹15,848.15. One closed only in the experimental account contributed −₹5,184.30. These reconcile to the −₹34,674.56 difference. An unmatched close is not necessarily a permanently refused trade.

## Evidence

- [Entry estimates, coverage and decisions](../data/replay/batch/doc205/interim/tables/results_reasons.csv) and [specific refusals](../data/replay/batch/doc205/interim/tables/results_refusals.csv)
- [Position state observations and subsequent exit fills](../data/replay/batch/doc205/interim/tables/results_states.csv)
- [Every occupied account trade](../data/replay/batch/doc205/interim/tables/results_slots.csv) and [competing opportunities](../data/replay/batch/doc205/interim/tables/results_alternatives.csv)
- [Frozen strategy hashes](../data/replay/batch/doc205/strategy.json) and [power and worker events](../data/replay/batch/doc205/events.txt)
- [Entry logic](../research/audits/doc205/entry.py), [exit logic](../research/audits/doc205/exit_rules.py), [isolated account logic](../research/audits/doc205/experiments.py) and [independent reconciliation](../research/audits/doc205/report205.py)

The campaign began at 01:01:22 IST, starting workers from 01:02:08. Windows lost AC at 01:52:05 and the controller recorded the power pause at 01:52:07. All dates were still incomplete. The interim files are kept separate from final results. Do not use these observations to tune the frozen run or change production settings.

At 02:52:40 the battery had fallen from 99% to 23% despite the pause. Windows reported that hibernation was unavailable. All 16 workers received the research stop signal and exited with the designated code 55 by 02:52:55. The controller flagged those incomplete dates, left 30 unstarted and exited. No automatic launch remains. The [46-date restart list](../data/replay/batch/doc205/remaining.json) records what is still outstanding. The saved ledgers contain no resumable engine memory. Replay from each day's first packet is required.

