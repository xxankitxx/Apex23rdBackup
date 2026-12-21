### How the same put made money in recorded paper trading and lost ₹22,201 gross in replay

At 12:25:10 on 18 December, both Apex Edge and the Pullback Filler requested the 22 December 25,800 put in the recorded account. Apex Edge won the tie. Summit bought 650 at ₹142.70, sold at ₹150.55 after 30 minutes and recorded **+₹5,102.50**. In this same recorded session, the Filler source entered at ₹142.70 too. Its own exit came at ₹112.35 after two hours, a 21.27% loss. This difference in behavior exists in the recorded data itself.

At 12:25:05.7 in replay Apex Edge **rejected** the setup. The Filler accepted it, so Summit bought 715 at ₹143.40 and followed its underlying stop to ₹112.35 at 14:28:15. The result was **−₹22,200.75 gross**. The different decision changed trade 4 by ₹27,303.25. The whole-day gross difference was ₹25,161.50. Different prices and quantities on other trades offset part of the damage. A second full replay with [extra logging](../research/audits/doc149/probe.py) reproduced the original replay’s order and depth file byte for byte.

The cause can be narrowed down to the entry calculation and the source-dependent exit.

1. [engine_main.py](../apex/engine_main.py#L638) adds an observation when at least one second has passed since the last update. [edge.py](../apex/engine/edge.py#L105) measures the mean square of one-minute spot moves. Each next sample starts 60 seconds from the previous accepted sample. This schedule depends on the observation clock and can drift.
2. [paper.py](../apex/engine/paper.py#L649) accepts a score of at least 0.50, calculated as 0.5 × gamma × variance per minute ÷ |theta per minute|. At 12:25 the logged gamma and theta were 0.00130 and −0.0389 in both paths. The variance was 30.775 live and 19.422 in replay. That alone took the score from 0.5142 to 0.3245. This score is a local estimate of movement relative to time decay. It is not a probability of profit.
3. [paper.py](../apex/engine/paper.py#L470) records that an impulse has already fired before [the engine checks the buyer gate](../apex/engine_main.py#L2388). A refusal consumes that opportunity. The Filler can buy the same option without the check. [Conductor](../apex/engine/conductor.py#L778) then inherits the winning source’s exit. Being lower in the priority list does not give the Filler a shorter holding limit.
4. The earlier 11:35 Apex Edge source trade also failed the replay threshold. It closed up 19.94% in the recorded source. Recorded Summit independently refused that trade because of a move against it in the previous 15 minutes. Crediting that gain to the recorded account would be wrong.

**Sensitivity test.** I reconstructed the received NIFTY 50 spot series from the raw tape. At each trigger I held the Greeks fixed and measured 60-second returns using each of the 60 possible starting seconds within the preceding 30 minutes. All observations precede the decision. The range below uses the replay trigger time. The last column averages all available squared 60-second returns at one-second spacing.

| Setup | Recorded score | Replay score | Range across alignments | Passed / 60 | Pooled score |
|---|---:|---:|---:|---:|---:|
| 09:50 put | 1.432 | 1.411 | 0.944–1.487 | 60 | 1.305 |
| 11:35 call | 0.506 | 0.468 | 0.396–0.611 | 28 | 0.498 |
| 12:25 put | 0.514 | 0.325 | 0.257–0.581 | 5 | 0.364 |

The 60 alternatives use overlapping observations. These counts measure sensitivity, not independent odds. The spot reconstruction does not reproduce every live feed guard. The decision times also differ. The test establishes that the alignment can change the decision. It cannot assign the entire live/replay difference to one scheduling cause. [All alignments](../research/audits/doc149/results/variance_offsets.csv) · [Summary](../research/audits/doc149/results/variance.csv)

**Engineering change to test.** Timestamp spot samples by fixed exchange-calendar seconds using only packets received by each boundary, and record missing observations explicitly. Compute one-minute variation across all complete, fresh offsets with the same missing-data mask in both execution modes. Journal the exact input times, gate score, rejected alternative and selected exit policy. Make a regression test inject scheduling jitter while preserving packet receive times. Decisions for the same completed sample boundary should be identical. The pooled variant rejects both disputed Apex Edge setups, including one winner. Fixing reproducibility alone cannot establish a more profitable policy.

**Why exit ownership matters.** In the separate earlier-exit test the first new bid after the 30-minute decision plus one second was ₹149.10 at 12:55:06.919. The feed displayed 1,170 units against 650 needed after charging for the earlier trades. That produces **+₹3,169.58** instead of **−₹20,801.80** on the replayed fourth trade under the ask/bid cost model. The exit test above includes every qualifying Filler trade, including the large winners this rule could cut.
