# 🦆 DuckDB Mastery for the Single-Node Data Engineer

Welcome to your structured **5-Week DuckDB Learning Journey**! 

As a data engineer with strong foundations in Python, Pandas, SQL, and Polars, this repository is designed to bridge your single-node analytics skills to the modern data stack (and pave the way toward PySpark, Parquet lakehouses, and Delta Lake).

---

## 📌 Pinned Foundational Reading
* **[Tabular Database Systems (TaDa Course)](https://duckdb.org/library/tabular-database-systems/)**: The open university textbook & course by Prof. Dr. Torsten Grust & DuckDB Labs covering RDBMS fundamentals, memory hierarchies, columnar engines, and Parquet data layout using DuckDB.
* **[Full References & Official Docs Mapping](./REFERENCES.md)**: Detailed mapping of the official DuckDB SQL documentation tree (Friendly SQL, Statements, Query Syntax, Data Types, Functions, Expressions, Meta Queries) to each notebook.
* **[DuckDB Dedicated SQL Guide](./DUCKDB_DEDICATED_SQL_GUIDE.md)**: Direct cheatsheet of dialect-specific SQL features (`COLUMNS(*)`, `EXCLUDE`, `REPLACE`, `GROUP BY ALL`, `QUALIFY`, `ASOF JOIN`, `SUMMARIZE`, `PIVOT`).

---

## 🗺️ 5-Week Roadmap Overview

| Week | Focus Area | Key Concepts | Target Kaggle / Public Dataset | Deliverable |
| :--- | :--- | :--- | :--- | :--- |
| **Week 1** | **Core Architecture & Direct Querying** | Vectorized execution engine, Columnar storage, `:memory:` vs disk, Direct querying of CSV/Parquet/JSON without ingestion, CLI basics | [Spotify Most Streamed Songs 2023](https://www.kaggle.com/datasets/nelgiriyewithana/top-spotify-songs-2023) or [NYC TLC Yellow Taxi](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) | 2 Notebooks + Blog Draft 1 |
| **Week 2** | **Zero-Copy Interoperability & Out-of-Core Processing** | Apache Arrow standard, zero-copy interop with Polars & Pandas, streaming execution, `SET max_memory`, disk spilling | [US Accidents (2016-2023)](https://www.kaggle.com/datasets/sobhanmohammadpour/us-accidents-2016-2023) (~3GB CSV) | 2 Notebooks + Blog Draft 2 |
| **Week 3** | **Modern SQL & Semi-Structured Data** | Friendly SQL (`EXCLUDE`, `REPLACE`, `GROUP BY ALL`), `QUALIFY`, `PIVOT`/`UNPIVOT`, native `STRUCT`, `LIST`, `MAP`, JSON unnesting | [Brazilian E-Commerce (Olist)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | 2 Notebooks + Blog Draft 3 |
| **Week 4** | **The Single-Node Lakehouse (Parquet & Delta Lake)** | Hive partitioning, metadata scanning & row group pruning, `delta` & `iceberg` extensions, `httpfs` for remote/S3 querying | Partitioned NYC Taxi Parquet or Delta Table | 2 Notebooks + Blog Draft 4 |
| **Week 5** | **Analytics Engineering & Production Pipelines** | `dbt-duckdb`, data modeling (staging/marts), query profiling (`EXPLAIN ANALYZE`), MotherDuck hybrid execution, Capstone project | Capstone E-Commerce or Financial Dataset | Capstone Project + Final Blog |

---

## 🛠️ DuckDB Ecosystem: Is it just a Python package?

**No!** DuckDB is a standalone, in-process columnar analytical database management system (DBMS) written in C++. The Python library is just one interface.

```
                      ┌───────────────────────────────────────────┐
                      │             DUCKDB ECOSYSTEM              │
                      └───────────────────────────────────────────┘
                                           │
         ┌──────────────────┬──────────────┴─────┬──────────────────┐
         ▼                  ▼                    ▼                  ▼
   [Interfaces]       [Extensions]         [Zero-Copy Glue]   [Analytics Stack]
   • Python API       • httpfs (S3/HTTP)   • Apache Arrow     • dbt-duckdb
   • DuckDB CLI       • delta (Delta Lake) • Polars (.pl())   • MotherDuck (Cloud)
   • Harlequin (TUI)  • iceberg            • Pandas (.df())   • Evidence.dev / Rill
   • WebAssembly      • spatial (PostGIS)  • PySpark Compat   • Ibis Framework
   • DBeaver / IDEs   • postgres_scanner   • PyCapsule stream • SQLMesh
```

### Why this is your single-node superpower:
1. **Zero ETL Overhead**: You don't load data into a warehouse before querying. DuckDB queries files in place.
2. **Larger-Than-RAM (Out-of-Core)**: Query 50GB on an 8GB or 16GB laptop without `MemoryError` / OOM crashes.
3. **Zero-Copy Interop**: Execute SQL on a Polars DataFrame, transform with DuckDB, output back to Arrow without copying memory.
4. **Bridge to PySpark & Delta**: Master Parquet statistics, dictionary encoding, and Delta transaction logs locally on your laptop before paying for Spark clusters.

---

## 📁 Repository Structure

```
duckdb_learning/
├── README.md                                  <-- You are here
├── 00_plan/                                   <-- Environment, Roadmap, Templates & Cover Generator
│   ├── setup.md                               # Local env (uv, .venv) vs Microsoft Fabric setup
│   ├── roadmap.md                             # 5-Week syllabus & DuckDB Docs SQL navigation map
│   ├── post_template.md                       # Battle-tested Medium/LinkedIn post template
│   ├── tracker.csv                            # Progress tracking matrix
│   ├── covers.json                            # Cover image metadata (titles, points, chips)
│   └── make_cover.py                          # SVG cover generator (1400x788)
├── assets/                                    # Generated 1400x788 cover SVGs for blog posts
│   ├── intro/cover.svg
│   ├── week_01/cover.svg
│   └── ...
├── data/                                      <-- Datasets (ignored in git)
│   ├── raw/yellow_tripdata_2024_01.parquet    # Real 2.96M NYC Taxi records
│   └── processed/
├── week_01_core_architecture/                 <-- Week 1: Architecture & Direct File Queries
│   ├── README.md
│   ├── 01_in_memory_vs_persistent_db.ipynb
│   ├── 02_querying_raw_files.ipynb
│   └── blog_draft_week_01.md
├── week_02_interop_and_out_of_core/           <-- Week 2: Polars/Arrow Interop & Spill-to-Disk
│   ├── README.md
│   ├── 01_zero_copy_polars_arrow_duckdb.ipynb
│   ├── 02_spill_to_disk_out_of_core.ipynb
│   └── blog_draft_week_02.md
├── week_03_advanced_sql_and_nested_types/     <-- Week 3: Modern SQL & Structs/Lists/JSON
│   ├── README.md
│   ├── 01_modern_sql_ergonomics.ipynb
│   ├── 02_nested_data_and_json.ipynb
│   └── blog_draft_week_03.md
├── week_04_lakehouse_parquet_delta_iceberg/   <-- Week 4: Hive Parquet & Delta Lake
│   ├── README.md
│   ├── 01_parquet_hive_partitioning.ipynb
│   ├── 02_delta_lake_and_cloud_storage.ipynb
│   └── blog_draft_week_04.md
└── week_05_dbt_motherduck_capstone/           <-- Week 5: dbt-duckdb & Micro-Pipelines
    ├── README.md
    ├── 01_dbt_duckdb_micro_pipeline.ipynb
    ├── 02_motherduck_and_capstone.ipynb
    └── blog_draft_week_05.md
```

---

## ✍️ How to Use the Weekly Blog Posts
Each week contains a pre-structured `blog_draft_week_XX.md`. As you solve exercises and discover nuances:
1. Capture performance benchmarks (e.g., Pandas vs DuckDB time and memory).
2. Record your "aha!" moments and code snippets.
3. Polish and publish to **Medium**, **Substack**, or **LinkedIn** to build your public data engineering portfolio!
