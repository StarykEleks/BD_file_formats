"""
avro_utils.py

Utilities to:
- infer an AVRO schema from a CSV file (via pandas)
- write records to AVRO
- read AVRO, returning schema + sample records

Why this file exists:
Keeps conversion logic modular and testable.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Tuple

import pandas as pd
from dateutil.parser import parse as dt_parse
from fastavro import reader as avro_reader
from fastavro import writer as avro_writer
from fastavro.schema import parse_schema


@dataclass
class InferenceConfig:
    """
    Configuration for schema inference.
    - sample_rows: how many rows to inspect for type inference (speed vs. accuracy)
    - date_parse_threshold: fraction of non-null values that must parse as dates to classify column as date
    """
    sample_rows: int = 2000
    date_parse_threshold: float = 0.8


def _is_probably_date(series: pd.Series, threshold: float) -> bool:
    """Heuristic: consider column a date if most non-null values parse as datetime."""
    non_null = series.dropna()
    if non_null.empty:
        return False

    # Take a small sample to avoid slow parsing on huge datasets
    sample = non_null.astype(str).head(200)
    ok = 0
    for v in sample:
        try:
            dt_parse(v, fuzzy=False)
            ok += 1
        except Exception:
            pass

    return (ok / len(sample)) >= threshold


def _sanitize_field_name(name: str) -> str:
    """
    AVRO field names should be [A-Za-z_][A-Za-z0-9_]*
    We'll convert spaces/dashes to underscores and prefix with '_' if needed.
    """
    s = "".join(ch if ch.isalnum() else "_" for ch in name.strip())
    if not s:
        s = "field"
    if s[0].isdigit():
        s = "_" + s
    return s


def infer_avro_schema_from_csv(
    csv_path: str,
    record_name: str = "BitcoinPriceRecord",
    namespace: str = "com.example.bitcoin",
    config: Optional[InferenceConfig] = None,
) -> Dict[str, Any]:
    """
    Infer an AVRO schema from CSV contents.

    Rules:
    - string columns that are mostly parseable as dates -> store as ISO string (logical idea: timestamp/date)
      (AVRO has logical types, but simplest for class assignment is ISO strings)
    - integers -> "long"
    - floats -> "double"
    - booleans -> "boolean"
    - otherwise -> "string"
    - all fields are nullable: ["null", <type>] to safely handle missing values in CSV.
    """
    if config is None:
        config = InferenceConfig()

    df = pd.read_csv(csv_path)
    df_sample = df.head(config.sample_rows)

    fields: List[Dict[str, Any]] = []
    used_names = set()

    for original_col in df_sample.columns:
        col = df_sample[original_col]

        field_name = _sanitize_field_name(str(original_col))
        # Ensure uniqueness if columns sanitize to the same name
        base = field_name
        i = 2
        while field_name in used_names:
            field_name = f"{base}_{i}"
            i += 1
        used_names.add(field_name)

        avro_type: str

        # Date detection (only for object-like columns)
        if col.dtype == "object" and _is_probably_date(col, config.date_parse_threshold):
            avro_type = "string"  # store ISO date/time strings

        # Numeric / bool detection
        elif pd.api.types.is_bool_dtype(col):
            avro_type = "boolean"
        elif pd.api.types.is_integer_dtype(col):
            avro_type = "long"
        elif pd.api.types.is_float_dtype(col):
            avro_type = "double"
        else:
            # Some numeric columns may be read as object due to commas/empty strings; attempt coercion
            coerced_num = pd.to_numeric(col, errors="coerce")
            if coerced_num.notna().sum() > 0 and coerced_num.notna().sum() >= (0.9 * col.dropna().shape[0]):
                # decide int vs float
                if (coerced_num.dropna() % 1 == 0).all():
                    avro_type = "long"
                else:
                    avro_type = "double"
            else:
                avro_type = "string"

        fields.append(
            {
                "name": field_name,
                "type": ["null", avro_type],
                "default": None,
                "doc": f"Source column: {original_col}",
            }
        )

    schema: Dict[str, Any] = {
        "type": "record",
        "name": record_name,
        "namespace": namespace,
        "fields": fields,
    }

    # Validate/parse schema with fastavro (catches invalid schema early)
    parse_schema(schema)
    return schema


def csv_to_avro(
    csv_path: str,
    avro_path: str,
    schema: Dict[str, Any],
    *,
    chunksize: int = 50_000,
) -> int:
    """
    Convert a CSV file to an AVRO file using the given schema.
    Uses chunked reading to support large datasets.

    Important:
    fastavro.writer() must be called ONCE for a new file, not per chunk.
    We stream records through a generator.
    """
    parsed_schema = parse_schema(schema)

    schema_fields = parsed_schema["fields"]
    field_names = [f["name"] for f in schema_fields]

    total = 0

    def record_iter():
        nonlocal total
        for chunk in pd.read_csv(csv_path, chunksize=chunksize):
            # Assumption: schema fields align with CSV columns by position (same as inference step).
            for _, row in chunk.iterrows():
                rec: Dict[str, Any] = {}
                for i, col in enumerate(chunk.columns):
                    key = field_names[i]
                    val = row[col]

                    if pd.isna(val):
                        rec[key] = None
                    else:
                        rec[key] = val.item() if hasattr(val, "item") else val
                total += 1
                yield rec

    with open(avro_path, "wb") as out:
        avro_writer(out, parsed_schema, record_iter())

    return total


def read_avro_schema_and_samples(avro_path: str, sample_n: int = 5) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Read an AVRO file and return (writer_schema, sample_records).
    """
    with open(avro_path, "rb") as f:
        r = avro_reader(f)
        schema = r.writer_schema
        samples: List[Dict[str, Any]] = []
        for i, rec in enumerate(r):
            if i >= sample_n:
                break
            samples.append(rec)
    return schema, samples


def pretty_json(obj: Any) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False)
