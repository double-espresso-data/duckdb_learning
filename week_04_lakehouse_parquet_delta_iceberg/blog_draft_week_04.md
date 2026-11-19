# The Single-Node Lakehouse: Querying Parquet and Delta Lake with DuckDB Before Spinning Up Spark

*Author: Double Espresso*  
*Series: The Single-Node Data Engineer's Guide to DuckDB (Part 4/5)*

---

## The Hook: Do You Really Need a 5-Node Spark Cluster?
When data engineers hear "Data Lakehouse", "Parquet Partitioning", and "Delta Lake", the immediate assumption is:
> *"Time to spin up AWS EMR, Databricks, or a distributed PySpark cluster."*

For hundreds of production workloads (sub-terabyte data, ad-hoc queries, reporting datasets), a Spark cluster introduces enormous overhead: JVM warm-up, cluster boot times, network serialization, and steep cloud costs.

In Week 4 of my DuckDB deep dive, I built a **single-node lakehouse** that queries partitioned Parquet and Delta tables in milliseconds right from my laptop.

---

## What Makes Parquet So Powerful with DuckDB?
1. **Row Group Metadata & Statistics**: Parquet files store min/max values for every chunk of rows. When you run `WHERE order_date >= '2026-01-01'`, DuckDB skips non-matching row groups without decompressing them.
2. **Hive-Style Partitioning**: DuckDB natively scans directory hierarchies:
```sql
SELECT 
    country,
    SUM(sale_amount) AS total_revenue
FROM read_parquet('data/processed/sales/**/*.parquet', hive_partitioning = true)
WHERE year = 2026
GROUP BY country;
```
DuckDB prunes entire directory branches from the query plan before reading a single byte.

---

## Delta Lake Without the JVM
Using the `delta` extension, DuckDB reads the Delta transaction log (`_delta_log/000000.json`) natively in C++:
- ACID table guarantees on single node
- Reading Delta tables created by PySpark or Delta-rs
- Zero Spark or Java installation required!

---

## The Bridge to PySpark
As I prepare to learn PySpark and Delta Lake at scale:
- DuckDB taught me **why** partitioning strategies matter.
- I understand file layouts, metadata pruning, and columnar compression locally.
- When I transition to distributed Spark, the mental model is identical—only the compute scaling changes.

---

## Next Up in Week 5 (The Capstone)
Next week, we conclude the series: setting up **`dbt-duckdb`** for local ELT modeling, exploring **MotherDuck** (serverless cloud DuckDB), and building an end-to-end data pipeline!
