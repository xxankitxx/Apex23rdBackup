# Agent 17 plan (written before any result). No trading rule is proposed; rule ideas tried: 0.
Checks, fixed now:
1. Forecast books (p02_*, p05): share of each model input that is missing by day and hour; age of the model used; does the
   forecast separate up from down in the ledger's own matured outcomes (after the training cut-off); the 1-3 second trades of
   p05_adaptive: suspected cause = the calibrator is a step table (0.05 bins), so the calibrated edge jumps when a probability
   crosses a bin edge. Proof wanted: raw edge hardly changed between the entry and the exit while the calibrated edge fell
   under the exit line. Cost = those trades' real_net, and against p02_clock.
2. Flow books (n01/n02/n06/s01/s03): exits by reason with count and result; trades sold at once because the signal's own exit
   was already met at the fill; futures move between the trigger and the fill; bracket measured from the fill, not the signal.
   Silence: seconds after a data gap or a depth-scale change; stock-futures freshness.
3. Controls: compare config of brackets/exits with the partner's; then a COMMON exit for both (sell at +-5 % of the buy price on
   the bid, or after 300 s, and plain 300 s), bought at the ask 1 s after the recorded fill time. Difference with a day-resampled range.
4. Council books: adv_expand (heavyweight array bound at the first second; coil and depth steps claimed in the text but not required),
   ch_break (blind for 16 min after any one-second gap), fr_c20_9y (a held-back SELL forgets the trail), pm (any expiry buy after 13:30?),
   thr_* / itm_vw day gates, sq_expand after a restart.
5. fade_switch: rebuild the 15-s move sign and the follow/fade choice from the record.
What cannot be rebuilt: the future's order flow, 5-level depth, heavyweight and stock-future prices are not in the shared prices.
