"""Chance that a price is reached, counted and not modelled. Same functions as chance_reached.js; cases.json holds the shared cases.

chance_reached(distance, minute_move, minutes, usual_move) -> how often in 100 the price got at least that far, or None.
  distance     points from the price now to the target or level, up or down alike
  minute_move  average change from one minute to the next over the last 30 minutes: average_minute_move(prices)
  minutes      time allowed, 1.5 to 20
  usual_move   the same average over the last 20 sessions. It is asked for and never assumed: NIFTY moved 7.2 points a minute
               in October and November 2026 but 3.3 late in 2023, and a stale figure is up to 19 in 100 wrong.
               For an option: usual_option_move(NIFTY's usual minute, delta).
Counted on 28 days, 19 October to 30 November 2026, judged once on 1 to 24 December. Table: counts.csv. Limits: research/ui30/doc195/17.md.
It says how often a price is touched. It does not say which way the price goes, and not that a trade wins."""
import math

STEPS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.25, 2.5, 3, 3.5, 4, 5]
REACHED = [43330, 38150, 35035, 31900, 28844, 25974, 23276, 20677, 18329, 16152, 14124, 10703, 7930, 5857, 4305, 3152, 2157, 1497, 718, 358, 197, 70]      # of LOOKS, at least that many times the usual distance away
LOOKS = 43330


def _number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def average_minute_move(prices):
    """prices: one price a minute, oldest first. The last 31 are used; fewer than 6 is too short a record."""
    p = list(prices or [])[-31:]
    if len(p) < 6 or not all(_number(x) for x in p):
        return None
    return sum(abs(b - a) for a, b in zip(p, p[1:])) / (len(p) - 1)


def usual_option_move(usual_nifty, delta):
    """An option's usual minute is NIFTY's times the size of its delta times 1.17 (counted on the same 28 days, five strikes)."""
    if not (_number(usual_nifty) and _number(delta)) or usual_nifty <= 0 or delta == 0 or abs(delta) > 1:
        return None
    return usual_nifty * abs(delta) * 1.17


def chance_reached(distance, minute_move, minutes, usual_move=None):
    if not all(_number(x) for x in (distance, minute_move, minutes, usual_move)):
        return None
    if minute_move < 0 or usual_move <= 0 or minutes < 1.5 or minutes > 20:
        return None
    r = abs(distance) / ((minute_move + usual_move) / 2 * math.sqrt(minutes))
    if r >= STEPS[-1]:
        return 100 * REACHED[-1] / LOOKS
    i = 1
    while STEPS[i] <= r:
        i += 1
    share = (r - STEPS[i - 1]) / (STEPS[i] - STEPS[i - 1])
    return 100 * (REACHED[i - 1] + share * (REACHED[i] - REACHED[i - 1])) / LOOKS
