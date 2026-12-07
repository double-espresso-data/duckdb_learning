# Environment Setup

Two environments, used for different jobs:

| | Local (Laptop) | Microsoft Fabric |
|---|---|---|
| **Used in** | Weeks 1–5 (all notebooks, benchmarks, and local experiments) | Weeks 4–5 (Lakehouse validation, OneLake Delta tables, PySpark comparison) |
| **Engines** | DuckDB (2.0.0), Polars (2.1.0), PyArrow (26.0), delta-rs (`deltalake` 1.6.6), Pandas | Python notebooks (DuckDB, delta-rs, Polars), Spark notebooks, OneLake Direct Lake |
| **Why** | Free, instant execution, zero cluster spin-up, zero Capacity Unit (CU) consumption | The enterprise production target: OneLake storage, shared capacity, Fabric lakehouse tables |

Always record engine versions at the top of every notebook and blog draft:
```python
import duckdb, polars, pyarrow, deltalake
print(f"DuckDB: {duckdb.__version__} | Polars: {polars.__version__} | DeltaLake: {deltalake.__version__}")
```

---

## 1. Local Environment

### Python Project with `uv`
The virtual environment is isolated directly inside `duckdb_learning/`.

To activate or run commands:
```powershell
cd duckdb_learning
uv sync
.venv\Scripts\activate
```

Verify installed packages:
```powershell
uv run python -c "import duckdb, polars, pyarrow, deltalake, pandas; print('DuckDB:', duckdb.__version__, '| Polars:', polars.__version__, '| DeltaLake:', deltalake.__version__)"
```

### Kernel Selection in VS Code / Cursor
When opening any `.ipynb` notebook:
1. Click **Select Kernel** at top-right.
2. Choose **Python Environments...** → `duckdb_learning\.venv\Scripts\python.exe`.

### Where Local Data & Databases Live
```
duckdb_learning/
├── data/
│   ├── raw/                  # git-ignored; real datasets (NYC Taxi Parquet, Olist CSVs)
│   └── processed/            # git-ignored; exported Parquet partitions & Delta tables
└── *.duckdb                  # git-ignored; local persistent databases
```
Delete and recreate freely. Nothing in `data/processed/` or `*.duckdb` is precious.

---

## 2. Real Datasets

| Dataset | Format & Size | Location | What It Tests |
|---|---|---|---|
| **NYC Yellow Taxi (Jan 2024)** | Parquet (47.65 MB, **2,964,624 rows**) | `data/raw/yellow_tripdata_2024_01.parquet` | `SUMMARIZE`, projection pushdown, dynamic `COLUMNS('regex')`, `PIVOT`, `QUALIFY` |
| **Brazilian E-Commerce (Olist)** | Relational CSV (9 tables, ~100k orders) | `data/raw/olist/` (from Kaggle) | Multi-table joins, `ASOF JOIN`, customer review timestamps, Hive partitioning |

---

## 3. Microsoft Fabric Connection (Weeks 4–5)
DuckDB queries Fabric OneLake Delta tables directly over the network:
```python
import duckdb

con = duckdb.connect()
con.execute("INSTALL azure; LOAD azure;")
con.execute("INSTALL delta; LOAD delta;")
con.execute("CREATE SECRET (TYPE AZURE, PROVIDER AZURE_CLI);")

# Query OneLake Delta table without spinning up a Fabric Spark cluster:
con.sql("SELECT * FROM delta_scan('abfss://workspace@onelake.dfs.fabric.microsoft.com/lakehouse.Lakehouse/Tables/my_table')").show()
```

---

## 4. Fast SQL Authoring Tools (Option A: `jupysql` + Option D: `harlequin`)

### Install in `duckdb_learning/.venv`
```powershell
cd duckdb_learning
uv add jupysql duckdb-engine harlequin
```

### Option A: `%%sql` Cells Inside Jupyter (`jupysql`)
Load the extension at the top of a notebook:
```python
%load_ext sql
%sql duckdb://
# Or connect to a persistent file: %sql duckdb:///analytics.duckdb
```
Write highlighted SQL cells (and optionally save results into a Python variable with `<<`):
```sql
%%sql taxi_summary <<
FROM '../data/raw/yellow_tripdata_2024_01.parquet'
SELECT VendorID, COUNT(*) AS trips, ROUND(AVG(trip_distance), 2) AS avg_dist
WHERE VendorID IS NOT NULL
GROUP BY ALL;
```

### Option D: `harlequin` Terminal SQL IDE (Live Autocomplete)
Launch inside Antigravity's integrated terminal (`duckdb_learning/`):
```powershell
# In-memory mode (best for querying raw Parquet/CSV files)
uv run harlequin

# Persistent database mode
uv run harlequin analytics.duckdb

# Read-only mode (avoids write lock conflicts)
uv run harlequin -r analytics.duckdb
```

> **File Lock Gotcha:** DuckDB allows only **one** read-write connection per `.duckdb` file. Close `con.close()` in your notebook before opening the same `.duckdb` file for writing in `harlequin` or `%sql`.
