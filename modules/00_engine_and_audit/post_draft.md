# Week 01 — Why DuckDB Made Me Rethink Data Ingestion: In-Process SQL

![Week 01 cover](../../assets/week_01/cover.svg)

*DuckDB for the Single-Node Data Engineer · Week 1: Core Architecture & Direct Querying*

---

## The problem
As a single-node data engineer, my standard Python playbook was: load everything into Pandas with `pd.read_csv()`, watch RAM spike to 3–5x file size, wait 30 seconds for aggregations, and hope the OS doesn't kill the process with an Out-Of-Memory (OOM) error. We were taught that analytical SQL requires a server (PostgreSQL) or a cloud data warehouse (Snowflake/BigQuery).

---

## What's on disk / What the engine does
DuckDB turns this upside down: **You do not need to import data into a database or RAM to query it.**

DuckDB queries compressed Parquet and CSV files in-place directly on disk using **projection pushdown** and **row group statistics**:

```python
import duckdb

con = duckdb.connect()

# Querying a 47MB Parquet file (nearly 3M records) directly from disk in milliseconds:
con.sql("""
    FROM 'data/raw/yellow_tripdata_2024_01.parquet'
    SELECT 
        VendorID,
        COUNT(*) AS total_trips,
        ROUND(AVG(trip_distance), 2) AS avg_distance,
        ROUND(SUM(total_amount), 2) AS total_revenue
    WHERE VendorID IS NOT NULL
    GROUP BY ALL
""").show()
```

DuckDB's execution engine processes data in **vectors** of 2,048 values that fit inside CPU caches, and spreads the work across threads in larger **morsels** (chunks of rows) — so every core stays busy.

---

## How it works
1. **Columnar Engine**: Reads only the columns requested (`VendorID`, `trip_distance`, `total_amount`), skipping all other 16 columns in the Parquet file.
2. **Instant Profiling with `SUMMARIZE`**: Running `SUMMARIZE FROM 'file.parquet'` profiles counts, min, max, null percentages, and approximate unique values across 3 million records in about 3 seconds (2.91 s measured) — with no load step.
3. **Friendly SQL Ergonomics**: `FROM`-first syntax, `SELECT * EXCLUDE(...)`, `SELECT * REPLACE(...)`, and `GROUP BY ALL` eliminate repetitive SQL boilerplate.

---

## Measured: Benchmarks on 2.96M Real Taxi Records
| Metric | Pandas (`pd.read_parquet` + `groupby`) | DuckDB Direct SQL (`FROM 'file.parquet'`) |
|---|---|---|
| Read + group-by time (VendorID, count, avg distance) | 1.457 s | **0.036 s (~40x faster)** |
| Bytes read, `SELECT *` vs 2 columns (`EXPLAIN ANALYZE`) | — | **50.0 MB vs 13.2 MB** |
| Zero-Ingestion? | No (loads into memory first) | **Yes (streams from disk)** |

<!-- TODO before publishing: (1) re-run the timing with several repeats (timeit) instead of a single run;
     (2) memory comparison was never measured — measure it (e.g. tracemalloc / psutil) or leave it out. -->

*Hardware: Windows Laptop, Python 3.13, DuckDB 2.0.0, PyArrow 26.0.*

---

## On Fabric / Spark
In Microsoft Fabric, a PySpark notebook needs a Spark session to start (anywhere from seconds on a starter pool to minutes on a custom pool) and consumes Fabric Capacity Units (CUs). <!-- TODO: verify start-up time on your own workspace --> 

For sub-100GB datasets, running DuckDB in a lightweight single-node Python container or on your local machine against OneLake endpoints (`delta_scan('abfss://...')`) delivers sub-second results at zero cluster cost.

---

## Gotcha
* **`con.sql()` is lazy**: it returns a `DuckDBPyRelation` that only runs when consumed (`.show()`, `.df()`, `.pl()`, `.fetchall()`). Errors therefore surface at that point, not on the `con.sql()` line — use `con.execute()` inside `try/except`.
* **`"\0"` in Python strings**: when aliasing `COLUMNS(...)` results as `"min_\0"`, use a raw string (`r"""..."""`) — otherwise Python turns `\0` into a NUL character and the columns silently collapse into one.
* **File Locking**: A persistent `.duckdb` file is locked to a single OS process in write mode (multiple processes can still read it together with `read_only=True`). <!-- TODO: verify any claims about multi-writer protocols before adding them -->

---

## Argument card
- **Claim:** Single-node analytical queries should stream directly from disk rather than loading raw files into in-memory DataFrames.
- **Evidence:** DuckDB aggregated 2.96 million records in 0.036 s straight from the Parquet file, vs 1.457 s for Pandas read + groupby; selecting 2 columns instead of 19 cut bytes read from 50 MB to 13 MB.
- **Strongest counter:** "What happens when data grows to 500GB? You'll eventually need a distributed Spark cluster anyway."
- **When the claim stops being true:** When the dataset exceeds single-machine NVMe disk capacity or requires distributed multi-node shuffling across a cluster.

---

## Takeaways
- Stop using Pandas just to load and filter CSV/Parquet files.
- `SUMMARIZE` is the new in-database `df.describe()`.
- Friendly SQL (`GROUP BY ALL`, `EXCLUDE`) makes SQL as expressive as any DataFrame library.

**Next:** Zero-Copy Interoperability with Polars & Apache Arrow, and Larger-Than-RAM Out-of-Core Processing.
