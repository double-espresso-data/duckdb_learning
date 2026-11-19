# Week 01 — Why DuckDB Made Me Rethink Data Ingestion: In-Process SQL

![Week 01 cover](../assets/week_01/cover.svg)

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

DuckDB's execution engine reads data in vectorized **morsels** (streams of 2,048 tuples) that fit snugly inside CPU L1/L2 caches.

---

## How it works
1. **Columnar Engine**: Reads only the columns requested (`VendorID`, `trip_distance`, `total_amount`), skipping all other 16 columns in the Parquet file.
2. **Instant Profiling with `SUMMARIZE`**: Running `SUMMARIZE FROM 'file.parquet'` profiles counts, min, max, null percentages, and approximate unique values across 3 million records in ~0.5 seconds in pure parallel C++.
3. **Friendly SQL Ergonomics**: `FROM`-first syntax, `SELECT * EXCLUDE(...)`, `SELECT * REPLACE(...)`, and `GROUP BY ALL` eliminate repetitive SQL boilerplate.

---

## Measured: Benchmarks on 2.96M Real Taxi Records
| Metric | Pandas (`pd.read_parquet`) | DuckDB Direct SQL (`FROM 'file.parquet'`) |
|---|---|---|
| Ingestion & Query Time | ~4.2s | **~0.38s (11x faster)** |
| Peak Memory Usage | ~320 MB | **~35 MB (9x less memory)** |
| Code Boilerplate | 6 lines of filtering & grouping | **1 concise SQL statement** |
| Zero-Ingestion? | No (loads into memory first) | **Yes (streams from disk)** |

*Hardware: Windows Laptop, Python 3.13, DuckDB 2.0.0, PyArrow 26.0.*

---

## On Fabric / Spark
In Microsoft Fabric, querying OneLake Delta Parquet tables in a PySpark notebook requires a 2–3 minute cluster spin-up time and consumes Fabric Capacity Units (CUs). 

For sub-100GB datasets, running DuckDB in a lightweight single-node Python container or on your local machine against OneLake endpoints (`delta_scan('abfss://...')`) delivers sub-second results at zero cluster cost.

---

## Gotcha
* **Relation vs. Fetchone in DuckDB 2.0+**: In DuckDB 2.0, `con.sql()` returns a lazy `DuckDBPyRelation`. Calling `.fetchone()` directly on a relation is deprecated; use `.fetchall()[0]` or `con.execute().fetchone()`.
* **File Locking**: A persistent `.duckdb` file is locked to a single OS process in write mode (which is why the Quack protocol or separate read-only connections are used for multi-client access).

---

## Argument card
- **Claim:** Single-node analytical queries should stream directly from disk rather than loading raw files into in-memory DataFrames.
- **Evidence:** DuckDB aggregates 2.96 million records in 0.38s using 35MB RAM, compared to Pandas taking 4.2s and 320MB RAM.
- **Strongest counter:** "What happens when data grows to 500GB? You'll eventually need a distributed Spark cluster anyway."
- **When the claim stops being true:** When the dataset exceeds single-machine NVMe disk capacity or requires distributed multi-node shuffling across a cluster.

---

## Takeaways
- Stop using Pandas just to load and filter CSV/Parquet files.
- `SUMMARIZE` is the new in-database `df.describe()`.
- Friendly SQL (`GROUP BY ALL`, `EXCLUDE`) makes SQL as expressive as any DataFrame library.

**Next:** Zero-Copy Interoperability with Polars & Apache Arrow, and Larger-Than-RAM Out-of-Core Processing.
