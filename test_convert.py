import os
from pathlib import Path

import pandas as pd
import pytest

from avro_utils import (
    csv_to_avro,
    infer_avro_schema_from_csv,
    read_avro_schema_and_samples,
)


@pytest.fixture()
def tmp_csv(tmp_path: Path) -> Path:
    # Minimal bitcoin-like dataset (your Kaggle file can have different columns—this is for testing mechanics)
    df = pd.DataFrame(
        {
            "Date": ["2021-01-01", "2021-01-02", None],
            "Open": [29000.5, 31000.0, 32000.1],
            "Volume": [1000, 1500, None],
        }
    )
    p = tmp_path / "sample.csv"
    df.to_csv(p, index=False)
    return p


def test_schema_inference(tmp_csv: Path):
    schema = infer_avro_schema_from_csv(str(tmp_csv))
    assert schema["type"] == "record"
    assert "fields" in schema
    field_names = [f["name"] for f in schema["fields"]]
    assert "Date" in field_names
    assert "Open" in field_names
    assert "Volume" in field_names

    # Ensure nullable union types
    for f in schema["fields"]:
        assert isinstance(f["type"], list)
        assert "null" in f["type"]


def test_csv_to_avro_and_readback(tmp_csv: Path, tmp_path: Path):
    schema = infer_avro_schema_from_csv(str(tmp_csv))
    out_avro = tmp_path / "out.avro"

    count = csv_to_avro(str(tmp_csv), str(out_avro), schema, chunksize=2)
    assert count == 3
    assert out_avro.exists()
    assert out_avro.stat().st_size > 0

    writer_schema, samples = read_avro_schema_and_samples(str(out_avro), sample_n=2)
    assert writer_schema["type"] == "record"
    assert len(samples) == 2
    assert "Open" in samples[0]
