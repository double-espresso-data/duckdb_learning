# Week 5: Analytics Engineering, MotherDuck & The Capstone Pipeline

## 🎯 Learning Objectives
1. Understand **Analytics Engineering** with DuckDB: The power of `dbt-duckdb` for zero-cost local modeling.
2. Design a production-grade data pipeline: Bronze (Raw) -> Silver (Cleaned/Typed) -> Gold (Analytical Marts).
3. Query profiling and performance tuning using `EXPLAIN ANALYZE` and `PRAGMA profiling_mode`.
4. Introduction to **MotherDuck**: Hybrid query execution (combining local laptop data with cloud data).
5. Complete the **Capstone Project** and publish your final portfolio blog post.

## 📊 Recommended Capstone Datasets
- **Olist E-Commerce Full Relational Pipeline** or **Financial Crypto / Stock Trades Dataset**.
- Goal: Ingest raw files -> clean & deduplicate -> model dimensional star schema -> output Parquet marts.

## 📓 Notebooks in this Folder
- `01_dbt_duckdb_micro_pipeline.ipynb`: Structuring modular transformation pipelines and staging/marts patterns.
- `02_motherduck_and_capstone.ipynb`: End-to-end pipeline implementation, query profiling, and MotherDuck hybrid architecture.

## ✍️ Weekly Deliverable
Fill out `blog_draft_week_05.md` to wrap up your 5-part Medium series!
