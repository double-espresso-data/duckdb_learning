# Week 4: The Single-Node Lakehouse: Parquet, Delta Lake & Cloud Storage

## 🎯 Learning Objectives
1. Deep-dive into Parquet storage format: Row groups, column chunks, dictionary encoding, and statistics.
2. Master Hive-style partitioning (`year=2026/month=03/data.parquet`) and partition pruning.
3. Understand DuckDB's extension manager: Install and load `delta`, `iceberg`, and `httpfs`.
4. Query Delta Lake transaction logs and perform time-travel queries without running Spark.
5. Connect to cloud storage (S3 / MinIO / HTTP) for remote analytical queries.

## 📊 Recommended Kaggle / Public Datasets
- **NYC TLC Yellow Taxi Parquet**: Download multiple monthly files to test partitioned queries.
- **Delta Lake Table**: Generate a real Delta table using Python's `deltalake` library and query with DuckDB.

## 📓 Notebooks in this Folder
- `01_parquet_hive_partitioning.ipynb`: Creating partitioned datasets, partition elimination, metadata inspection.
- `02_delta_lake_and_cloud_storage.ipynb`: Delta Lake extension, time-travel, ACID log, `httpfs` remote queries.

## ✍️ Weekly Deliverable
Fill out `blog_draft_week_04.md` and publish Part 4!
