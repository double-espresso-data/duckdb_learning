# Week 2: Zero-Copy Interoperability & Out-of-Core Processing

## 🎯 Learning Objectives
1. Understand the **Apache Arrow** standard as the memory format connecting DuckDB, Polars, and Pandas.
2. Query in-memory Python DataFrames (Pandas & Polars) directly using DuckDB SQL without copying data.
3. Convert DuckDB query results directly into `.pl()`, `.df()`, and `.arrow()` zero-copy.
4. Master **Out-of-Core execution**: running queries on datasets larger than RAM using `SET max_memory` and disk spilling.

## 📊 Recommended Kaggle Datasets
- **US Accidents (2016-2023)**: [Kaggle Link](https://www.kaggle.com/datasets/sobhanmohammadpour/us-accidents-2016-2023) (~3GB CSV, 7.7M rows). Great for stressing memory limits.
- Alternatively, generate 10M rows synthetic dataset directly in the notebook!

## 📓 Notebooks in this Folder
- `01_zero_copy_polars_arrow_duckdb.ipynb`: Zero-copy bridge between Polars, Pandas, Arrow, and DuckDB.
- `02_spill_to_disk_out_of_core.ipynb`: Memory constraints, disk spilling, out-of-core aggregations.

## ✍️ Weekly Deliverable
Fill out `blog_draft_week_02.md` and publish Part 2!
