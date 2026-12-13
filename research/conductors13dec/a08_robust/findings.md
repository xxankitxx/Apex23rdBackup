# a08_robust findings (13 Dec 2026)

Saved from the agent's hand-back (subagents could not write .md files).

a08 rerun on the repaired data (`trades_full.pkl`, with the repaired `common.py` and my own `account_fixed`). Today's four as is ends at Rs 33,91,32,844 (257 trades, 115 lost), which matches the new check. The run took 109 seconds as one process.

"Real" means 0.5 % of premium charged on each side of every trade, plus no trade holding more than Rs 25 lakh of premium. All figures start from 1,00,000; brackets are (trades / lost).

| # | Pool | Real end | As is | Without 27 Oct + 17 Nov, real | 10 live days, real | Bootstrap, real: draws below 1 lakh / middle 80 % |
|---|---|---|---|---|---|---|
| 1 | ts + apex + orb + fade3x (top 9) | Rs 2,03,86,949 (221/103) | Rs 1,90,87,07,675 | Rs 69,80,729 | Rs 1,11,492 | 0.2 % / Rs 50.1 L – 3.25 cr |
| 2 | today's three (no noise_brk) | Rs 1,77,45,360 (218/103) | Rs 72,51,33,940 | Rs 23,74,109 | Rs 1,26,084 | 0.8 % / Rs 16.7 L – 2.97 cr |
| 3 | pgb_c20_9y + orb + edge | Rs 1,62,75,323 (208/100) | Rs 39,14,35,812 | Rs 12,11,041 | Rs 1,10,586 | 1.7 % / Rs 8.0 L – 2.79 cr |
| 4 | c20_9y + orb + edge | Rs 1,59,69,643 (208/100) | Rs 34,96,09,836 | Rs 10,39,784 | Rs 1,10,586 | 2.1 % / Rs 7.0 L – 2.77 cr |
| 5 | today's four | Rs 1,42,99,346 (257/126) | Rs 33,91,32,844 | Rs 6,48,677 | Rs 1,40,162 | 2.7 % / Rs 4.3 L – 2.69 cr |
| 6 | ts + orb + p02 + fade3x (top 3) | Rs 1,33,17,550 (471/236) | Rs 91,34,47,909 | Rs 2,21,075 | Rs 28,918 | 7.4 % |
| 7 | pgb_c20_9y alone | Rs 1,30,61,900 (192/104) | Rs 6,24,91,017 | Rs 5,24,242 | Rs 1,53,073 | 8.1 % |
| 8 | today's three + p02 (same as top 5) | Rs 1,25,00,505 (496/247) | Rs 1,10,80,65,644 | Rs 1,46,570 | Rs 41,002 | 8.2 % |
| 9 | c20_9y alone | Rs 1,24,50,805 (192/105) | Rs 4,96,14,930 | Rs 3,96,298 | Rs 1,53,073 | 9.4 % |
| 10 | ts + apex + p02 + fade3x (top 7) | Rs 1,17,20,717 (474/244) | Rs 1,07,39,56,768 | Rs 2,26,505 | Rs 31,859 | 6.1 % |
| 11 | ts_c20_9y alone | Rs 1,14,80,000 (205/110) | Rs 5,14,04,627 | Rs 3,44,683 | Rs 81,893 | 10.7 % |
| 12 | pgb + apex + orb + p02 (top 12) | Rs 1,12,77,519 (475/241) | Rs 52,19,78,828 | Rs 81,133 | Rs 30,716 | 13.7 % |
| 13 | ts + fx + p02 + fade3x (top 6) | Rs 88,74,141 (531/262) | Rs 28,86,14,015 | Rs 38,255 | Rs 24,312 | 22.1 % |
| 14 | ts + fx + orb + p02 (top 10) | Rs 81,61,642 (543/263) | Rs 17,32,49,892 | Rs 24,220 | Rs 23,999 | 28.8 % |
| 15 | ts + orb + fade3x + p05 (top 11) | Rs 17,48,315 (963/580) | Rs 1,13,96,63,149 | Rs 10,046 | Rs 15,273 | 50.9 % |
| 16 | docs/128's best, ts + apex + fade3x + p05 (= top 1) | Rs 1,95,977 (993/593) | Rs 2,69,17,34,432 | Rs 10,052 | Rs 15,393 | 46.0 % |
| 17 | ts + orb_r002 + fade3x + p05 (top 8) | Rs 1,14,799 (985/597) | Rs 1,08,75,80,196 | Rs 10,018 | Rs 15,724 | 54.5 % |
| 18 | ts + fx + fade3x + p05 (top 2) | Rs 1,05,622 (1042/610) | Rs 1,00,91,72,415 | Rs 9,934 | Rs 17,048 | 58.7 % |
| 19 | ts + fade3x + p05, with or without fade60x (tops 13, 14) | Rs 87,455 (985/598) | Rs 81,23,92,747 | Rs 10,054 | Rs 15,496 | 57.7 % |
| 20 | pgb + apex + fade3x + p05 (top 15) | Rs 61,203 (983/590) | Rs 86,11,06,828 | Rs 8,660 | Rs 9,516 | 58.0 % |
| 21 | ts + p02 + fade3x + p05 (top 4) | Rs 28,187 (1066/644) | Rs 57,30,97,756 | Rs 10,035 | Rs 9,525 | 68.2 % |

**What changed in the ranking**
- **The top four are the same, in the same order.** Each ends slightly higher. Today's four moves up from 7th to 5th, because the p02_top1 pools dropped below it.
- **p02_top1 pools shrank.** With the refusals working again, p02_top1 takes about 280 trades instead of about 370. These pools dropped hard as is: today's three + p02 went from Rs 3,40,62,11,371 to Rs 1,10,80,65,644. Under the real test they now sit at or below c20_9y and pgb_c20_9y alone. They still lose money on the live days (about Rs 24,000–41,000).
- **p05_adaptive pools shrank a lot.** They take about 800 p05 trades instead of about 1,100. docs/128's best now ends at Rs 2,69,17,34,432 as is, against Rs 7,33,44,04,646 before. Under the real test the pools holding p05 end between Rs 28,187 and Rs 17,48,315, mostly near or below 1,00,000; before, all were below Rs 36,000. The verdict holds: they fall. Every one of them loses on the live days (about Rs 9,500–17,000), and 46–68 % of bootstrap draws end below 1,00,000.
- **The single books did not change.** They use the plain book walk, which does not go through the admission rule.

**Which pools keep their place**
- Today's three, today's four, and the c20_9y or pgb_c20_9y-led versions of the three. They make a profit on the live days and without the two big days, and 3 % or fewer of their bootstrap draws end below 1,00,000.
- fade3x still tops the real test, but on 8 trades, all on replayed days, and it does worse than the three on the live days.
- Adding noise_brk to the three costs about Rs 34 lakh on the real test and adds Rs 14,078 on the live days.

**Files**
- `D:\ApexOptions\research\conductors13dec\a08_robust\result.json` is overwritten with the post-fix figures and refreshed notes.
- `D:\ApexOptions\research\conductors13dec\a08_robust\run.py` is unchanged.
- findings.md is still not written: the harness blocks me from writing .md files, so please save the findings from this message as findings.md in that folder.

The earlier limits still apply: 26 of the 36 days are in-sample replays, noise_brk before 2 Dec is a stand-in, the charges and the fill limit are flat approximations, and the bootstrap treats days as independent.
