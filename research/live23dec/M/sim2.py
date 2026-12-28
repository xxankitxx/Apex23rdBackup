"""Second rebuild of the index seconds (20:15, 23 Dec). Reason: why_gap.txt showed the first rebuild of the INDEX, not of the option
prices, loses most of the difference on recorded days. idx_error.txt then compared rebuilds on their error against the true index
only (never on profit); the best one is used here: tied to the index's real open and close every minute. Rules untouched.
py -3.13 sim2.py deg|hist  -> out2/"""
import sys; args = list(sys.argv)
import idx_error, sim, os                      # idx_error resets argv
sys.argv = args; sim.spot_from_fut = idx_error.anchored; sim.OUT = os.path.join(sim.HERE, "out2")
sim.main()
