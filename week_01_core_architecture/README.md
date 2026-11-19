# Week 1: Core Architecture, Engine Internals & Direct Querying

## 🎯 Learning Objectives
1. Understand DuckDB's columnar storage and vectorized execution engine (Morsel-driven parallelism).
2. Learn the difference between in-memory (`:memory:`) and persistent on-disk (`.duckdb`) databases.
3. Master querying raw CSV, JSON, and Parquet files directly using SQL **without ingesting them**.
4. Learn schema inference, projection pushdown, and globbing multiple files (`*.parquet`).

## 📊 Recommended Kaggle Datasets
- **Spotify Most Streamed Songs 2023**: [Kaggle Link](https://www.kaggle.com/datasets/nelgiriyewithana/top-spotify-songs-2023) (Compact CSV with string/numeric edge cases).
- **NYC Yellow Taxi Sample**: [TLC Trip Records](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) (Download 1-2 monthly Parquet files ~50MB each).

## 📓 Notebooks in this Folder
- `01_in_memory_vs_persistent_db.ipynb`: Connecting, DDL, views, persistence, tables vs views.
- `02_querying_raw_files.ipynb`: `read_csv_auto`, `read_parquet`, globs, schema detection, speed benchmarks.

## ✍️ Weekly Deliverable
Fill out `blog_draft_week_01.md` with your benchmarks and publish it as Part 1 of your DuckDB journey!
