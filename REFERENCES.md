# 📌 Pinned References & DuckDB Library

This document compiles foundational reading, academic courses, official documentation sections, and benchmark datasets for your DuckDB learning journey.

---

## 🏛️ Foundational Database Systems Reading

### [1. Tabular Database Systems (TaDa Course)](https://duckdb.org/library/tabular-database-systems/)
* **Authors:** Prof. Dr. Torsten Grust (Database Research Group, University of Tübingen) & DuckDB Labs
* **Why read this:** An open educational resource and university lecture series using DuckDB as the foundational engine to teach contemporary relational database systems, columnar storage, and physical data access.
* **Key Chapters to Explore:**
  1. *Tabular Data and Database Systems* (Relational model vs dataframes)
  2. *Tabular Data in CSV Files* (Parsing mechanics & dialect detection)
  3. *Reading Data at the Speed of Light Memory* (Vectorized execution & memory hierarchy)
  4. *Columnar Table Storage* (Why columnar beats row-oriented for analytics)
  5. *Database-External Data in Parquet Files* (Metadata, dictionary encoding, statistics)
  6. *The Structured Query Language (SQL) & Grouping/Aggregation*
* **Companion Course:** *Design and Implementation of DuckDB Internals (DiDi)* — deep dives into the C++ query planner, morsel-driven parallelism, and optimizer.

---

## 📖 DuckDB Official SQL Reference (Sidebar Mapping)

Below is the complete mapping of the DuckDB Docs SQL navigation tree to your practical learning modules:

| Docs Section | Key Features / Topics | Where Practiced in This Repo |
| :--- | :--- | :--- |
| **Friendly SQL** | `EXCLUDE`, `REPLACE`, `COLUMNS('regex')`, `GROUP BY ALL`, `ORDER BY ALL`, lateral aliases, trailing commas | [Week 1.2](week_01_core_architecture/02_querying_raw_files.ipynb) & [Week 3.1](week_03_advanced_sql_and_nested_types/01_modern_sql_ergonomics.ipynb) |
| **Statements** | `ATTACH`, `DETACH`, `COPY ... TO ... (FORMAT PARQUET)`, `CREATE TABLE/VIEW`, `CHECKPOINT`, `PRAGMA` | [Week 1.1](week_01_core_architecture/01_in_memory_vs_persistent_db.ipynb) & [Week 4.1](week_04_lakehouse_parquet_delta_iceberg/01_parquet_hive_partitioning.ipynb) |
| **Query Syntax** | `FROM`-first, `QUALIFY`, `PIVOT`, `UNPIVOT`, `SAMPLE`, `ASOF JOIN`, `POSITIONAL JOIN`, `VALUES` | [Week 1.2](week_01_core_architecture/02_querying_raw_files.ipynb) & [DUCKDB_DEDICATED_SQL_GUIDE.md](DUCKDB_DEDICATED_SQL_GUIDE.md) |
| **Data Types** | `STRUCT`, `LIST`, `MAP`, `UNION`, `DECIMAL`, `HUGEINT` (128-bit), `TIMESTAMP_TZ`, `BLOB`, `UUID` | [Week 3.2](week_03_advanced_sql_and_nested_types/02_nested_data_and_json.ipynb) |
| **Functions** | Aggregates, Window (`row_number`, `dense_rank`), List lambdas, Native JSON (`->`, `->>`), Date/Time | [Week 3.1](week_03_advanced_sql_and_nested_types/01_modern_sql_ergonomics.ipynb) & [Week 3.2](week_03_advanced_sql_and_nested_types/02_nested_data_and_json.ipynb) |
| **Expressions** | Lambdas (`x -> x + 1`), Subqueries, `CASE`, `list_transform`, `list_filter` | [Week 3.2](week_03_advanced_sql_and_nested_types/02_nested_data_and_json.ipynb) |
| **Meta Queries** | `information_schema`, `duckdb_tables()`, `duckdb_settings()`, `duckdb_extensions()` | [Week 2.2](week_02_interop_and_out_of_core/02_spill_to_disk_out_of_core.ipynb) & [Week 5.2](week_05_dbt_motherduck_capstone/02_motherduck_and_capstone.ipynb) |
| **Constraints & Indexes** | `PRIMARY KEY`, `FOREIGN KEY`, `CHECK`, `UNIQUE`, ART indexes | [Week 5.1](week_05_dbt_motherduck_capstone/01_dbt_duckdb_micro_pipeline.ipynb) |
| **Dialect & Parser** | PostgreSQL compatibility, order preservation rules, PEG parser mechanics | [Week 1.1](week_01_core_architecture/01_in_memory_vs_persistent_db.ipynb) |

---

## 📊 Datasets

1. **NYC Yellow Taxi Records (Real 3M Rows Parquet)**:
   - Local path: `duckdb_learning/data/raw/yellow_tripdata_2024_01.parquet` (47.65 MB)
   - Source: [NYC Taxi & Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
2. **Brazilian E-Commerce by Olist (Multi-Table Relational)**:
   - Source: [Kaggle Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (9 tables: orders, items, payments, reviews, customers, products).
