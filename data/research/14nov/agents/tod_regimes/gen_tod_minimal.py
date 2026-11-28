"""Time-of-day switch, minimal (finalist 1). 09:45-13:00: FADE a 10-minute move of 0.2 day-sigmas (read at each
minute's last second, one per side per 10 minutes). 13:00-14:30: FOLLOW a 60-minute move of 0.5 day-sigmas (one per
side per 30 minutes). 09:15-09:45 and after 14:30: no entries. Same rule on normal and expiry days; exits = the
arena's default ladder for the day type. Price-only (works on every session)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tod

signals = tod.make(regimes=[(tod.T0945, tod.T1300, "fade", ["S10"]), (tod.T1300, tod.T1430, "follow", ["S60"])], z=dict(S10=0.2, S60=0.5))
