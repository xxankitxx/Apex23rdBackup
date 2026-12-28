# 205 · Isolated five-change experiment

**Set before looking at new outcomes · 27 December 2026 IST.** The research harness is frozen under data/replay/batch/doc205/strategy with a manifest in strategy.json. No deployment. The reference is the same public version and market-date activation overrides as Doc 203. Line-ending-normalized Python and rules files match the working tree with the two dated c20_9x switches backdated only in the sandbox. All 46 dates containing packets are requested. The three packet-free dates are excluded. The 19 October defect, early endings and clock discontinuities are flagged.

### Comparison design

One independent native engine per date, each consuming all parts of that date at the original 100 ms boundaries. Keep all 171 native books, including the inputs to Summit and its forecasting dependencies. Only skip display observers, duplicate computations and intermediate restart files in the offline adapter. Preserve native final save, trade accounting and the full parser. Append the experiments outside the native book dictionary. Neither their positions nor their outcomes can enter the original forecasts. Check an external copy of the unmodified pair against the actual conductor, trade by trade.

Every account resets to ₹100,000 each day and buys the maximum affordable whole 65-unit lots with the application's trading fees, order slicing, current depth and native touch fallback. No fractional risk budget, new time blocks or live rule changes. The two named baselines are **conductor** (current pair) and **trial_summit** (Summit). Keep the seven other native accounts as additional controls. Account totals are sums of reset sessions. No capital is transferred across accounts or dates.

### Policies fixed for this experiment

1. **A · premise.** Require loss of the entry reference, an adverse futures move and corroborating pressure after a material profit retraces. Read the full-quantity bid after costs. Require repeated confirmation and subsequently updated quote and depth for execution. Always give the source's exit priority.
2. **B · room.** Use disjoint past paths of the same contract over three minutes, signed delta, gamma, vega, IV, calendar theta, depth, cash and fees. Compare the upper quartile of best net marks under an obstacle with the median without it. Decline only when both measures miss the existing +3% target and a fresh premium expansion does not contradict the refusal. Missing data leaves the original decision unchanged. This is a scenario estimate, not a calibrated probability.
3. **C · regime.** Only Opening Range rejects RANGE or EXHAUSTION at the trigger. Preserve Pullback. No hindsight day labels.
4. **D · slot.** Record the competing opportunities in the four-source pool while each account has an order pending or is occupied. Use the corresponding starting cash, native entry, actual source outcome and fees for each separate alternative. They are mutually competing counterfactuals and must never be added as an account. Test D independently by ranking simultaneous pair signals by the two available headroom estimates, with original priority on missing data or ties. Never use later outcomes for selection.
5. **E · state.** Separate early failure, stall, giveback and runner failure. Require state-specific reversal evidence, full-quantity observations and subsequent execution. Retain native hard stops, invalid data guards and mandatory exits.
6. **Combined.** All five together with the original two sources. Also run a separate **combined_plus** frequency experiment. It admits Leader after the pair in aligned BREAKOUT or DIRECTIONAL with positive estimated net headroom, and uses only Leader's two-loss rest. Its result is separate from the requested five-part change.

### Decision criteria

Compare each policy against both baselines on the same valid days. Show every date, net after modeled costs, trades, fees, wins, losses, losing days, peak booked profit surrendered, and returns of at least 20% on premium paid. Compare the clean subset, first and second halves, concentration in the strongest dates, and an extra fixed-quantity 25 bp per side. Distinguish estimated best-quote fallbacks from full sweeps. Report refusals, missed runners, saved losers, occupied slots and the loss incurred by earlier exits. No future profit claim follows from an in-sample improvement.

No partial session counts as complete. Check full tape hashes, per-part packet counts, applied packets and steps, engine errors, starting conditions, account cash and control identity. The launch controller waits for stable external power and pauses all offline workers when AC is lost. Every process is local and has a separate monitor row. Do not restart a failed day from a saved partial balance.
