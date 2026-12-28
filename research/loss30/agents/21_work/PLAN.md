# Agent 21 plan, written before any result was seen (25 Dec)
Question: which FIXED group of books, in a priority order, one all-in trade at a time, would an honest chooser have picked?
KNOWN BEFORE STARTING: 72 choosing recipes at last prices failed on 30 days (live23dec/WALKFORWARD.md); adding a book to the pair hurt in 77 of 95.
What is new here: results after real costs, distinct books only, every day of the choosing shown, two years of rebuilt books, pair fillers taken apart.
CANDIDATES. Pattern books only (no accounts, no *_ctl, no random_entry / futures_only / straddle_spike). orb_right in place of every spot_orb45. Books that made the same
trades (same contract, bought within 60 s, sold within 60 s) for half or more of the smaller book are one family; its member with the most days, then most trades, stands for it
(profit not looked at). apex_edge stands for its own family. A book can be chosen only after 15 trades on 8 days.
CHOOSERS (each: one book / best ordered pair / best ordered pair kept for five days; always all days so far, never the day itself)
 C1 average trade. Reason: the edge per trade is what must beat costs.
 C2 fewest losing days (share of traded days), ties by average trade. Reason: the owner's first measure.
 C3 average day without its best three days. Reason: one lucky day must not choose the book.
 C4 steadiness: average day divided by its spread, times root days. Reason: rewards many days as well as size.
 C5 total money (sum of days). The naive way, as a yardstick.
FILLERS behind the pair apex_edge > orb_right, every distinct book
 F1 what a filler does: plain filler (new trades) taken apart into the added trades and the pair trades it blocked.
    settings: plain / hands over (sold at the bid one second after a pair signal, so it never blocks) / only on days with no pair trade so far, from 11:00.
    Reason: a filler can hurt in two ways, by losing itself or by standing in the way. The second can be cured, the first cannot.
 F2 filler chosen by its past added trades only (walk forward), hand-over form.
JUDGING. Walk forward over last30 (choose on early16 + days so far). Choose on odd, trade even, and reverse. Choose on last30, trade early16. Two years: books rebuilt by other
agents (files of shadow30 agents 01 02 03 04 09, Leader and futures rerun by me to get the sale time), first 40 days only for learning.
CONTROLS. The live pair, Pullback alone, c20_9y alone, random groups of the same size from the same eligible books (redrawn whenever the chooser may switch; 2,000 draws), and the
same choosers with Pullback taken out of the list. Fillers: random_entry, and the added trades of the average book.
Pass = brief's HOLDS rule. 5 x 3 + 3 + 1 = 19 settings.
ADDED after the 30-day walk was seen (so not a prior plan): a control that draws random pools with a similar number of trades, because the choosers may only be learning "few trades, few costs".
Two-year panel (18 distinct books): apex_edge, edge_breakout, spot_pb45, spot_dc12_t12, edge_gate_trail (stands for lvl_trail / t28), orb_right, ft_prem10, orbfade, dc12_first, squeeze, false break,
noise breakout, itm_vw, channel, Leader (expiry breakout + normal-day pullback), futures push, one-minute burst.
ADDED after F1's third setting turned out empty (the pair had traded before 11:00 on 29 of 30 days, Opening range trades daily): replaced by "only while Pullback has not traded today, from 11:00", hand-over form.
Also after seeing the two-year table: a check of orbfade against random fades (the only cheap-to-check book positive in all records).
F3 (after F1): orbfade as the filler, two years, with the exits the live book really has (Leader's normal-day exits, agent 07's minute copy), because agent 02 only tested three other exits. Control: random time and side, same exits, as filler.
