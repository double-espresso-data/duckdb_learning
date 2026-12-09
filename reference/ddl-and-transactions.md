# DDL & transactions: how much you need 
For people who mostly write DML (`SELECT` / `INSERT` / `UPDATE`). In a lakehouse setup DuckDB **reads and transforms**, while **delta-rs or Spark own the Delta tables**. So the DDL you need is mostly about *naming intermediate results* and *writing files*, not designing a database schema.

| Tier | What | Why you need it | Taught in |
|---|---|---|---|
| **Must** | `CREATE [OR REPLACE] VIEW` | name a query over files (`trips_raw`, `flagged`); zero data stored | 00 |
| **Must** | `CREATE [OR REPLACE] TABLE … AS SELECT` (CTAS), `CREATE TEMP TABLE` | materialise an intermediate result once, reuse it many times (view vs table trade-off) | 00a, 01 |
| **Must** | autocommit vs `begin()` / `commit()` / `rollback()` | know what is saved when; make multi-step work all-or-nothing | 00a, 07 |
| **Must** | `COPY (SELECT …) TO 'file.parquet' (FORMAT parquet, …)` | how DuckDB *writes* in a pipeline (files, then delta-rs) | 01, 04 |
| **Should** | `CREATE MACRO` | reusable SQL expressions (= Polars functions returning `pl.Expr`) | 01 |
| **Should** | `ATTACH` / `DETACH`, persistent `.duckdb` file, `CHECKPOINT` | local cache / scratch DB between notebook runs; read other DBs | 00a, 05 |
| **Should** | `SET` / `RESET` (`memory_limit`, `threads`, `temp_directory`) | session settings, not schema, but written like DDL | 05 |
| **Should** | `CREATE SCHEMA`, `DROP … IF EXISTS`, `DESCRIBE`, `information_schema` | tidy and inspect the scratch DB | 01 |
| **Know it exists** | `ALTER TABLE` (add/rename column), `CREATE TYPE … AS ENUM`, `CREATE SEQUENCE` | occasional; look up when needed | — |
| **Know it exists** | constraints (`PRIMARY KEY`, `UNIQUE`, `CHECK`, `NOT NULL`) and ART indexes | DuckDB enforces them, but they slow bulk loads; in a lakehouse, data quality is usually checked in the job instead | 07 (one DQ comparison) |
| **Skip** | DuckDB as the *writer* of Delta tables | let delta-rs (or Spark) write and maintain them | — |

**Nuances worth remembering:**
- The Python connection is in **autocommit mode**: without `begin()`, every statement is its own transaction, committed as soon as it succeeds. That's why the `CREATE` + `INSERT` cell needs no `commit()`.
- So a multi-statement `execute("CREATE …; INSERT …;")` is **not** all-or-nothing: if the `INSERT` fails, the `CREATE` is probably already saved 🔬. Wrap related steps in `begin()`/`commit()` to make them atomic.
- Inside `begin()`, changes are visible to the same connection only; another connection (`connection.cursor()`) sees the old data until `commit()` 🔬.
- DDL is transactional in DuckDB (a `CREATE TABLE` inside `begin()` disappears on `rollback()`), unlike MySQL/Oracle, which silently commit on DDL.
- Spark/Delta have **no** multi-statement transactions: each write is one atomic commit in the Delta log. "All or nothing across steps" there needs a design (staging table + swap, `replaceWhere`).
- `SELECT error('msg')` is the reliable way to simulate a failure in a test; catch `duckdb.Error`, not bare `Exception`.


The two 🔬 claims have test cells in `modules/01_core_transforms/` → section 10. Module numbers refer to `modules/NN_<topic>/`.
