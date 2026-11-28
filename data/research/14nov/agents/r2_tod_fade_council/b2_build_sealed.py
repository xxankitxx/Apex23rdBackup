"""sealed banks for judged and window: ONLY the finalists' streams; tuning scripts never read these files."""
import council as C
ST = ["orbL", "f3rt", "thr", "s10", "xf", "s60f", "hmm"]
for sp in ("window", "judged"):
    C.build(sp, rf"D:\ApexOptions\data\research\14nov\agents\r2_tod_fade_council\bank_sealed_{sp}.parquet", streams=ST)
