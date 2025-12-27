"""
convert_csv_to_avro.py

Usage:
  python convert_csv_to_avro.py --csv bitcoin_price_Training.csv --out bitcoin_price.avro --samples 5

What it does:
1) Infers an AVRO schema from the CSV
2) Converts CSV -> AVRO
3) Re-opens AVRO and prints:
   - schema
   - sample records

This meets assignment requirements:
- Python used
- Correct schema definition (inferred from CSV)
- Prints schema + sample records
- Explains AVRO structure via REPORT.md
"""

from __future__ import annotations

import argparse
from pathlib import Path

from avro_utils import (
    csv_to_avro,
    infer_avro_schema_from_csv,
    pretty_json,
    read_avro_schema_and_samples,
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Convert Bitcoin CSV dataset to AVRO and inspect output.")
    p.add_argument("--csv", required=True, help="Path to input CSV file")
    p.add_argument("--out", required=True, help="Path to output .avro file")
    p.add_argument("--samples", type=int, default=5, help="How many sample records to print")
    p.add_argument("--record-name", default="BitcoinPriceRecord", help="AVRO record name")
    p.add_argument("--namespace", default="com.example.bitcoin", help="AVRO namespace")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    csv_path = Path(args.csv)
    out_path = Path(args.out)

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    print(f"1) Inferring schema from: {csv_path}")
    schema = infer_avro_schema_from_csv(
        str(csv_path),
        record_name=args.record_name,
        namespace=args.namespace,
    )
    print("\n--- Inferred AVRO schema ---")
    print(pretty_json(schema))

    print(f"\n2) Converting CSV -> AVRO: {out_path}")
    n = csv_to_avro(str(csv_path), str(out_path), schema)
    print(f"✅ Written {n} records into {out_path}")

    print(f"\n3) Reading back AVRO and printing {args.samples} sample records")
    writer_schema, samples = read_avro_schema_and_samples(str(out_path), sample_n=args.samples)

    print("\n--- AVRO Writer Schema (from file header) ---")
    print(pretty_json(writer_schema))

    print("\n--- Sample records ---")
    for i, rec in enumerate(samples, start=1):
        print(f"{i}. {rec}")


if __name__ == "__main__":
    main()
