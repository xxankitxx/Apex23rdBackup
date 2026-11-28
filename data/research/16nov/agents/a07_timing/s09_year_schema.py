"""s09: schema and coverage of the per-second year lists in data/research/hist1s (read-only; only days < 2026-10-19
are read, so no discovery and no sealed session)."""
import pyarrow.parquet as pq
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
W = r"D:\ApexOptions\data\research\hist1s"
for n in ("classes_run", "champion_1s", "classes_check", "expiry_class"):
    f = pq.ParquetFile(W + "\\" + n + ".parquet")
    names = [c.name for c in f.schema_arrow]
    print("\n", n, "rows", f.metadata.num_rows, names)
    if "day" in names:
        T = pq.read_table(W + "\\" + n + ".parquet", filters=[("day", "<", "2026-10-19")]).to_pandas()
        print("   rows before the window:", len(T), "days", T.day.nunique(), T.day.min(), "..", T.day.max())
        for c in ("book", "council", "variant", "cls", "mode", "tag"):
            if c in T.columns:
                print("   ", c, T[c].value_counts().head(12).to_dict())
        print(T.head(3).to_string())
