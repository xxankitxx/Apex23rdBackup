"""Time-of-day switch, union (finalist 2). 09:45-13:00: FADE a 10-minute stretch (0.2 day-sigmas), the first break of
the 15-minute opening range, or a new day extreme after the old one stood 15 minutes. 13:00-14:30: FOLLOW a
60-minute stretch (0.5), a 20-minute stretch (0.5) or a new day extreme. Nothing 09:15-09:45 or after 14:30. Same
rule on normal and expiry days; exits = the arena's default ladder. Price-only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tod

signals = tod.make()
