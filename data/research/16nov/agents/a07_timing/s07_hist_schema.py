"""s07: schema only of the four-year lab cache (data/research/14nov/work/h1). No rows of any day from 19 Oct 2026 on
are ever read by this agent: every read of these files filters day < 2026-10-19, which leaves out the whole recorded
window and with it the six sealed sessions."""
import pyarrow.parquet as pq
W = r"D:\ApexOptions\data\research\14nov\work\h1"
for n in ("four_years", "spot", "fut"):
    f = pq.ParquetFile(W + "\\" + n + ".parquet")
    print(n, "rows", f.metadata.num_rows)
    print("   ", [(c.name, str(c.type)) for c in f.schema_arrow])
