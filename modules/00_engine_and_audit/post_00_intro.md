<!-- DRAFT for author review — 2026-12-09. Numbers come from the week 1 runs (DuckDB 2.0.0, Polars 2.1.0, pandas 3.1.1, yellow taxi 2024-01, 2,964,624 rows). Check every line marked TODO before publishing. -->

# Part 0 — DuckDB for the Single-Node Data Engineer: why I'm learning it, and how

![Series intro cover](../../assets/intro/cover.png)

*DuckDB for the Single-Node Data Engineer · Series intro*

---

## The problem
Most of my data jobs are small. A few hundred megabytes, sometimes a few gigabytes, read from Parquet or CSV, cleaned, joined, aggregated and written back. For years the default tool was pandas: load the whole file into memory, then work on it. Polars fixed most of the speed and memory pain for me. But a lot of the transformation logic my team writes is naturally SQL, and the usual answer to "where do I run SQL?" is a database server, a cloud warehouse, or a Spark cluster. All of them are heavy for a 300 MB file.

DuckDB's claim is that you need none of them: **analytical SQL as a library**, running inside your Python process, straight on the files. This series is me testing that claim properly, as a data engineer who already knows pandas and Polars well.

---

## What DuckDB is (in one picture)
```text
   your Python process
 ┌────────────────────────────────────────────────┐
 │  import duckdb                                 │
 │  con = duckdb.connect()                        │
 │                                                │
 │   SQL ──► DuckDB engine (columnar, vectorised, │
 │           multi-threaded)                      │
 │              │                                 │
 └──────────────┼─────────────────────────────────┘
                ▼
     Parquet / CSV / JSON files, read in place
     (or a single .duckdb file, if you want one)
```
- **In-process:** no server, no port, no login. `pip install duckdb` and it runs where your code runs, the way SQLite does, but built for analytics instead of transactions.
- **Columnar and vectorised:** it reads only the columns a query needs and processes them in batches of values (vectors of 2,048), using all CPU cores.
- **Files are tables:** `FROM 'trips.parquet'` is a valid query. No load step.
- **Friendly with DataFrames:** it can query a pandas or Polars DataFrame by its variable name, and hand results back as pandas, Polars or Arrow.

---

## A first look on real data
NYC yellow taxi trips, January 2024: one 47.6 MB Parquet file, 2,964,624 rows, 19 columns.

```python
import duckdb
con = duckdb.connect()

con.sql("""
    FROM 'yellow_tripdata_2024_01.parquet'
    SELECT VendorID, COUNT(*) AS trips, AVG(trip_distance) AS avg_distance
    WHERE VendorID IS NOT NULL
    GROUP BY ALL
""").show()
```

| First-look measurement (single run) | Result |
|---|---|
| Same aggregation: pandas `read_parquet` + `groupby` vs DuckDB on the file | 1.457 s vs **0.036 s** |
| Bytes read: `SELECT *` vs two columns (`EXPLAIN ANALYZE`) | 50.0 MB vs **13.2 MB** |

*DuckDB 2.0.0, pandas 3.1.1, Windows laptop (Intel Core i5-1345U (10 cores, 12 threads), 16 GB RAM). Single runs, so treat these as a first look, not a benchmark: the series repeats every comparison properly, with Polars included.*

The second row is the interesting one. DuckDB read about a quarter of the file because Parquet stores each column separately and the query only needed two. That idea, **don't read what you don't need**, comes back in almost every part of this series.

---

## Where DuckDB fits in a lakehouse
I work on Microsoft Fabric, where the tables are Delta tables on OneLake and the heavy engine is Spark. For small and medium jobs, a Python notebook with DuckDB and Polars is much cheaper than starting a Spark session. The split I'm aiming for:

| Job | Tool |
|---|---|
| Read files and tables, clean, join, aggregate in SQL | **DuckDB** |
| The same in a DataFrame API, or glue code around it | **Polars** |
| Write and maintain Delta tables (MERGE, compaction, vacuum) | **delta-rs** (or Spark) |
| Data too big for one machine, or BI-facing gold tables | **Spark** |

DuckDB is the reader and transformer here, not the owner of the tables. Part of this series is finding out where that line really sits.

---

## How this series works
I tried learning DuckDB from a dense five-week plan first, and it didn't work: too many new keywords per notebook, and too little connection to what I already knew. So the series is built differently:

1. **One idea per step.** Every new piece of syntax gets its own small example before it's combined with anything else.
2. **Polars first, then DuckDB.** Each exercise is solved in Polars (which I trust), then in DuckDB SQL, and the notebook checks that both give identical results. A mismatch points at the SQL, not at the data.
3. **Every number is measured.** Versions are stated; nothing is quoted from blog posts. Claims I haven't tested yet are marked as such.
4. **One running dataset.** NYC yellow taxi trips (2026, about 7 million rows for two months), so every part builds on the last.

What the series covers, in order: engine basics and auditing a dataset in place · core transforms from raw to a clean "silver" file · aggregations and window functions · joins and reconciliation · reading and writing files (CSV, JSON, nested data, partitioned Parquet) · working with Polars and Arrow, memory limits and larger-than-memory data · DuckDB vs Polars vs pandas at increasing scale · and finally a small production-style pipeline in a Fabric Python notebook.

---

## Gotcha (already)
`con.sql("…")` is **lazy**: it builds the query but doesn't run it. In a Jupyter notebook it *looks* eager, because displaying the result at the end of a cell runs it. Assign it to a variable and nothing happens until you call `.show()`, `.df()` or `.pl()`. And every display runs the query again from scratch.

A second one, specific to DuckDB 2.0: after `con.execute(...)`, read the **whole** result (`.fetchall()`) before running the next query on the same connection. A half-read result raises `ResourceInUseException`.

---

## Argument card
- **Claim:** For jobs that fit on one machine, analytical SQL doesn't need a server or a cluster: an in-process engine reading the files directly is enough.
- **Evidence:** on 2.96M taxi rows, DuckDB answered a group-by straight from Parquet in 0.036 s and read 13.2 MB instead of 50.0 MB by skipping unused columns (single run, DuckDB 2.0.0).
- **Strongest counter:** "Your data will grow, and then you'll need Spark anyway. Why learn two engines?"
- **When the claim stops being true:** when a job no longer fits one machine's memory and disk even with spilling, when many writers must update the same tables concurrently, or when the platform requires Spark-only table features. Finding that crossover with real numbers is one of the goals of this series.

---

## Takeaways
- DuckDB is analytical SQL as a library: in-process, columnar, and it queries files where they are.
- It complements Polars rather than replacing it; in a lakehouse it reads and transforms, while delta-rs or Spark own the tables.
- This series learns it one idea at a time, Polars-first, with every number measured.

**Next:** engine basics, and auditing 7 million taxi trips without loading them.

<!-- Style rules: every factual claim must trace to a cell output or an EXPLAIN ANALYZE tree; state versions for anything version-dependent; no forward references to part numbers in the body. -->
