"""Optional columnar verification. Run with PyArrow installed."""

import argparse
from pathlib import Path

from clocks import ROOT, read_lines, require


def check(name, destination=None):
    import pyarrow as pa
    import pyarrow.parquet as pq

    records = read_lines(ROOT / "data" / (name + ".jsonl"))
    numeric = {"offset", "latitude", "longitude"}
    schema = pa.schema([(key, pa.float64() if key in numeric else pa.string()) for key in records[0]])
    expected = pa.Table.from_pylist(records, schema=schema)
    require(len(records) == {"settings": 1236, "references": 371}[name], "Unexpected row count.")
    if destination:
        destination.mkdir(parents=True, exist_ok=True)
        destination = destination / (name + ".parquet")
        with destination.open("xb") as out:
            pq.write_table(expected, out, compression="zstd", version="2.6", row_group_size=256)
        require(pq.read_table(destination).equals(expected), "Export changed.")
    actual = pq.read_table(ROOT / "data" / (name + ".parquet"))
    require(actual.equals(expected), "Parquet differs from JSON Lines.")
    print(name, len(records), "rows,", len(schema), "columns, PyArrow", pa.__version__)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Also write new Parquet files to this folder.")
    args = parser.parse_args()
    for table in ("settings", "references"):
        check(table, args.output)
