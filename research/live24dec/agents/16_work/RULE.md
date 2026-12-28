Written 24 Dec 16:23, before any result.
QUESTION: does a pair trade (apex_edge, spot_orb45) do worse when Bank Nifty is against it at entry?
D1 (main): Bank Nifty = last value known before entry. Against = move from the 09:15 open AND move over the last 5 minutes are both opposite to
the trade; with = both agree; else mixed (zero counts as mixed). D2 (the only second one): last 15 minutes alone, opposite = against, same = with.
Entries too early for the look-back are "too early", counted and left out. No sizes, no levels, no other window tried.
PASS for a refusal: "against" loses more often AND averages below the rest in both halves of the two years and in both halves of the live days,
the gap's range (days resampled) clear of zero, and the gap larger than the one random entries of the same side and minute show.
RANDOM: at-the-money option, same side, same minute, every session of the same half, exits +20 % / -10 % / 30 min, cost 0.51 %, split by the same D1/D2.
Two years: research/live23dec/M/trades_hist2.csv, mode path, before 17 Oct 2026, the pair as one account. Live: 9 Nov to 24 Dec, all trades of both books.
