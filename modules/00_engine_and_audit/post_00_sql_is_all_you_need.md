<!-- DRAFT for author review — 2026-12-09. Standalone post: the author's "00", a first try at learning DuckDB.
     Outputs marked "measured" come from the author's week 1 runs on yellow taxi 2024-01 (2,964,624 rows; DuckDB 2.0.0, pandas 3.1.1).
     Section 7 numbers come from 00b_data_audit (yellow taxi 2026-01 + 2026-02, run 2026-12-09); 00b itself is not linked (it is a Polars/Spark cross-check notebook).
     Code links point at the repo layout after the 2026-12-08 restructure: commit + push before publishing. -->

# If you know SQL, you already know most of DuckDB

![If you know SQL, you already know most of DuckDB](../../assets/post_00_sql/cover.png)

*By Double Espresso · a first try at learning DuckDB*

---

## Why I tried it
DuckDB is everywhere in data engineering feeds right now, so I tested it the way I'd test any tool: on a real dataset, with the jobs I actually do. NYC yellow taxi trips, one month, about 3 million rows in a single Parquet file.

The surprise wasn't the speed. It was how little there was to learn. **If you can write `SELECT … FROM … WHERE … GROUP BY`, you can do real data engineering in DuckDB on day one.** What's new is a handful of small extras that remove boilerplate, plus a few Python details.

This post is that handful, condensed: every technique with runnable code and the output I got. The complete notebooks are linked at the end.

*All outputs below: DuckDB 2.0.0, pandas 3.1.1, Python 3.13 on a Windows laptop (Intel Core i5-1345U (10 cores, 12 threads), 16 GB RAM). Data: NYC TLC yellow taxi trip records.*

---

## Setup: two lines, no server
```python
# pip install duckdb
import duckdb
con = duckdb.connect()          # in-memory database inside your Python process
```
No server, no port, no login. Everything below runs inside that `con`.

**Three Python details you need, and that's all:**

| You want to… | Write | Note |
|---|---|---|
| run a query and look at it | `con.sql("…").show()` | `con.sql` is **lazy**: it runs when you show or convert it |
| get a DataFrame | `.pl()` (Polars) · `.arrow()` · `.df()` (pandas) | Polars and Arrow share DuckDB's columnar format, so little or no copying; pandas gets a converted copy |
| change things (`CREATE`, `INSERT`, `SET`) | `con.execute("…")` | runs immediately; read results with `.fetchall()` |

---

## 1. Files are tables
```sql
SELECT VendorID, COUNT(*) AS trips
FROM 'yellow_tripdata_2024_01.parquet'
GROUP BY VendorID;
```
| VendorID | trips |
|---|---|
| 2 | 2,234,632 |
| 1 | 729,732 |
| 6 | 260 |
*measured*

No `CREATE TABLE`, no load step: the path in quotes **is** the table. It works for CSV and JSON too, and for many files at once: `FROM 'data/*.parquet'`, or `read_parquet('data/*.parquet', filename = true)` to get a column saying which file each row came from.

You can even **join two different file types** directly. Here, trips (Parquet) against a small rate-code lookup (CSV). First, the lookup file:
```python
with open("rate_codes.csv", "w") as f:
    f.write("rate_code,description\n1,Standard\n2,JFK Airport\n3,Newark\n")
```
Then the join, no import step for either file:
```sql
SELECT r.description AS rate_type, COUNT(*) AS trip_count, ROUND(AVG(t.total_amount), 2) AS avg_total
FROM 'yellow_tripdata_2024_01.parquet' AS t
JOIN 'rate_codes.csv' AS r ON t.RatecodeID = r.rate_code
GROUP BY ALL
ORDER BY trip_count DESC;
```
| rate_type | trip_count | avg_total |
|---|---|---|
| Standard | 2,663,350 | 23.58 |
| JFK Airport | 98,713 | 89.48 |
| Newark | 7,954 | 108.34 |
*measured*

---

## 2. Look before you query: `DESCRIBE` and `SUMMARIZE`
```sql
DESCRIBE FROM 'yellow_tripdata_2024_01.parquet';    -- column names and types
SUMMARIZE FROM 'yellow_tripdata_2024_01.parquet';   -- min, max, approx. distinct, nulls %, quartiles… per column
```
`SUMMARIZE` is `df.describe()` for every column, straight from the file. It took **2.9 s** on 3M rows *(measured)*, because it computes quantiles and distinct counts for all 19 columns. Not instant, but no load step.

And it immediately found something: the minimum pickup time in the **January 2024** file is **2002-12-31** *(measured)*. Real data is dirty; profile first.

---

## 3. "Friendly SQL": the extras that remove boilerplate
All of these are optional. They just save typing.

```sql
-- FROM first (handy for autocomplete); FROM alone means SELECT *
FROM 'yellow_tripdata_2024_01.parquet' LIMIT 5;

-- every column except a few
SELECT * EXCLUDE (congestion_surcharge, Airport_fee) FROM 'yellow_tripdata_2024_01.parquet';

-- every column, but overwrite some in place
SELECT * REPLACE (ROUND(tip_amount * 1.10, 2) AS tip_amount,
                  CAST(tpep_pickup_datetime AS DATE) AS tpep_pickup_datetime)
FROM 'yellow_tripdata_2024_01.parquet';

-- group by / order by every non-aggregated column, without listing them
SELECT VendorID, payment_type, COUNT(*) AS trips
FROM 'yellow_tripdata_2024_01.parquet'
GROUP BY ALL
ORDER BY ALL;
```

---

## 4. `COLUMNS(…)`: one expression, many columns
`COLUMNS('regex')` expands to every matching column, so one expression becomes many:

```sql
SELECT VendorID, ROUND(AVG(COLUMNS('.*_amount$')), 2)
FROM 'yellow_tripdata_2024_01.parquet'
GROUP BY ALL;
```
| VendorID | fare_amount | tip_amount | tolls_amount | total_amount |
|---|---|---|---|---|
| 1 | 17.64 | 3.00 | 0.46 | 25.82 |
| 2 | 18.35 | 3.45 | 0.55 | 27.12 |
| 6 | 46.90 | 0.00 | 0.00 | 47.70 |
*measured*

The same trick gives a **null count for every column in one pass**, something plain SQL can't do without listing columns:
```sql
SELECT count_if(COLUMNS(*) IS NULL) FROM 'yellow_tripdata_2024_01.parquet';
```

Need MIN and MAX of the same columns? Name them with `\0` (the matched column's name):
```python
con.sql(r"""
    SELECT MIN(COLUMNS('.*_amount$')) AS "min_\0",
           MAX(COLUMNS('.*_amount$')) AS "max_\0"
    FROM 'yellow_tripdata_2024_01.parquet'
""").show()
```
⚠️ Note the `r` before the string. Without it, Python turns `\0` into an invisible character before DuckDB sees it, every column gets the same name, and only one survives. This cost me a confusing afternoon.

---

## 5. `QUALIFY`: filter on a window function
`QUALIFY` is a `WHERE` that runs **after** window functions, so "top N per group" needs no subquery:

```sql
SELECT VendorID, tpep_pickup_datetime, trip_distance, total_amount,
       DENSE_RANK() OVER (PARTITION BY VendorID ORDER BY trip_distance DESC) AS rnk
FROM 'yellow_tripdata_2024_01.parquet'
WHERE trip_distance < 500
QUALIFY rnk <= 3;
```
For vendor 2, the "longest trips" were **277 miles for $39.55** and **233 miles for $1,617.50** *(measured)*: GPS glitches, not trips. Another data-quality finding, for free.

For **exactly one row per group** (deduplication, "latest record per key"), use `ROW_NUMBER` with a tie-breaker:
```sql
SELECT *
FROM trips
QUALIFY ROW_NUMBER() OVER (PARTITION BY payment_type ORDER BY total_amount DESC, tpep_pickup_datetime) = 1;
```

---

## 6. `PIVOT` without `CASE WHEN`
💡 Turns the *values* of one column into *new columns*. 🐼 `df.pivot_table(index="VendorID", columns="payment_type", values="total_amount", aggfunc="sum")` · 🐻‍❄️ `df.pivot(on="payment_type", index="VendorID", values="total_amount", aggregate_function="sum")`

```sql
PIVOT <table>
ON    <column whose values become new columns>
USING <aggregate for the cells>
GROUP BY <column that stays as rows>
```

The same on the taxi data:
```sql
PIVOT (SELECT VendorID, payment_type, total_amount FROM 'yellow_tripdata_2024_01.parquet')
ON payment_type
USING ROUND(SUM(total_amount), 2)
GROUP BY VendorID;
```
| VendorID | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 1 | 1,178,103.78 | 15,152,795.14 | 2,258,130.78 | 171,330.41 | 80,901.87 |
| 2 | 2,427,319.82 | 50,380,804.17 | 7,792,538.44 | 250.63 | 1,808.21 |
| 6 | 12,401.03 | NULL | NULL | NULL | NULL |
*measured*

The `0` column surprised me: the data dictionary I had listed codes 1–6. Know your codes before reporting "revenue by payment type".

---

## 7. A complete data audit in five queries
This is the part that sold me: auditing a dataset **in place**, before it lands anywhere. I ran it on two months of 2026 taxi data (7.1M rows). Each query is plain SQL plus at most one extra from above.

```sql
-- give the files a name (a view stores the query, not the data)
CREATE OR REPLACE VIEW trips_raw AS SELECT * FROM 'yellow_tripdata_2026-*.parquet';

-- 1) which months are really in there?
SELECT strftime(tpep_pickup_datetime, '%Y-%m') AS pickup_month, COUNT(*) AS trips
FROM trips_raw GROUP BY ALL ORDER BY ALL;

-- 2) nulls in every column, one pass
SELECT count_if(COLUMNS(*) IS NULL) FROM trips_raw;

-- 3) quality flags as boolean columns, counted in one pass
CREATE OR REPLACE VIEW flagged AS
SELECT *,
    total_amount < 0 OR fare_amount < 0                              AS f_neg_amount,
    trip_distance <= 0                                               AS f_zero_dist,
    tpep_dropoff_datetime <= tpep_pickup_datetime                    AS f_bad_duration,
    tpep_dropoff_datetime - tpep_pickup_datetime > INTERVAL 6 HOUR   AS f_long_trip,
    passenger_count IS NULL OR passenger_count = 0                   AS f_no_passenger
FROM trips_raw;

SELECT COUNT(*) AS total, count_if(COLUMNS('^f_')) FROM flagged;

-- 4) exact duplicates: GROUP BY ALL with SELECT * groups by every column
SELECT COUNT(*) AS dup_groups
FROM (SELECT *, COUNT(*) AS n FROM trips_raw GROUP BY ALL HAVING COUNT(*) > 1);

-- 5) look at business-key duplicates side by side
SELECT * FROM trips_raw
QUALIFY COUNT(*) OVER (PARTITION BY VendorID, tpep_pickup_datetime, tpep_dropoff_datetime,
                                    PULocationID, DOLocationID, total_amount) > 1;
```
**What it found** *(measured, 7,124,755 rows)*:

| Check | Result |
|---|---|
| Months present | 2025-12: 6 · 2026-01: 3,724,894 · 2026-02: 3,399,851 · 2026-03: 4 |
| Rows with any quality flag | 2,347,810 (33.0%) |
| Biggest flag | no passenger count: 2,139,046 (30.0%), an optional field, not a broken trip |
| Exact duplicates (all columns) | 0 |
| Same trip key twice | 2 groups, 4 rows |

---

## 8. Just enough DDL: views, tables, transactions
If, like me, you mostly write DML, here's the whole DDL you need to start:

| Statement | What it does |
|---|---|
| `CREATE OR REPLACE VIEW v AS SELECT …` | names a query; stores no data; re-runs every time |
| `CREATE OR REPLACE TABLE t AS SELECT …` | computes once and stores the result; fast to re-query |
| `begin()` … `commit()` / `rollback()` | groups changes so they all happen or none do |

One thing to know: the Python connection **autocommits**. Without `begin()`, every statement is saved the moment it succeeds. With it, you can undo a half-finished job:

```python
try:
    con.begin()
    con.execute("INSERT INTO customers VALUES (6, 'kiran'), (7, 'meera'), (8, 'arjun')")
    con.execute("SELECT error('simulated failure')")   # error() always raises: handy for tests
    con.commit()
except duckdb.Error:
    con.rollback()                                      # the three rows are gone
```

---

## 9. See what it actually read
Prefix any query with `EXPLAIN ANALYZE` and read three lines: *Total Time*, *Data Read*, *Row Groups Scanned*.

| Query on the 2024 file | Data Read | Total Time |
|---|---|---|
| `SELECT *` (19 columns) | 50.0 MB | 0.110 s |
| `SELECT VendorID, tpep_pickup_datetime` | 13.2 MB | 0.033 s |
*measured*

Parquet stores each column separately, so DuckDB reads only the columns you ask for. Select what you need, and it does less work.

---

## Gotchas I hit
- **`con.sql` looks eager in Jupyter.** Displaying a relation at the end of a cell runs it. Assign it to a variable and nothing happens until `.show()` / `.df()` / `.pl()`, and every display runs it again.
- **DuckDB 2.0: finish what you `execute()`.** Read the whole result (`.fetchall()`) before the next query on the same connection; a half-read `.fetchone()` raises `ResourceInUseException`.
- **`::DOUBLE` converts; it doesn't filter.** `COLUMNS(*::DOUBLE)` tries to cast every column (including text) and fails. To pick columns by type, build the list from `DESCRIBE`.
- **`1/0` is `inf`**, not an error: `/` is floating-point division. But `1 // 0` (integer division) and `1 % 0` **do** raise; wrap them in `TRY(...)` to get NULL instead.

---

## Argument card
- **Claim:** For SQL users, DuckDB has almost no learning curve: plain SQL works, and five or six extras cover most day-to-day data engineering.
- **Evidence:** everything above is standard SQL plus `EXCLUDE`/`REPLACE`, `GROUP BY ALL`, `COLUMNS`, `QUALIFY`, `PIVOT` and `SUMMARIZE`, run on 3M real rows straight from Parquet.
- **Strongest counter:** "Easy to start isn't the same as production-ready: memory limits, concurrency and table formats are where the real work is."
- **When the claim stops being true:** when you need many concurrent writers, data that outgrows one machine, or table-level features (MERGE, time travel) that belong to a table format rather than the query engine. Those are topics for later posts.

---

## Takeaways
- Files are tables: `FROM 'file.parquet'`, joins across Parquet and CSV, no load step.
- Six extras (`EXCLUDE`/`REPLACE`, `GROUP BY ALL`, `COLUMNS`, `QUALIFY`, `PIVOT`, `SUMMARIZE`) remove most boilerplate.
- A full data audit fits in five queries, run before the data lands anywhere.

---

## This was my 00
This post is my "00": a first try, to find out whether DuckDB was worth learning properly. Everything above came from a few notebooks and one dataset, and it was enough to convince me.

Next, I'll build a proper series that goes deeper, one topic at a time: turning raw data into clean tables, window functions, joins, reading and writing files, memory and larger-than-RAM data, and how DuckDB compares with Polars and pandas as the data grows.

---

**Code (complete notebooks):**
- [Syntax step by step](https://github.com/double-espresso-data/duckdb_learning/blob/master/modules/00_engine_and_audit/00_syntax_step_by_step.ipynb): every construct above, next to its pandas and Polars equivalent
- [Connections, persistence and transactions](https://github.com/double-espresso-data/duckdb_learning/blob/master/modules/00_engine_and_audit/00a_connections_and_transactions.ipynb)

<!-- Style rules: every factual claim traces to a cell output or EXPLAIN ANALYZE; versions stated; no forward references to part numbers. -->
