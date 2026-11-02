"""Stage 1-2: clean the raw DataCo CSV, sample 50 orders, freeze both golden sources.

Outputs (read-only, hashed in data/golden_source/MANIFEST.json):
  golden_source_full.csv    - full cleaned dataset (source for summary docs)
  golden_source_orders.csv  - item rows of the sampled orders (source for order docs)
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ragrisk.config import load_config  # noqa: E402
from ragrisk.data.clean import clean  # noqa: E402
from ragrisk.data.load import load_raw  # noqa: E402
from ragrisk.data.sample import sample_orders  # noqa: E402
from ragrisk.io_utils import sha256, write_csv_read_only, write_json  # noqa: E402


def main() -> None:
    cfg = load_config()
    paths = cfg["paths"]
    out = paths["golden_source_dir"]

    raw = load_raw(paths["raw_csv"], cfg["data"]["raw_encoding"])
    full, log = clean(raw, cfg["data"]["date_format"])
    print(f"cleaned: {log['raw_rows']:,} raw rows -> {log['clean_rows']:,} rows, "
          f"{log['raw_columns']} -> {len(log['clean_columns'])} columns")

    sc = cfg["sample"]
    order_ids = sample_orders(full, sc["n_orders"], sc["strata"], cfg["seed"])
    orders = full[full["order_id"].isin(order_ids)].sort_values(["order_id", "product_name"])
    print(f"sampled {len(order_ids)} orders ({len(orders)} item rows)")

    strata = orders.drop_duplicates("order_id").groupby(sc["strata"]).size()
    print(strata.to_string())

    full_hash = write_csv_read_only(full, out / "golden_source_full.csv")
    orders_hash = write_csv_read_only(orders, out / "golden_source_orders.csv")

    write_json({
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "raw_csv": str(paths["raw_csv"].name),
        "raw_sha256": sha256(paths["raw_csv"]),
        "seed": cfg["seed"],
        "files": {
            "golden_source_full.csv": {"sha256": full_hash, "rows": len(full)},
            "golden_source_orders.csv": {"sha256": orders_hash, "rows": len(orders),
                                         "orders": len(order_ids)},
        },
        "sampled_order_ids": order_ids,
        "sample_strata": {" | ".join(k): int(v) for k, v in strata.items()},
        "cleaning_log": log,
    }, out / "MANIFEST.json")
    print(f"wrote golden sources to {out}")


if __name__ == "__main__":
    main()
