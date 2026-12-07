> ⚠️ **Superseded 2026-12-07 by [`../LEARNING-PLAN.md`](../LEARNING-PLAN.md)** (module-based plan aligned with the Spark lab). Kept for reference; the week folders are mapped to modules there.

# 🦆 DuckDB Mastery: 5-Week Roadmap & Curriculum

This roadmap is designed for single-node data engineers transitioning toward Lakehouse architectures (Parquet, Delta Lake, Microsoft Fabric OneLake, and PySpark).

---

## 🗺️ High-Level Schedule

```
Week 1: Core Architecture & Direct File Querying (Zero-Ingestion)
   │
   ▼
Week 2: The Single-Node Stack: Zero-Copy Arrow, Polars Interop & Out-of-Core Spill-to-Disk
   │
   ▼
Week 3: Modern SQL Masterclass: Friendly SQL, Nested Types (STRUCT/LIST), & Lambdas
   │
   ▼
Week 4: The Single-Node Lakehouse: Parquet Partitioning, Delta Lake ACID Logs, & OneLake
   │
   ▼
Week 5: Analytics Engineering & Production Pipelines: dbt-duckdb, Profiling, & Capstone
```

---

## 📖 Alignment with Official DuckDB SQL Reference

Every section in the official DuckDB SQL reference manual maps directly to hands-on exercises across the 5 weeks:

| Docs Section | Specific Operations Covered | Practiced In |
| :--- | :--- | :--- |
| **Friendly SQL** | `EXCLUDE`, `REPLACE`, `GROUP BY ALL`, `ORDER BY ALL`, Lateral aliases, Trailing commas | Week 1 & Week 3 |
| **Statements** | `ATTACH`, `DETACH`, `COPY ... (FORMAT PARQUET, PARTITION_BY)`, `CREATE VIEW/TABLE`, `PRAGMA` | Week 1 & Week 4 |
| **Query Syntax** | `FROM`-first, `QUALIFY`, `PIVOT`, `UNPIVOT`, `SAMPLE`, `ASOF JOIN`, `POSITIONAL JOIN`, `VALUES` | Week 1 & Week 3 |
| **Data Types** | `STRUCT`, `LIST`, `MAP`, `UNION`, `DECIMAL`, `HUGEINT`, `TIMESTAMP_TZ`, `UUID` | Week 3 |
| **Functions** | Aggregates, Window (`row_number`, `dense_rank`), List lambdas, Native JSON (`->`, `->>`), Date/Time | Week 3 |
| **Expressions** | Lambdas (`x -> x * 1.1`), Subqueries, `CASE`, `list_transform`, `list_filter` | Week 3 |
| **Meta Queries** | `duckdb_settings()`, `information_schema`, `parquet_metadata()`, `EXPLAIN ANALYZE` profiling | Week 2 & Week 5 |
| **Constraints & Indexes** | `PRIMARY KEY`, `FOREIGN KEY`, `CHECK`, ART indexes | Week 5 |

---

## 📅 Detailed Week-by-Week Syllabus

### Week 1: Core Architecture & Direct File Queries (Zero-Ingestion)
* **Goal:** Stop loading entire files into memory; query CSV/Parquet directly in-place.
* **Concepts:** Vectorized execution (morsels of 2048 tuples), Columnar layout, in-memory (`:memory:`) vs persistent (`.duckdb`), `read_parquet()`, `read_csv_auto()`, Projection pushdown, `SUMMARIZE`.
* **Dataset:** NYC Yellow Taxi (Jan 2024, 2.96M rows Parquet).
* **Notebooks:**
  - `week_01_core_architecture/01_in_memory_vs_persistent_db.ipynb`
  - `week_01_core_architecture/02_querying_raw_files.ipynb`
* **Deliverable:** Blog Post 1 + Cover SVG (`assets/week_01/cover.svg`).

### Week 2: Zero-Copy Interop & Out-of-Core Processing
* **Goal:** Build the unified single-node stack (DuckDB + Polars + PyArrow) and process datasets larger than RAM.
* **Concepts:** Apache Arrow C Data interface, PyCapsule zero-copy exchange, executing SQL directly on Polars DataFrames (`SELECT * FROM pl_df`), memory caps (`SET max_memory`), disk spilling (`temp_directory`), streaming record batches.
* **Dataset:** 10M row synthetic benchmark + US Accidents / NYC Taxi.
* **Notebooks:**
  - `week_02_interop_and_out_of_core/01_zero_copy_polars_arrow_duckdb.ipynb`
  - `week_02_interop_and_out_of_core/02_spill_to_disk_out_of_core.ipynb`
* **Deliverable:** Blog Post 2 + Cover SVG (`assets/week_02/cover.svg`).

### Week 3: Modern SQL & Complex Nested Types
* **Goal:** Eliminate boilerplate SQL and handle hierarchical JSON/Structs in pure SQL.
* **Concepts:** Dynamic regex with `COLUMNS('^(fare|tip)_.*')`, `QUALIFY`, `PIVOT`/`UNPIVOT`, `LIST` comprehensions (`list_transform`), `STRUCT` dot-notation, native JSON path operators (`->`, `->>`), `UNNEST`.
* **Dataset:** Brazilian E-Commerce (Olist) + JSON event logs.
* **Notebooks:**
  - `week_03_advanced_sql_and_nested_types/01_modern_sql_ergonomics.ipynb`
  - `week_03_advanced_sql_and_nested_types/02_nested_data_and_json.ipynb`
* **Deliverable:** Blog Post 3 + Cover SVG (`assets/week_03/cover.svg`).

### Week 4: The Single-Node Lakehouse (Parquet & Delta Lake)
* **Goal:** Understand lakehouse storage mechanics locally before spinning up PySpark clusters.
* **Concepts:** Hive partitioning (`year=YYYY/month=MM/`), partition elimination, Parquet statistics and row-group skipping, DuckDB `delta` extension (`delta_scan`), time-travel queries on Delta ACID logs, connecting to cloud storage (`httpfs`, `azure`, OneLake).
* **Dataset:** Hive-partitioned Taxi Parquet + Local Delta Table generated via `deltalake`.
* **Notebooks:**
  - `week_04_lakehouse_parquet_delta_iceberg/01_parquet_hive_partitioning.ipynb`
  - `week_04_lakehouse_parquet_delta_iceberg/02_delta_lake_and_cloud_storage.ipynb`
* **Deliverable:** Blog Post 4 + Cover SVG (`assets/week_04/cover.svg`).

### Week 5: Analytics Engineering & Production Pipelines
* **Goal:** Productionize transformations using staging/marts architectures and profile query bottlenecks.
* **Concepts:** `dbt-duckdb` local ELT workflow, Bronze/Silver/Gold layers, query profiling with `EXPLAIN ANALYZE` operator trees, MotherDuck serverless cloud hybrid queries, Capstone pipeline execution.
* **Dataset:** Full multi-table Olist relational e-commerce pipeline.
* **Notebooks:**
  - `week_05_dbt_motherduck_capstone/01_dbt_duckdb_micro_pipeline.ipynb`
  - `week_05_dbt_motherduck_capstone/02_motherduck_and_capstone.ipynb`
* **Deliverable:** Capstone Pipeline + Final Blog Post 5 + Cover SVG (`assets/week_05/cover.svg`).
