# CSV → AVRO Conversion Report (Bitcoin Price History)

## What was done
- Loaded the provided Bitcoin historical price CSV file using Python.
- Inferred an AVRO schema based on:
  - column names
  - observed data types in the CSV (integers, floats, booleans, strings)
  - missing values handling (nullable fields)
  - basic date detection for date-like string columns
- Converted the CSV rows into an AVRO container file (`.avro`).
- Re-opened the AVRO file and printed:
  - the writer schema stored in the AVRO header
  - a few sample records from the file

## AVRO file structure (high level)
An AVRO data file is a **container format** that includes:
1. **Header** (metadata):
   - the **writer schema** as JSON (stored inside the file)
   - optional metadata entries
2. **Data blocks**:
   - rows are stored in compact binary encoding
   - blocks can be compressed (commonly with Snappy/Deflate in real systems)
3. **Sync markers**:
   - special markers between blocks to allow splitting and parallel processing in Big Data systems

## Schema and data representation
- CSV stores everything as text; types are not enforced.
- AVRO stores a **schema** (fields and types) and encodes records in a compact binary form.
- In this solution, each field is written as a nullable union: `["null", "<type>"]` so missing CSV cells become `null` safely.

Example (conceptually):
- `Open`, `High`, `Low`, `Close` → `double`
- `Volume` → `long` or `double` depending on the CSV
- `Date` → stored as ISO string (easy to read and portable)

## Benefits of AVRO vs CSV for Big Data
- **Smaller size**: binary encoding is more compact than text CSV.
- **Faster read/write**: no repeated string parsing for numeric fields.
- **Schema included**: AVRO files carry their schema, making downstream consumption more reliable.
- **Schema evolution**: systems can handle adding/removing fields over time more safely than raw CSV.
- **Splittable**: AVRO container files support block structure + sync markers, enabling parallel processing in distributed systems (e.g., Hadoop/Spark).

## How to run
1. Install dependencies: `pip install pandas fastavro python-dateutil`
2. Convert and inspect:
   `python convert_csv_to_avro.py --csv bitcoin_price_Training.csv --out bitcoin_price.avro --samples 5`
3. Unit tests:
   `pytest -q`