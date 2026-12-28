### Tape against journal, at the exact fill moment (% gap)

- entry: n 108, exact 108, median 0.00, worst (np.float64(0.0), '2026-12-23', '14:43:04', 145.45, np.float64(145.45))
- entry_bid: n 108, exact 108, median 0.00, worst (np.float64(0.0), '2026-12-23', '14:43:04', 145.2, np.float64(145.2))
- entry_ask: n 108, exact 108, median 0.00, worst (np.float64(0.0), '2026-12-23', '14:43:04', 145.4, np.float64(145.4))
- exit: n 108, exact 108, median 0.00, worst (np.float64(0.0), '2026-12-23', '14:43:04', 131.45, np.float64(131.45))
- exit_bid: n 108, exact 108, median 0.00, worst (np.float64(0.0), '2026-12-23', '14:43:04', 131.25, np.float64(131.25))
- exit_ask: n 108, exact 108, median 0.00, worst (np.float64(0.0), '2026-12-23', '14:43:04', 131.55, np.float64(131.55))

bid/ask refresh gap: median 1.61 s, 90th pct 1.81 s
apex_edge: ask one refresh after the buy +0.119 %, bid one refresh after the sale -0.184 % (means, n 76)
spot_orb45: ask one refresh after the buy +0.381 %, bid one refresh after the sale +0.194 % (means, n 32)

### True cost, 98 trades (baseline, recorded exits)

entry over rule %, exit under rule %, charges %, rule return %, net return %, spread at buy %
mean +0.071 +0.145 +0.293 +4.028 +3.342 +0.223
median +0.139 +0.094 +0.293 +3.167 +2.553 +0.232
sum +7.0 +14.2 +28.7 +394.7 +327.5 +21.8
rows with paid under rule 29, over 66
apex_edge n 69 mean +0.257 +0.087 +0.293 +4.046 +3.224 +0.234
spot_orb45 n 29 mean -0.372 +0.284 +0.294 +3.985 +3.624 +0.196
basis buy [('sweep', 95), ('touch', 3)] sell [('sweep', 97), ('touch', 1)]
rule: losing days 10 winning 20 trades 98 won 54 sum +394.7 comp 1,451,383
net: losing days 10 winning 20 trades 98 won 53 sum +327.5 comp 872,862

### fill rule through, market orders priced now, exits own

| entry | losing days | trades | won | sum % | 1 lakh | first half | second half | winners missed (their %) | losers avoided (their %) | bought cheaper by % (filled) | days better/worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buy at once | 12 | 98 | 52 | +283.0 | 561,303 | 371,646 (5) | 151,032 (7) | 0 (+0) | 0 (+0) | +0.00 | 0/0 |
| limit 1 % lower, 30 s, else skip | 9 | 71 | 38 | +252.1 | 457,246 | 243,902 (3) | 187,471 (6) | 16 (+211) | 15 (-176) | +0.79 | 18/12 |
| limit 1 % lower, 60 s, else skip | 9 | 78 | 43 | +329.4 | 1,017,866 | 427,184 (4) | 238,273 (5) | 11 (+141) | 12 (-115) | +0.81 | 22/8 |
| limit 1 % lower, 180 s, else skip | 10 | 88 | 47 | +322.1 | 907,529 | 393,980 (5) | 230,349 (5) | 7 (+97) | 6 (-61) | +0.93 | 23/7 |
| limit 2 % lower, 30 s, else skip | 10 | 51 | 26 | +163.0 | 216,086 | 134,601 (5) | 160,539 (5) | 28 (+359) | 22 (-227) | +1.80 | 14/16 |
| limit 2 % lower, 60 s, else skip | 10 | 63 | 32 | +214.8 | 326,251 | 201,309 (4) | 162,065 (6) | 22 (+267) | 17 (-175) | +1.84 | 17/13 |
| limit 2 % lower, 180 s, else skip | 11 | 80 | 41 | +273.0 | 479,702 | 236,450 (5) | 202,876 (6) | 12 (+160) | 10 (-92) | +1.93 | 20/10 |
| limit 3 % lower, 30 s, else skip | 9 | 32 | 15 | +61.0 | 111,982 | 89,147 (6) | 125,615 (3) | 37 (+537) | 30 (-298) | +2.75 | 14/16 |
| limit 3 % lower, 60 s, else skip | 8 | 47 | 24 | +127.4 | 191,301 | 164,642 (4) | 116,192 (4) | 30 (+438) | 25 (-247) | +2.76 | 16/14 |
| limit 3 % lower, 180 s, else skip | 9 | 69 | 34 | +250.5 | 438,091 | 175,835 (4) | 249,150 (5) | 20 (+265) | 14 (-148) | +2.88 | 16/14 |
| limit 5 % lower, 30 s, else skip | 4 | 11 | 4 | +8.2 | 97,929 | 113,067 (1) | 86,612 (3) | 48 (+707) | 39 (-399) | +4.47 | 11/19 |
| limit 5 % lower, 60 s, else skip | 10 | 29 | 12 | +18.8 | 78,405 | 65,586 (7) | 119,546 (3) | 44 (+630) | 30 (-297) | +4.79 | 12/18 |
| limit 5 % lower, 180 s, else skip | 9 | 53 | 26 | +252.8 | 488,353 | 179,335 (6) | 272,314 (3) | 30 (+382) | 21 (-198) | +4.92 | 15/15 |
| limit 1 % lower, 30 s, then buy anyway | 12 | 97 | 48 | +236.3 | 359,509 | 357,979 (5) | 100,427 (7) | 0 (+0) | 0 (+0) | -0.12 | 17/13 |
| limit 1 % lower, 60 s, then buy anyway | 11 | 97 | 50 | +305.1 | 676,032 | 432,033 (5) | 156,477 (6) | 1 (+18) | 0 (+0) | +0.08 | 19/11 |
| limit 1 % lower, 180 s, then buy anyway | 11 | 95 | 47 | +283.6 | 549,181 | 394,545 (5) | 139,194 (6) | 3 (+35) | 0 (+0) | +0.50 | 21/9 |
| limit 2 % lower, 30 s, then buy anyway | 13 | 98 | 46 | +151.8 | 156,440 | 323,129 (5) | 48,414 (8) | 0 (+0) | 0 (+0) | -0.12 | 10/20 |
| limit 2 % lower, 60 s, then buy anyway | 12 | 98 | 47 | +178.3 | 163,106 | 195,285 (5) | 83,522 (7) | 2 (+36) | 0 (+0) | +0.11 | 13/17 |
| limit 2 % lower, 180 s, then buy anyway | 12 | 94 | 43 | +207.2 | 215,192 | 216,011 (5) | 99,621 (7) | 6 (+83) | 0 (+0) | +1.07 | 17/13 |
| limit 3 % lower, 30 s, then buy anyway | 13 | 98 | 46 | +165.3 | 177,921 | 380,714 (5) | 46,734 (8) | 0 (+0) | 0 (+0) | -0.02 | 10/20 |
| limit 3 % lower, 60 s, then buy anyway | 12 | 97 | 46 | +198.1 | 241,668 | 310,619 (5) | 77,802 (7) | 2 (+36) | 0 (+0) | +0.13 | 13/17 |
| limit 3 % lower, 180 s, then buy anyway | 13 | 93 | 43 | +255.5 | 401,672 | 387,559 (6) | 103,641 (7) | 6 (+83) | 0 (+0) | +1.24 | 16/14 |
| limit 5 % lower, 30 s, then buy anyway | 15 | 98 | 45 | +119.3 | 116,863 | 274,157 (6) | 42,626 (9) | 0 (+0) | 0 (+0) | -0.04 | 10/20 |
| limit 5 % lower, 60 s, then buy anyway | 15 | 96 | 45 | +156.8 | 170,287 | 211,391 (7) | 80,555 (8) | 2 (+36) | 0 (+0) | +0.06 | 12/18 |
| limit 5 % lower, 180 s, then buy anyway | 14 | 92 | 42 | +254.5 | 402,469 | 454,118 (6) | 88,626 (8) | 7 (+106) | 0 (+0) | +1.52 | 15/15 |
| wait 5 s, then buy | 11 | 98 | 51 | +274.4 | 510,077 | 364,616 (5) | 139,894 (6) | 0 (+0) | 0 (+0) | -0.24 | 13/17 |
| wait 15 s, then buy | 14 | 98 | 47 | +172.5 | 193,015 | 244,279 (5) | 79,014 (9) | 0 (+0) | 0 (+0) | -0.18 | 11/19 |
| wait 30 s, then buy | 15 | 98 | 45 | +119.6 | 117,799 | 269,504 (6) | 43,710 (9) | 0 (+0) | 0 (+0) | -0.22 | 9/21 |
| rest at the bid, 30 s, else skip | 12 | 82 | 42 | +179.8 | 233,202 | 269,929 (5) | 86,394 (7) | 12 (+191) | 5 (-35) | +0.24 | 19/11 |
| rest at the bid, 60 s, else skip | 12 | 87 | 45 | +217.9 | 326,173 | 258,104 (6) | 126,373 (6) | 8 (+125) | 3 (-12) | +0.24 | 22/8 |
| rest at the bid, 180 s, else skip | 12 | 91 | 47 | +233.8 | 373,286 | 271,601 (6) | 137,439 (6) | 6 (+97) | 1 (-0) | +0.24 | 23/7 |
| rest at the bid, 30 s, then buy anyway | 12 | 97 | 48 | +201.6 | 257,801 | 332,635 (5) | 77,502 (7) | 0 (+0) | 0 (+0) | -0.51 | 16/14 |
| rest at the bid, 60 s, then buy anyway | 11 | 96 | 50 | +260.6 | 460,668 | 339,976 (5) | 135,500 (6) | 2 (+36) | 0 (+0) | -0.20 | 21/9 |
| rest at the bid, 180 s, then buy anyway | 11 | 95 | 49 | +267.7 | 493,788 | 359,278 (5) | 137,439 (6) | 3 (+47) | 0 (+0) | +0.15 | 22/8 |
| rest at the mid, 30 s, else skip | 11 | 85 | 45 | +201.9 | 282,483 | 332,100 (4) | 85,060 (7) | 9 (+159) | 5 (-35) | +0.14 | 21/9 |
| rest at the mid, 60 s, else skip | 11 | 89 | 47 | +228.3 | 353,162 | 287,196 (5) | 122,969 (6) | 6 (+104) | 3 (-12) | +0.14 | 23/7 |
| rest at the mid, 180 s, else skip | 11 | 93 | 49 | +243.9 | 402,586 | 301,311 (5) | 133,612 (6) | 4 (+75) | 1 (-0) | +0.14 | 24/6 |
| rest at the mid, 30 s, then buy anyway | 12 | 97 | 49 | +197.2 | 246,085 | 325,845 (5) | 75,522 (7) | 0 (+0) | 0 (+0) | -0.45 | 17/13 |
| rest at the mid, 60 s, then buy anyway | 11 | 96 | 51 | +255.6 | 438,504 | 332,579 (5) | 131,850 (6) | 2 (+36) | 0 (+0) | -0.18 | 21/9 |
| rest at the mid, 180 s, then buy anyway | 11 | 95 | 50 | +262.9 | 469,466 | 351,367 (5) | 133,612 (6) | 3 (+47) | 0 (+0) | +0.08 | 24/6 |

leave one day out by comp: losing 9, 1 lakh -> 796,406; picks {'limit 1 % lower, 60 s, else skip': 29, 'limit 1 % lower, 180 s, else skip': 2}
chosen on first half, run on second by comp: limit 5 % lower, 180 s, then buy anyway: 88,626 losing 8 against buy-at-once 151,032 losing 7
chosen on second half, run on first by comp: limit 5 % lower, 180 s, else skip: 179,335 losing 6 against buy-at-once 371,646 losing 5

leave one day out by lose: losing 4, 1 lakh -> 97,929; picks {'limit 5 % lower, 30 s, else skip': 31}
chosen on first half, run on second by lose: limit 5 % lower, 30 s, else skip: 86,612 losing 3 against buy-at-once 151,032 losing 7
chosen on second half, run on first by lose: limit 5 % lower, 180 s, else skip: 179,335 losing 6 against buy-at-once 371,646 losing 5
variants above buy-at-once: 3 of 39; with fewer losing days 22, more 8
sales priced on a quote older than 10 s: []

### fill rule through, market orders priced now, exits rec

| entry | losing days | trades | won | sum % | 1 lakh | first half | second half | winners missed (their %) | losers avoided (their %) | bought cheaper by % (filled) | days better/worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buy at once | 10 | 98 | 53 | +327.5 | 872,862 | 380,244 (5) | 229,553 (5) | 0 (+0) | 0 (+0) | +0.00 | 0/0 |
| limit 1 % lower, 30 s, else skip | 9 | 71 | 38 | +268.0 | 542,076 | 262,919 (3) | 206,176 (6) | 17 (+231) | 14 (-166) | +0.79 | 18/12 |
| limit 1 % lower, 60 s, else skip | 9 | 78 | 43 | +339.1 | 1,139,984 | 429,469 (4) | 265,440 (5) | 12 (+159) | 11 (-104) | +0.81 | 22/8 |
| limit 1 % lower, 180 s, else skip | 10 | 88 | 47 | +343.8 | 1,130,653 | 403,136 (5) | 280,464 (5) | 8 (+115) | 5 (-50) | +0.93 | 25/5 |
| limit 2 % lower, 30 s, else skip | 9 | 51 | 26 | +209.6 | 344,700 | 166,788 (4) | 206,670 (5) | 29 (+377) | 21 (-216) | +1.80 | 16/14 |
| limit 2 % lower, 60 s, else skip | 9 | 62 | 32 | +318.6 | 1,076,727 | 468,144 (3) | 229,999 (6) | 23 (+284) | 16 (-165) | +1.84 | 20/10 |
| limit 2 % lower, 180 s, else skip | 10 | 78 | 41 | +373.6 | 1,590,130 | 546,576 (5) | 290,926 (5) | 13 (+179) | 9 (-81) | +1.93 | 23/7 |
| limit 3 % lower, 30 s, else skip | 7 | 32 | 15 | +101.3 | 168,386 | 98,705 (5) | 170,595 (2) | 38 (+552) | 29 (-284) | +2.75 | 15/15 |
| limit 3 % lower, 60 s, else skip | 8 | 47 | 24 | +184.9 | 342,466 | 187,306 (4) | 182,838 (4) | 31 (+452) | 24 (-233) | +2.76 | 17/13 |
| limit 3 % lower, 180 s, else skip | 8 | 68 | 34 | +325.9 | 981,715 | 232,807 (4) | 421,686 (4) | 21 (+279) | 13 (-137) | +2.88 | 18/12 |
| limit 5 % lower, 30 s, else skip | 4 | 11 | 4 | +48.6 | 147,069 | 135,364 (1) | 108,647 (3) | 49 (+720) | 38 (-386) | +4.47 | 11/19 |
| limit 5 % lower, 60 s, else skip | 10 | 29 | 11 | +75.6 | 139,067 | 87,889 (7) | 158,231 (3) | 45 (+644) | 29 (-283) | +4.79 | 13/17 |
| limit 5 % lower, 180 s, else skip | 8 | 51 | 24 | +320.8 | 976,674 | 199,162 (6) | 490,393 (2) | 31 (+395) | 20 (-188) | +4.92 | 18/12 |
| limit 1 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +316.5 | 794,901 | 366,652 (5) | 216,800 (5) | 0 (+0) | 0 (+0) | -0.12 | 17/13 |
| limit 1 % lower, 60 s, then buy anyway | 10 | 97 | 51 | +323.8 | 809,837 | 399,354 (5) | 202,787 (5) | 1 (+17) | 0 (+0) | +0.08 | 21/9 |
| limit 1 % lower, 180 s, then buy anyway | 10 | 95 | 50 | +340.5 | 975,839 | 476,582 (5) | 204,758 (5) | 3 (+35) | 0 (+0) | +0.50 | 25/5 |
| limit 2 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +317.2 | 810,845 | 383,599 (5) | 211,378 (5) | 0 (+0) | 0 (+0) | -0.12 | 17/13 |
| limit 2 % lower, 60 s, then buy anyway | 10 | 96 | 49 | +313.6 | 737,566 | 392,797 (5) | 187,773 (5) | 2 (+35) | 0 (+0) | +0.11 | 17/13 |
| limit 2 % lower, 180 s, then buy anyway | 10 | 92 | 47 | +345.5 | 1,038,708 | 539,141 (5) | 192,660 (5) | 6 (+83) | 0 (+0) | +1.07 | 22/8 |
| limit 3 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +328.5 | 911,142 | 402,322 (5) | 226,471 (5) | 0 (+0) | 0 (+0) | -0.02 | 18/12 |
| limit 3 % lower, 60 s, then buy anyway | 10 | 96 | 49 | +309.3 | 737,531 | 361,615 (5) | 203,955 (5) | 2 (+35) | 0 (+0) | +0.13 | 15/15 |
| limit 3 % lower, 180 s, then buy anyway | 10 | 92 | 47 | +362.0 | 1,226,894 | 499,726 (5) | 245,514 (5) | 6 (+83) | 0 (+0) | +1.24 | 20/10 |
| limit 5 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +323.2 | 891,198 | 383,608 (5) | 232,320 (5) | 0 (+0) | 0 (+0) | -0.04 | 15/15 |
| limit 5 % lower, 60 s, then buy anyway | 11 | 96 | 48 | +298.9 | 696,260 | 332,106 (5) | 209,650 (6) | 2 (+35) | 0 (+0) | +0.06 | 14/16 |
| limit 5 % lower, 180 s, then buy anyway | 10 | 91 | 45 | +369.1 | 1,336,811 | 536,209 (5) | 249,308 (5) | 7 (+105) | 0 (+0) | +1.52 | 19/11 |
| wait 5 s, then buy | 10 | 98 | 53 | +300.6 | 678,375 | 370,766 (5) | 182,966 (5) | 0 (+0) | 0 (+0) | -0.24 | 12/18 |
| wait 15 s, then buy | 11 | 98 | 53 | +312.6 | 772,074 | 368,257 (5) | 209,657 (6) | 0 (+0) | 0 (+0) | -0.18 | 14/16 |
| wait 30 s, then buy | 10 | 98 | 52 | +306.6 | 762,390 | 371,375 (5) | 205,289 (5) | 0 (+0) | 0 (+0) | -0.22 | 14/16 |
| rest at the bid, 30 s, else skip | 11 | 82 | 42 | +199.3 | 283,168 | 268,719 (5) | 105,377 (6) | 12 (+189) | 5 (-35) | +0.24 | 20/10 |
| rest at the bid, 60 s, else skip | 11 | 87 | 45 | +237.1 | 393,614 | 256,759 (6) | 153,301 (5) | 8 (+123) | 3 (-12) | +0.24 | 24/6 |
| rest at the bid, 180 s, else skip | 11 | 91 | 47 | +253.1 | 450,598 | 270,161 (6) | 166,789 (5) | 6 (+96) | 1 (-0) | +0.24 | 26/4 |
| rest at the bid, 30 s, then buy anyway | 10 | 98 | 52 | +280.4 | 568,766 | 315,269 (5) | 180,406 (5) | 0 (+0) | 0 (+0) | -0.51 | 16/14 |
| rest at the bid, 60 s, then buy anyway | 10 | 96 | 50 | +274.9 | 539,001 | 327,821 (5) | 164,419 (5) | 2 (+35) | 0 (+0) | -0.20 | 22/8 |
| rest at the bid, 180 s, then buy anyway | 10 | 95 | 50 | +291.2 | 626,038 | 375,348 (5) | 166,789 (5) | 3 (+46) | 0 (+0) | +0.15 | 25/5 |
| rest at the mid, 30 s, else skip | 10 | 85 | 45 | +217.7 | 332,039 | 337,862 (4) | 98,276 (6) | 9 (+158) | 5 (-35) | +0.14 | 21/9 |
| rest at the mid, 60 s, else skip | 10 | 89 | 47 | +245.1 | 417,781 | 292,516 (5) | 142,823 (5) | 6 (+101) | 3 (-12) | +0.14 | 22/8 |
| rest at the mid, 180 s, else skip | 10 | 93 | 49 | +260.7 | 476,461 | 306,859 (5) | 155,271 (5) | 4 (+75) | 1 (-0) | +0.14 | 24/6 |
| rest at the mid, 30 s, then buy anyway | 10 | 98 | 53 | +280.5 | 563,358 | 334,499 (5) | 168,418 (5) | 0 (+0) | 0 (+0) | -0.45 | 18/12 |
| rest at the mid, 60 s, then buy anyway | 10 | 96 | 51 | +274.1 | 534,572 | 348,935 (5) | 153,201 (5) | 2 (+35) | 0 (+0) | -0.18 | 21/9 |
| rest at the mid, 180 s, then buy anyway | 10 | 95 | 50 | +285.6 | 591,272 | 380,801 (5) | 155,271 (5) | 3 (+46) | 0 (+0) | +0.08 | 24/6 |

leave one day out by comp: losing 11, 1 lakh -> 400,567; picks {'limit 2 % lower, 180 s, else skip': 28, 'limit 3 % lower, 180 s, else skip': 1, 'limit 5 % lower, 180 s, then buy anyway': 2}
chosen on first half, run on second by comp: limit 2 % lower, 180 s, else skip: 290,926 losing 5 against buy-at-once 229,553 losing 5
chosen on second half, run on first by comp: limit 5 % lower, 180 s, else skip: 199,162 losing 6 against buy-at-once 380,244 losing 5

leave one day out by lose: losing 4, 1 lakh -> 147,069; picks {'limit 5 % lower, 30 s, else skip': 31}
chosen on first half, run on second by lose: limit 5 % lower, 30 s, else skip: 108,647 losing 3 against buy-at-once 229,553 losing 5
chosen on second half, run on first by lose: limit 5 % lower, 180 s, else skip: 199,162 losing 6 against buy-at-once 380,244 losing 5
variants above buy-at-once: 12 of 39; with fewer losing days 9, more 5
sales priced on a quote older than 10 s: []

### fill rule touch, market orders priced now, exits own

| entry | losing days | trades | won | sum % | 1 lakh | first half | second half | winners missed (their %) | losers avoided (their %) | bought cheaper by % (filled) | days better/worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buy at once | 12 | 98 | 52 | +283.0 | 561,303 | 371,646 (5) | 151,032 (7) | 0 (+0) | 0 (+0) | +0.00 | 0/0 |
| limit 1 % lower, 30 s, else skip | 9 | 72 | 39 | +253.4 | 463,492 | 248,726 (3) | 186,347 (6) | 16 (+211) | 15 (-176) | +0.79 | 18/12 |
| limit 1 % lower, 60 s, else skip | 9 | 79 | 44 | +330.8 | 1,031,636 | 435,631 (4) | 236,814 (5) | 11 (+141) | 12 (-115) | +0.81 | 22/8 |
| limit 1 % lower, 180 s, else skip | 10 | 88 | 47 | +321.4 | 901,971 | 393,980 (5) | 228,938 (5) | 7 (+97) | 6 (-61) | +0.93 | 23/7 |
| limit 2 % lower, 30 s, else skip | 10 | 52 | 26 | +157.9 | 205,168 | 134,601 (5) | 152,427 (5) | 28 (+359) | 21 (-221) | +1.79 | 14/16 |
| limit 2 % lower, 60 s, else skip | 10 | 64 | 32 | +209.8 | 309,767 | 201,309 (4) | 153,876 (6) | 22 (+267) | 16 (-169) | +1.83 | 17/13 |
| limit 2 % lower, 180 s, else skip | 11 | 80 | 41 | +269.2 | 461,440 | 236,450 (5) | 195,153 (6) | 12 (+160) | 10 (-92) | +1.93 | 20/10 |
| limit 3 % lower, 30 s, else skip | 8 | 33 | 16 | +78.0 | 130,940 | 104,239 (5) | 125,615 (3) | 36 (+519) | 30 (-298) | +2.73 | 15/15 |
| limit 3 % lower, 60 s, else skip | 8 | 47 | 24 | +127.4 | 191,301 | 164,642 (4) | 116,192 (4) | 30 (+438) | 25 (-247) | +2.76 | 16/14 |
| limit 3 % lower, 180 s, else skip | 9 | 69 | 34 | +250.5 | 438,091 | 175,835 (4) | 249,150 (5) | 20 (+265) | 14 (-148) | +2.88 | 16/14 |
| limit 5 % lower, 30 s, else skip | 4 | 11 | 4 | +8.2 | 97,929 | 113,067 (1) | 86,612 (3) | 48 (+707) | 39 (-399) | +4.47 | 11/19 |
| limit 5 % lower, 60 s, else skip | 10 | 29 | 12 | +18.5 | 78,226 | 65,586 (7) | 119,273 (3) | 44 (+630) | 30 (-297) | +4.79 | 12/18 |
| limit 5 % lower, 180 s, else skip | 9 | 53 | 26 | +252.6 | 487,319 | 179,335 (6) | 271,737 (3) | 30 (+382) | 21 (-198) | +4.92 | 15/15 |
| limit 1 % lower, 30 s, then buy anyway | 12 | 97 | 48 | +235.9 | 358,136 | 357,979 (5) | 100,044 (7) | 0 (+0) | 0 (+0) | -0.12 | 17/13 |
| limit 1 % lower, 60 s, then buy anyway | 11 | 97 | 50 | +304.7 | 673,393 | 432,033 (5) | 155,866 (6) | 1 (+18) | 0 (+0) | +0.08 | 19/11 |
| limit 1 % lower, 180 s, then buy anyway | 11 | 95 | 47 | +283.2 | 547,042 | 394,545 (5) | 138,652 (6) | 3 (+35) | 0 (+0) | +0.50 | 21/9 |
| limit 2 % lower, 30 s, then buy anyway | 13 | 98 | 46 | +152.9 | 158,342 | 323,129 (5) | 49,003 (8) | 0 (+0) | 0 (+0) | -0.11 | 11/19 |
| limit 2 % lower, 60 s, then buy anyway | 12 | 98 | 47 | +183.4 | 172,384 | 195,285 (5) | 88,273 (7) | 2 (+36) | 0 (+0) | +0.14 | 13/17 |
| limit 2 % lower, 180 s, then buy anyway | 12 | 94 | 43 | +203.3 | 206,739 | 216,011 (5) | 95,707 (7) | 6 (+83) | 0 (+0) | +1.07 | 17/13 |
| limit 3 % lower, 30 s, then buy anyway | 13 | 98 | 46 | +165.0 | 177,462 | 379,732 (5) | 46,734 (8) | 0 (+0) | 0 (+0) | +0.01 | 10/20 |
| limit 3 % lower, 60 s, then buy anyway | 12 | 97 | 46 | +198.1 | 241,668 | 310,619 (5) | 77,802 (7) | 2 (+36) | 0 (+0) | +0.13 | 13/17 |
| limit 3 % lower, 180 s, then buy anyway | 13 | 93 | 43 | +255.5 | 401,672 | 387,559 (6) | 103,641 (7) | 6 (+83) | 0 (+0) | +1.24 | 16/14 |
| limit 5 % lower, 30 s, then buy anyway | 15 | 98 | 45 | +119.3 | 116,863 | 274,157 (6) | 42,626 (9) | 0 (+0) | 0 (+0) | -0.04 | 10/20 |
| limit 5 % lower, 60 s, then buy anyway | 15 | 96 | 45 | +156.8 | 170,287 | 211,391 (7) | 80,555 (8) | 2 (+36) | 0 (+0) | +0.06 | 12/18 |
| limit 5 % lower, 180 s, then buy anyway | 14 | 92 | 42 | +254.5 | 402,469 | 454,118 (6) | 88,626 (8) | 7 (+106) | 0 (+0) | +1.52 | 15/15 |
| wait 5 s, then buy | 11 | 98 | 51 | +274.4 | 510,077 | 364,616 (5) | 139,894 (6) | 0 (+0) | 0 (+0) | -0.24 | 13/17 |
| wait 15 s, then buy | 14 | 98 | 47 | +172.5 | 193,015 | 244,279 (5) | 79,014 (9) | 0 (+0) | 0 (+0) | -0.18 | 11/19 |
| wait 30 s, then buy | 15 | 98 | 45 | +119.6 | 117,799 | 269,504 (6) | 43,710 (9) | 0 (+0) | 0 (+0) | -0.22 | 9/21 |
| rest at the bid, 30 s, else skip | 12 | 82 | 42 | +179.7 | 232,841 | 269,511 (5) | 86,394 (7) | 12 (+191) | 5 (-35) | +0.24 | 19/11 |
| rest at the bid, 60 s, else skip | 12 | 87 | 45 | +217.7 | 325,668 | 257,704 (6) | 126,373 (6) | 8 (+125) | 3 (-12) | +0.24 | 22/8 |
| rest at the bid, 180 s, else skip | 12 | 91 | 47 | +233.7 | 372,708 | 271,181 (6) | 137,439 (6) | 6 (+97) | 1 (-0) | +0.24 | 23/7 |
| rest at the bid, 30 s, then buy anyway | 12 | 97 | 48 | +201.5 | 257,401 | 332,120 (5) | 77,502 (7) | 0 (+0) | 0 (+0) | -0.51 | 16/14 |
| rest at the bid, 60 s, then buy anyway | 11 | 96 | 50 | +260.5 | 459,955 | 339,449 (5) | 135,500 (6) | 2 (+36) | 0 (+0) | -0.20 | 21/9 |
| rest at the bid, 180 s, then buy anyway | 11 | 95 | 49 | +267.5 | 493,024 | 358,722 (5) | 137,439 (6) | 3 (+47) | 0 (+0) | +0.15 | 22/8 |
| rest at the mid, 30 s, else skip | 11 | 85 | 45 | +201.7 | 281,941 | 331,462 (4) | 85,060 (7) | 9 (+159) | 5 (-35) | +0.14 | 21/9 |
| rest at the mid, 60 s, else skip | 11 | 89 | 47 | +228.3 | 353,162 | 287,196 (5) | 122,969 (6) | 6 (+104) | 3 (-12) | +0.14 | 23/7 |
| rest at the mid, 180 s, else skip | 11 | 93 | 49 | +243.9 | 402,586 | 301,311 (5) | 133,612 (6) | 4 (+75) | 1 (-0) | +0.14 | 24/6 |
| rest at the mid, 30 s, then buy anyway | 12 | 97 | 49 | +197.2 | 246,085 | 325,845 (5) | 75,522 (7) | 0 (+0) | 0 (+0) | -0.45 | 17/13 |
| rest at the mid, 60 s, then buy anyway | 11 | 96 | 51 | +255.6 | 438,504 | 332,579 (5) | 131,850 (6) | 2 (+36) | 0 (+0) | -0.18 | 21/9 |
| rest at the mid, 180 s, then buy anyway | 11 | 95 | 50 | +262.9 | 469,466 | 351,367 (5) | 133,612 (6) | 3 (+47) | 0 (+0) | +0.08 | 24/6 |

leave one day out by comp: losing 9, 1 lakh -> 1,031,636; picks {'limit 1 % lower, 60 s, else skip': 31}
chosen on first half, run on second by comp: limit 5 % lower, 180 s, then buy anyway: 88,626 losing 8 against buy-at-once 151,032 losing 7
chosen on second half, run on first by comp: limit 5 % lower, 180 s, else skip: 179,335 losing 6 against buy-at-once 371,646 losing 5

leave one day out by lose: losing 4, 1 lakh -> 97,929; picks {'limit 5 % lower, 30 s, else skip': 31}
chosen on first half, run on second by lose: limit 5 % lower, 30 s, else skip: 86,612 losing 3 against buy-at-once 151,032 losing 7
chosen on second half, run on first by lose: limit 5 % lower, 180 s, else skip: 179,335 losing 6 against buy-at-once 371,646 losing 5
variants above buy-at-once: 3 of 39; with fewer losing days 22, more 8
sales priced on a quote older than 10 s: []

### fill rule touch, market orders priced now, exits rec

| entry | losing days | trades | won | sum % | 1 lakh | first half | second half | winners missed (their %) | losers avoided (their %) | bought cheaper by % (filled) | days better/worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buy at once | 10 | 98 | 53 | +327.5 | 872,862 | 380,244 (5) | 229,553 (5) | 0 (+0) | 0 (+0) | +0.00 | 0/0 |
| limit 1 % lower, 30 s, else skip | 9 | 72 | 39 | +269.9 | 552,514 | 267,982 (3) | 206,176 (6) | 17 (+231) | 14 (-166) | +0.79 | 18/12 |
| limit 1 % lower, 60 s, else skip | 9 | 79 | 44 | +341.0 | 1,161,935 | 437,739 (4) | 265,440 (5) | 12 (+159) | 11 (-104) | +0.81 | 22/8 |
| limit 1 % lower, 180 s, else skip | 10 | 88 | 47 | +343.8 | 1,130,653 | 403,136 (5) | 280,464 (5) | 8 (+115) | 5 (-50) | +0.93 | 25/5 |
| limit 2 % lower, 30 s, else skip | 9 | 52 | 26 | +204.7 | 327,918 | 166,788 (4) | 196,608 (5) | 29 (+377) | 20 (-210) | +1.79 | 15/15 |
| limit 2 % lower, 60 s, else skip | 9 | 63 | 32 | +313.8 | 1,024,308 | 468,144 (3) | 218,802 (6) | 23 (+284) | 15 (-159) | +1.83 | 19/11 |
| limit 2 % lower, 180 s, else skip | 10 | 78 | 41 | +373.6 | 1,590,130 | 546,576 (5) | 290,926 (5) | 13 (+179) | 9 (-81) | +1.93 | 23/7 |
| limit 3 % lower, 30 s, else skip | 7 | 33 | 16 | +121.9 | 203,309 | 119,177 (5) | 170,595 (2) | 37 (+535) | 29 (-284) | +2.73 | 16/14 |
| limit 3 % lower, 60 s, else skip | 8 | 47 | 24 | +184.9 | 342,466 | 187,306 (4) | 182,838 (4) | 31 (+452) | 24 (-233) | +2.76 | 17/13 |
| limit 3 % lower, 180 s, else skip | 8 | 68 | 34 | +325.9 | 981,715 | 232,807 (4) | 421,686 (4) | 21 (+279) | 13 (-137) | +2.88 | 18/12 |
| limit 5 % lower, 30 s, else skip | 4 | 11 | 4 | +48.6 | 147,069 | 135,364 (1) | 108,647 (3) | 49 (+720) | 38 (-386) | +4.47 | 11/19 |
| limit 5 % lower, 60 s, else skip | 10 | 29 | 11 | +75.6 | 139,067 | 87,889 (7) | 158,231 (3) | 45 (+644) | 29 (-283) | +4.79 | 13/17 |
| limit 5 % lower, 180 s, else skip | 8 | 51 | 24 | +320.8 | 976,674 | 199,162 (6) | 490,393 (2) | 31 (+395) | 20 (-188) | +4.92 | 18/12 |
| limit 1 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +316.5 | 794,901 | 366,652 (5) | 216,800 (5) | 0 (+0) | 0 (+0) | -0.12 | 17/13 |
| limit 1 % lower, 60 s, then buy anyway | 10 | 97 | 51 | +323.8 | 809,837 | 399,354 (5) | 202,787 (5) | 1 (+17) | 0 (+0) | +0.08 | 21/9 |
| limit 1 % lower, 180 s, then buy anyway | 10 | 95 | 50 | +340.5 | 975,839 | 476,582 (5) | 204,758 (5) | 3 (+35) | 0 (+0) | +0.50 | 25/5 |
| limit 2 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +318.2 | 819,212 | 383,599 (5) | 213,559 (5) | 0 (+0) | 0 (+0) | -0.11 | 17/13 |
| limit 2 % lower, 60 s, then buy anyway | 10 | 96 | 49 | +316.4 | 760,103 | 392,797 (5) | 193,510 (5) | 2 (+35) | 0 (+0) | +0.14 | 18/12 |
| limit 2 % lower, 180 s, then buy anyway | 10 | 92 | 47 | +345.5 | 1,038,708 | 539,141 (5) | 192,660 (5) | 6 (+83) | 0 (+0) | +1.07 | 22/8 |
| limit 3 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +332.2 | 940,707 | 415,376 (5) | 226,471 (5) | 0 (+0) | 0 (+0) | +0.01 | 18/12 |
| limit 3 % lower, 60 s, then buy anyway | 10 | 96 | 49 | +309.3 | 737,531 | 361,615 (5) | 203,955 (5) | 2 (+35) | 0 (+0) | +0.13 | 15/15 |
| limit 3 % lower, 180 s, then buy anyway | 10 | 92 | 47 | +362.0 | 1,226,894 | 499,726 (5) | 245,514 (5) | 6 (+83) | 0 (+0) | +1.24 | 20/10 |
| limit 5 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +323.2 | 891,198 | 383,608 (5) | 232,320 (5) | 0 (+0) | 0 (+0) | -0.04 | 15/15 |
| limit 5 % lower, 60 s, then buy anyway | 11 | 96 | 48 | +298.9 | 696,260 | 332,106 (5) | 209,650 (6) | 2 (+35) | 0 (+0) | +0.06 | 14/16 |
| limit 5 % lower, 180 s, then buy anyway | 10 | 91 | 45 | +369.1 | 1,336,811 | 536,209 (5) | 249,308 (5) | 7 (+105) | 0 (+0) | +1.52 | 19/11 |
| wait 5 s, then buy | 10 | 98 | 53 | +300.6 | 678,375 | 370,766 (5) | 182,966 (5) | 0 (+0) | 0 (+0) | -0.24 | 12/18 |
| wait 15 s, then buy | 11 | 98 | 53 | +312.6 | 772,074 | 368,257 (5) | 209,657 (6) | 0 (+0) | 0 (+0) | -0.18 | 14/16 |
| wait 30 s, then buy | 10 | 98 | 52 | +306.6 | 762,390 | 371,375 (5) | 205,289 (5) | 0 (+0) | 0 (+0) | -0.22 | 14/16 |
| rest at the bid, 30 s, else skip | 11 | 82 | 42 | +199.3 | 283,168 | 268,719 (5) | 105,377 (6) | 12 (+189) | 5 (-35) | +0.24 | 20/10 |
| rest at the bid, 60 s, else skip | 11 | 87 | 45 | +237.1 | 393,614 | 256,759 (6) | 153,301 (5) | 8 (+123) | 3 (-12) | +0.24 | 24/6 |
| rest at the bid, 180 s, else skip | 11 | 91 | 47 | +253.1 | 450,598 | 270,161 (6) | 166,789 (5) | 6 (+96) | 1 (-0) | +0.24 | 26/4 |
| rest at the bid, 30 s, then buy anyway | 10 | 98 | 52 | +280.4 | 568,766 | 315,269 (5) | 180,406 (5) | 0 (+0) | 0 (+0) | -0.51 | 16/14 |
| rest at the bid, 60 s, then buy anyway | 10 | 96 | 50 | +274.9 | 539,001 | 327,821 (5) | 164,419 (5) | 2 (+35) | 0 (+0) | -0.20 | 22/8 |
| rest at the bid, 180 s, then buy anyway | 10 | 95 | 50 | +291.2 | 626,038 | 375,348 (5) | 166,789 (5) | 3 (+46) | 0 (+0) | +0.15 | 25/5 |
| rest at the mid, 30 s, else skip | 10 | 85 | 45 | +217.7 | 332,039 | 337,862 (4) | 98,276 (6) | 9 (+158) | 5 (-35) | +0.14 | 21/9 |
| rest at the mid, 60 s, else skip | 10 | 89 | 47 | +245.1 | 417,781 | 292,516 (5) | 142,823 (5) | 6 (+101) | 3 (-12) | +0.14 | 22/8 |
| rest at the mid, 180 s, else skip | 10 | 93 | 49 | +260.7 | 476,461 | 306,859 (5) | 155,271 (5) | 4 (+75) | 1 (-0) | +0.14 | 24/6 |
| rest at the mid, 30 s, then buy anyway | 10 | 98 | 53 | +280.5 | 563,358 | 334,499 (5) | 168,418 (5) | 0 (+0) | 0 (+0) | -0.45 | 18/12 |
| rest at the mid, 60 s, then buy anyway | 10 | 96 | 51 | +274.1 | 534,572 | 348,935 (5) | 153,201 (5) | 2 (+35) | 0 (+0) | -0.18 | 21/9 |
| rest at the mid, 180 s, then buy anyway | 10 | 95 | 50 | +285.6 | 591,272 | 380,801 (5) | 155,271 (5) | 3 (+46) | 0 (+0) | +0.08 | 24/6 |

leave one day out by comp: losing 11, 1 lakh -> 400,567; picks {'limit 2 % lower, 180 s, else skip': 28, 'limit 3 % lower, 180 s, else skip': 1, 'limit 5 % lower, 180 s, then buy anyway': 2}
chosen on first half, run on second by comp: limit 2 % lower, 180 s, else skip: 290,926 losing 5 against buy-at-once 229,553 losing 5
chosen on second half, run on first by comp: limit 5 % lower, 180 s, else skip: 199,162 losing 6 against buy-at-once 380,244 losing 5

leave one day out by lose: losing 4, 1 lakh -> 147,069; picks {'limit 5 % lower, 30 s, else skip': 31}
chosen on first half, run on second by lose: limit 5 % lower, 30 s, else skip: 108,647 losing 3 against buy-at-once 229,553 losing 5
chosen on second half, run on first by lose: limit 5 % lower, 180 s, else skip: 199,162 losing 6 against buy-at-once 380,244 losing 5
variants above buy-at-once: 12 of 39; with fewer losing days 9, more 5
sales priced on a quote older than 10 s: []

### fill rule through, market orders priced next, exits own

| entry | losing days | trades | won | sum % | 1 lakh | first half | second half | winners missed (their %) | losers avoided (their %) | bought cheaper by % (filled) | days better/worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buy at once | 11 | 98 | 51 | +268.6 | 465,115 | 335,440 (5) | 138,658 (6) | 0 (+0) | 0 (+0) | +0.00 | 0/0 |
| limit 1 % lower, 30 s, else skip | 9 | 71 | 37 | +232.4 | 364,176 | 245,053 (3) | 148,611 (6) | 16 (+208) | 15 (-182) | +0.71 | 16/14 |
| limit 1 % lower, 60 s, else skip | 9 | 78 | 42 | +309.4 | 800,360 | 427,983 (4) | 187,008 (5) | 11 (+129) | 12 (-120) | +0.85 | 19/11 |
| limit 1 % lower, 180 s, else skip | 10 | 88 | 46 | +297.9 | 683,592 | 381,948 (5) | 178,975 (5) | 7 (+90) | 6 (-61) | +1.02 | 20/10 |
| limit 2 % lower, 30 s, else skip | 9 | 51 | 26 | +162.3 | 213,743 | 131,998 (4) | 161,929 (5) | 27 (+342) | 23 (-247) | +1.59 | 14/16 |
| limit 2 % lower, 60 s, else skip | 10 | 63 | 32 | +212.6 | 313,584 | 193,634 (4) | 161,947 (6) | 21 (+244) | 18 (-195) | +1.85 | 17/13 |
| limit 2 % lower, 180 s, else skip | 11 | 80 | 41 | +273.7 | 470,485 | 220,094 (5) | 213,765 (6) | 11 (+135) | 11 (-106) | +1.99 | 20/10 |
| limit 3 % lower, 30 s, else skip | 9 | 32 | 15 | +56.1 | 104,397 | 89,502 (6) | 116,643 (3) | 36 (+519) | 31 (-319) | +2.48 | 15/15 |
| limit 3 % lower, 60 s, else skip | 8 | 47 | 24 | +120.0 | 173,613 | 167,298 (4) | 103,775 (4) | 29 (+418) | 26 (-269) | +2.79 | 17/13 |
| limit 3 % lower, 180 s, else skip | 9 | 69 | 34 | +245.3 | 401,183 | 173,533 (4) | 231,185 (5) | 19 (+243) | 15 (-166) | +2.95 | 17/13 |
| limit 5 % lower, 30 s, else skip | 5 | 11 | 4 | +1.9 | 90,580 | 106,410 (1) | 85,124 (4) | 47 (+696) | 40 (-420) | +4.14 | 11/19 |
| limit 5 % lower, 60 s, else skip | 10 | 29 | 12 | +21.1 | 77,347 | 62,660 (7) | 123,441 (3) | 43 (+614) | 31 (-316) | +4.77 | 13/17 |
| limit 5 % lower, 180 s, else skip | 9 | 53 | 26 | +258.1 | 495,326 | 171,301 (6) | 289,156 (3) | 29 (+365) | 22 (-219) | +5.01 | 17/13 |
| limit 1 % lower, 30 s, then buy anyway | 10 | 97 | 49 | +270.5 | 474,362 | 365,707 (5) | 129,711 (5) | 0 (+0) | 0 (+0) | +0.02 | 19/11 |
| limit 1 % lower, 60 s, then buy anyway | 11 | 97 | 49 | +280.0 | 518,389 | 426,897 (5) | 121,432 (6) | 1 (+15) | 0 (+0) | +0.23 | 19/11 |
| limit 1 % lower, 180 s, then buy anyway | 11 | 95 | 46 | +259.6 | 413,802 | 381,913 (5) | 108,350 (6) | 3 (+33) | 0 (+0) | +0.60 | 19/11 |
| limit 2 % lower, 30 s, then buy anyway | 11 | 98 | 47 | +198.9 | 236,974 | 288,438 (5) | 82,158 (6) | 0 (+0) | 0 (+0) | -0.07 | 16/14 |
| limit 2 % lower, 60 s, then buy anyway | 12 | 98 | 46 | +176.8 | 162,614 | 193,547 (5) | 84,018 (7) | 1 (+15) | 1 (-12) | +0.23 | 17/13 |
| limit 2 % lower, 180 s, then buy anyway | 12 | 94 | 43 | +209.6 | 213,235 | 200,290 (5) | 106,463 (7) | 5 (+65) | 1 (-12) | +1.18 | 19/11 |
| limit 3 % lower, 30 s, then buy anyway | 11 | 98 | 47 | +213.3 | 267,414 | 361,533 (5) | 73,967 (6) | 0 (+0) | 0 (+0) | +0.04 | 17/13 |
| limit 3 % lower, 60 s, then buy anyway | 12 | 97 | 45 | +175.9 | 191,622 | 259,742 (5) | 73,774 (7) | 1 (+15) | 1 (-12) | +0.22 | 14/16 |
| limit 3 % lower, 180 s, then buy anyway | 12 | 93 | 43 | +255.1 | 386,323 | 400,675 (5) | 96,418 (7) | 5 (+65) | 1 (-12) | +1.36 | 18/12 |
| limit 5 % lower, 30 s, then buy anyway | 12 | 98 | 46 | +155.4 | 158,497 | 204,029 (6) | 77,684 (6) | 0 (+0) | 0 (+0) | +0.05 | 14/16 |
| limit 5 % lower, 60 s, then buy anyway | 13 | 97 | 46 | +162.0 | 172,120 | 193,279 (5) | 89,052 (8) | 1 (+15) | 1 (-12) | +0.15 | 12/18 |
| limit 5 % lower, 180 s, then buy anyway | 14 | 92 | 42 | +258.1 | 401,640 | 445,965 (6) | 90,061 (8) | 6 (+90) | 1 (-12) | +1.61 | 16/14 |
| wait 5 s, then buy | 10 | 98 | 52 | +311.3 | 719,449 | 359,194 (5) | 200,295 (5) | 0 (+0) | 0 (+0) | +0.23 | 18/12 |
| wait 15 s, then buy | 14 | 98 | 48 | +186.9 | 218,570 | 303,098 (5) | 72,112 (9) | 0 (+0) | 0 (+0) | -0.12 | 13/17 |
| wait 30 s, then buy | 12 | 98 | 46 | +147.9 | 147,000 | 208,706 (6) | 70,434 (6) | 0 (+0) | 0 (+0) | -0.15 | 14/16 |
| rest at the bid, 30 s, else skip | 12 | 82 | 42 | +181.6 | 229,013 | 252,763 (5) | 90,604 (7) | 11 (+168) | 6 (-53) | +0.22 | 14/16 |
| rest at the bid, 60 s, else skip | 12 | 87 | 45 | +215.7 | 305,467 | 237,989 (6) | 128,353 (6) | 7 (+99) | 4 (-27) | +0.34 | 16/14 |
| rest at the bid, 180 s, else skip | 12 | 91 | 47 | +230.4 | 345,035 | 246,769 (6) | 139,821 (6) | 5 (+74) | 2 (-14) | +0.37 | 17/13 |
| rest at the bid, 30 s, then buy anyway | 11 | 97 | 49 | +225.0 | 305,972 | 298,542 (5) | 102,489 (6) | 0 (+0) | 0 (+0) | -0.44 | 13/17 |
| rest at the bid, 60 s, then buy anyway | 11 | 96 | 50 | +258.2 | 429,758 | 310,697 (5) | 138,320 (6) | 1 (+15) | 1 (-12) | -0.09 | 16/14 |
| rest at the bid, 180 s, then buy anyway | 11 | 95 | 49 | +267.4 | 469,441 | 335,744 (5) | 139,821 (6) | 2 (+27) | 1 (-12) | +0.30 | 17/13 |
| rest at the mid, 30 s, else skip | 11 | 85 | 45 | +212.5 | 304,808 | 334,046 (4) | 91,247 (7) | 8 (+141) | 6 (-53) | +0.14 | 15/15 |
| rest at the mid, 60 s, else skip | 11 | 89 | 47 | +238.5 | 376,499 | 286,189 (5) | 131,556 (6) | 5 (+81) | 4 (-27) | +0.24 | 17/13 |
| rest at the mid, 180 s, else skip | 11 | 93 | 49 | +252.7 | 423,414 | 295,833 (5) | 143,126 (6) | 3 (+56) | 2 (-14) | +0.27 | 18/12 |
| rest at the mid, 30 s, then buy anyway | 11 | 97 | 50 | +235.6 | 341,420 | 332,830 (5) | 102,581 (6) | 0 (+0) | 0 (+0) | -0.36 | 14/16 |
| rest at the mid, 60 s, then buy anyway | 11 | 96 | 51 | +265.5 | 466,058 | 328,817 (5) | 141,738 (6) | 1 (+15) | 1 (-12) | -0.08 | 17/13 |
| rest at the mid, 180 s, then buy anyway | 11 | 95 | 50 | +272.4 | 496,271 | 346,737 (5) | 143,126 (6) | 2 (+27) | 1 (-12) | +0.23 | 18/12 |

leave one day out by comp: losing 11, 1 lakh -> 219,169; picks {'limit 1 % lower, 60 s, else skip': 27, 'limit 5 % lower, 180 s, else skip': 1, 'wait 5 s, then buy': 3}
chosen on first half, run on second by comp: limit 5 % lower, 180 s, then buy anyway: 90,061 losing 8 against buy-at-once 138,658 losing 6
chosen on second half, run on first by comp: limit 5 % lower, 180 s, else skip: 171,301 losing 6 against buy-at-once 335,440 losing 5

leave one day out by lose: losing 5, 1 lakh -> 90,580; picks {'limit 5 % lower, 30 s, else skip': 31}
chosen on first half, run on second by lose: limit 5 % lower, 30 s, else skip: 85,124 losing 4 against buy-at-once 138,658 losing 6
chosen on second half, run on first by lose: limit 5 % lower, 180 s, else skip: 171,301 losing 6 against buy-at-once 335,440 losing 5
variants above buy-at-once: 10 of 39; with fewer losing days 13, more 12
sales priced on a quote older than 10 s: []

### fill rule through, market orders priced next, exits rec

| entry | losing days | trades | won | sum % | 1 lakh | first half | second half | winners missed (their %) | losers avoided (their %) | bought cheaper by % (filled) | days better/worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buy at once | 10 | 98 | 53 | +304.6 | 672,667 | 347,717 (5) | 193,452 (5) | 0 (+0) | 0 (+0) | +0.00 | 0/0 |
| limit 1 % lower, 30 s, else skip | 9 | 71 | 38 | +263.0 | 502,134 | 260,151 (3) | 193,016 (6) | 17 (+216) | 14 (-177) | +0.71 | 19/11 |
| limit 1 % lower, 60 s, else skip | 9 | 78 | 43 | +333.7 | 1,043,012 | 422,764 (4) | 246,713 (5) | 12 (+146) | 11 (-109) | +0.85 | 21/9 |
| limit 1 % lower, 180 s, else skip | 10 | 88 | 47 | +336.5 | 1,016,758 | 385,264 (5) | 263,912 (5) | 8 (+107) | 5 (-51) | +1.02 | 24/6 |
| limit 2 % lower, 30 s, else skip | 8 | 51 | 26 | +204.2 | 318,838 | 167,153 (4) | 190,746 (4) | 29 (+361) | 21 (-229) | +1.59 | 17/13 |
| limit 2 % lower, 60 s, else skip | 9 | 62 | 32 | +312.1 | 980,284 | 471,020 (3) | 208,119 (6) | 23 (+271) | 16 (-170) | +1.85 | 20/10 |
| limit 2 % lower, 180 s, else skip | 10 | 78 | 41 | +369.8 | 1,469,319 | 530,640 (5) | 276,896 (5) | 13 (+165) | 9 (-81) | +1.99 | 23/7 |
| limit 3 % lower, 30 s, else skip | 7 | 32 | 15 | +97.1 | 156,467 | 95,030 (5) | 164,649 (2) | 38 (+536) | 29 (-294) | +2.48 | 15/15 |
| limit 3 % lower, 60 s, else skip | 8 | 47 | 24 | +180.1 | 314,555 | 179,181 (4) | 175,551 (4) | 31 (+439) | 24 (-237) | +2.79 | 17/13 |
| limit 3 % lower, 180 s, else skip | 8 | 68 | 34 | +322.7 | 909,787 | 216,714 (4) | 419,809 (4) | 21 (+265) | 13 (-137) | +2.95 | 20/10 |
| limit 5 % lower, 30 s, else skip | 4 | 11 | 4 | +34.7 | 127,920 | 129,191 (1) | 99,016 (3) | 49 (+712) | 38 (-397) | +4.14 | 11/19 |
| limit 5 % lower, 60 s, else skip | 10 | 29 | 11 | +67.2 | 125,603 | 84,326 (7) | 148,949 (3) | 45 (+636) | 29 (-291) | +4.77 | 13/17 |
| limit 5 % lower, 180 s, else skip | 8 | 51 | 24 | +309.6 | 862,139 | 189,663 (6) | 454,565 (2) | 31 (+386) | 20 (-191) | +5.01 | 17/13 |
| limit 1 % lower, 30 s, then buy anyway | 10 | 98 | 52 | +304.8 | 678,926 | 344,246 (5) | 197,221 (5) | 0 (+0) | 0 (+0) | +0.02 | 21/9 |
| limit 1 % lower, 60 s, then buy anyway | 10 | 97 | 51 | +322.3 | 780,793 | 398,125 (5) | 196,118 (5) | 1 (+13) | 0 (+0) | +0.23 | 20/10 |
| limit 1 % lower, 180 s, then buy anyway | 10 | 95 | 50 | +333.7 | 879,883 | 465,816 (5) | 188,890 (5) | 3 (+30) | 0 (+0) | +0.60 | 24/6 |
| limit 2 % lower, 30 s, then buy anyway | 10 | 98 | 51 | +299.5 | 656,370 | 344,412 (5) | 190,577 (5) | 0 (+0) | 0 (+0) | -0.07 | 18/12 |
| limit 2 % lower, 60 s, then buy anyway | 10 | 96 | 49 | +310.8 | 695,510 | 372,482 (5) | 186,723 (5) | 2 (+27) | 0 (+0) | +0.23 | 19/11 |
| limit 2 % lower, 180 s, then buy anyway | 10 | 92 | 47 | +347.1 | 1,007,410 | 545,269 (5) | 184,755 (5) | 6 (+76) | 0 (+0) | +1.18 | 23/7 |
| limit 3 % lower, 30 s, then buy anyway | 10 | 98 | 51 | +310.5 | 732,833 | 351,237 (5) | 208,644 (5) | 0 (+0) | 0 (+0) | +0.04 | 18/12 |
| limit 3 % lower, 60 s, then buy anyway | 10 | 96 | 49 | +305.8 | 686,129 | 324,706 (5) | 211,308 (5) | 2 (+27) | 0 (+0) | +0.22 | 17/13 |
| limit 3 % lower, 180 s, then buy anyway | 10 | 92 | 47 | +358.6 | 1,139,932 | 475,371 (5) | 239,798 (5) | 6 (+76) | 0 (+0) | +1.36 | 20/10 |
| limit 5 % lower, 30 s, then buy anyway | 10 | 98 | 51 | +305.1 | 727,914 | 331,328 (5) | 219,696 (5) | 0 (+0) | 0 (+0) | +0.05 | 16/14 |
| limit 5 % lower, 60 s, then buy anyway | 11 | 96 | 49 | +292.6 | 646,911 | 290,042 (5) | 223,041 (6) | 2 (+27) | 0 (+0) | +0.15 | 15/15 |
| limit 5 % lower, 180 s, then buy anyway | 11 | 91 | 45 | +359.9 | 1,192,103 | 511,496 (5) | 233,062 (6) | 7 (+101) | 0 (+0) | +1.61 | 18/12 |
| wait 5 s, then buy | 10 | 98 | 53 | +322.4 | 798,453 | 355,840 (5) | 224,386 (5) | 0 (+0) | 0 (+0) | +0.23 | 19/11 |
| wait 15 s, then buy | 11 | 98 | 52 | +288.8 | 597,431 | 332,085 (5) | 179,903 (6) | 0 (+0) | 0 (+0) | -0.12 | 15/15 |
| wait 30 s, then buy | 10 | 98 | 51 | +286.6 | 605,719 | 309,991 (5) | 195,399 (5) | 0 (+0) | 0 (+0) | -0.15 | 14/16 |
| rest at the bid, 30 s, else skip | 11 | 82 | 42 | +199.7 | 277,645 | 258,852 (5) | 107,260 (6) | 12 (+173) | 5 (-47) | +0.22 | 16/14 |
| rest at the bid, 60 s, else skip | 11 | 87 | 45 | +236.3 | 379,019 | 246,069 (6) | 154,029 (5) | 8 (+110) | 3 (-15) | +0.34 | 18/12 |
| rest at the bid, 180 s, else skip | 11 | 91 | 47 | +250.9 | 428,186 | 255,149 (6) | 167,818 (5) | 6 (+87) | 1 (-1) | +0.37 | 20/10 |
| rest at the bid, 30 s, then buy anyway | 10 | 98 | 52 | +263.9 | 469,824 | 282,692 (5) | 166,196 (5) | 0 (+0) | 0 (+0) | -0.44 | 14/16 |
| rest at the bid, 60 s, then buy anyway | 10 | 96 | 50 | +270.7 | 502,271 | 302,557 (5) | 166,009 (5) | 2 (+27) | 0 (+0) | -0.09 | 17/13 |
| rest at the bid, 180 s, then buy anyway | 10 | 95 | 50 | +292.1 | 611,269 | 364,245 (5) | 167,818 (5) | 3 (+39) | 0 (+0) | +0.30 | 19/11 |
| rest at the mid, 30 s, else skip | 10 | 85 | 45 | +218.5 | 326,920 | 325,853 (4) | 100,327 (6) | 9 (+146) | 5 (-47) | +0.14 | 16/14 |
| rest at the mid, 60 s, else skip | 10 | 89 | 47 | +244.4 | 402,793 | 280,158 (5) | 143,774 (5) | 6 (+91) | 3 (-15) | +0.24 | 18/12 |
| rest at the mid, 180 s, else skip | 10 | 93 | 49 | +258.7 | 453,304 | 289,604 (5) | 156,526 (5) | 4 (+68) | 1 (-1) | +0.27 | 20/10 |
| rest at the mid, 30 s, then buy anyway | 10 | 98 | 53 | +265.6 | 472,499 | 306,087 (5) | 154,367 (5) | 0 (+0) | 0 (+0) | -0.36 | 14/16 |
| rest at the mid, 60 s, then buy anyway | 10 | 96 | 51 | +267.1 | 480,830 | 310,261 (5) | 154,976 (5) | 2 (+27) | 0 (+0) | -0.08 | 17/13 |
| rest at the mid, 180 s, then buy anyway | 10 | 95 | 50 | +285.9 | 574,403 | 366,971 (5) | 156,526 (5) | 3 (+39) | 0 (+0) | +0.23 | 19/11 |

leave one day out by comp: losing 11, 1 lakh -> 374,172; picks {'limit 2 % lower, 180 s, else skip': 28, 'limit 3 % lower, 180 s, else skip': 1, 'limit 5 % lower, 180 s, then buy anyway': 2}
chosen on first half, run on second by comp: limit 2 % lower, 180 s, then buy anyway: 184,755 losing 5 against buy-at-once 193,452 losing 5
chosen on second half, run on first by comp: limit 5 % lower, 180 s, else skip: 189,663 losing 6 against buy-at-once 347,717 losing 5

leave one day out by lose: losing 4, 1 lakh -> 127,920; picks {'limit 5 % lower, 30 s, else skip': 31}
chosen on first half, run on second by lose: limit 5 % lower, 30 s, else skip: 99,016 losing 3 against buy-at-once 193,452 losing 5
chosen on second half, run on first by lose: limit 5 % lower, 180 s, else skip: 189,663 losing 6 against buy-at-once 347,717 losing 5
variants above buy-at-once: 17 of 39; with fewer losing days 9, more 6
sales priced on a quote older than 10 s: []
