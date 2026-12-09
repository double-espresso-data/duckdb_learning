# DuckDB syntax cheat sheet (pandas / Polars → DuckDB)

_Extracted from `modules/00_engine_and_audit/00_syntax_step_by_step.ipynb` (run the notebook to see each one work). Grows as modules add syntax; only verified items go in `duckdb-patterns.md`._

## 1. The order of a SQL query

💡 This is the thing that makes SQL click. You **write** the clauses in one order, but the engine **runs** them in another:

```
WRITTEN ORDER                     RUN ORDER (what actually happens)
-------------                     ---------------------------------
SELECT   columns / maths          1. FROM      pick the table/file
FROM     table or file            2. WHERE     drop rows
WHERE    row filter               3. GROUP BY  make groups
GROUP BY grouping columns         4. HAVING    drop groups
HAVING   group filter             5. SELECT    compute output columns
QUALIFY  window filter            6. QUALIFY   drop rows using window results
ORDER BY sort                     7. ORDER BY  sort
LIMIT    first N rows             8. LIMIT     keep first N
```

Every clause is **optional except `FROM`** (and in DuckDB even `SELECT` is optional — `FROM 'file.parquet'` alone means `SELECT *`).

The same pipeline in the tools you know:

```python
# 🐼 pandas
(df[df.fare_amount > 0]                             # WHERE
   .groupby("passenger_count")                      # GROUP BY
   .agg(trips=("fare_amount", "size"))              # SELECT (aggregates)
   .query("trips > 100")                            # HAVING
   .sort_values("trips", ascending=False)           # ORDER BY
   .head(5))                                        # LIMIT

# 🐻‍❄️ Polars
(lf.filter(pl.col("fare_amount") > 0)
   .group_by("passenger_count")
   .agg(trips=pl.len())
   .filter(pl.col("trips") > 100)
   .sort("trips", descending=True)
   .head(5))
```

## 2. Pandas / Polars → DuckDB

| Task | 🐼 pandas | 🐻‍❄️ Polars | 🦆 DuckDB SQL |
|---|---|---|---|
| Read file | `pd.read_parquet(p)` | `pl.scan_parquet(p)` | `FROM 'p'` |
| Schema | `df.dtypes` | `lf.collect_schema()` | `DESCRIBE FROM t` |
| Profile | `df.describe()` | `df.describe()` | `SUMMARIZE FROM t` |
| Select | `df[["a","b"]]` | `.select("a","b")` | `SELECT a, b` |
| Drop cols | `.drop(columns=[...])` | `pl.exclude(...)` | `* EXCLUDE (...)` |
| Overwrite col | `.assign(a=...)` | `.with_columns(...)` | `* REPLACE (... AS a)` |
| Filter | `df[cond]` | `.filter(cond)` | `WHERE cond` |
| If/else | `np.select` | `pl.when().then().otherwise()` | `CASE WHEN ... THEN ... ELSE ... END` |
| Cast | `.astype(t)` | `.cast(t)` | `CAST(x AS t)` / `x::t` |
| Safe divide | `.replace(0, np.nan)` | `pl.when(x!=0).then(x)` | `NULLIF(x, 0)` |
| Group | `.groupby(k).agg(...)` | `.group_by(k).agg(...)` | `GROUP BY k` / `GROUP BY ALL` |
| Filter groups | filter after agg | filter after agg | `HAVING` |
| Sort | `.sort_values` | `.sort` | `ORDER BY ... DESC` / `ORDER BY ALL` |
| Top N | `.head(n)` | `.head(n)` | `LIMIT n` |
| Per-group calc, keep rows | `.groupby().transform()` | `.over(k)` | `fn() OVER (PARTITION BY k ORDER BY ...)` |
| Filter on window | filter after | filter after | `QUALIFY` |
| Regex columns | `df.filter(regex=...)` | `pl.col("^...$")` | `COLUMNS('regex')` |
| Pivot | `pivot_table` | `.pivot` | `PIVOT t ON c USING agg GROUP BY k` |
| Join | `merge` | `join` | `JOIN ... ON ...` |
| To DataFrame | — | — | `.df()` / `.pl()` |

## 3. Ranking functions (ties)
Vendor with miles 25, 25, 10, 5:

| miles | row_num | rnk | dense_rnk |
|---|---|---|---|
| 25 | 1 | 1 | 1 |
| 25 | 2 | 1 | 1 |
| 10 | 3 | **3** (skips 2) | **2** (no gap) |
| 5 | 4 | 4 | 3 |

- `ROW_NUMBER` — always 1,2,3… ties broken arbitrarily → use for "exactly one row per group"
- `RANK` — ties share a number, then **skips** (like sports: 1, 1, 3)
- `DENSE_RANK` — ties share a number, **no gaps** (1, 1, 2)


## 4. Python gotchas when sending SQL
- `\0` in `COLUMNS` aliases needs a raw string: `r"""..."""` / `rf"""..."""`.
- `con.sql()` is lazy (runs on `.show()/.df()/.pl()/.fetchall()`); `con.execute()` runs now. Use `execute` inside `try/except`.
- `::TYPE` converts a value; it does not filter by type (`COLUMNS(*::DOUBLE)` casts every column).
- Without `begin()`, every statement auto-commits (see `ddl-and-transactions.md`).
- DuckDB 2.0: after `con.execute(...)`, read the **whole** result (`.fetchall()`) before the next query on that connection; a half-read result (`.fetchone()`) raises `ResourceInUseException`.
- `1/0` is `inf` (float division), but `1 // 0` and `1 % 0` raise; `TRY(expr)` returns NULL instead.
