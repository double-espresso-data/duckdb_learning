# DuckDB patterns — verified cheat sheet

Only patterns confirmed by a cell you ran go here (module number in brackets). Unverified ideas stay in `DUCKDB_DEDICATED_SQL_GUIDE.md` (same folder) as 🔬 hypotheses.

| Pattern | DuckDB | Polars equivalent | Verified in |
|---|---|---|---|
| Query files in place | `FROM 'dir/*.parquet'` / `read_parquet(glob, filename = true)` | `pl.scan_parquet(glob, include_file_paths=...)` | week 1 |
| Get results out | `.show()` `.df()` `.pl()` `.arrow()` `.fetchall()` (relation is lazy) | `.collect()` | week 1 |
| `\0` in `COLUMNS` aliases | use a raw string: `r"""... AS "min_\0" ..."""` | `.name.prefix("min_")` | week 1 (bug found) |
| Projection pushdown | 2 of 19 columns read 13.2 MB vs 50.0 MB (`EXPLAIN ANALYZE`) | `select` before `collect` | week 1 |
| Safe rollback test | `SELECT error('msg')` always raises | — | (re-run 00a) |
| Finish every `execute()` result | `con.execute(q).fetchall()` — DuckDB 2.0 raises `ResourceInUseException` on the next query if a result was only partly read (e.g. `.fetchone()`); alternatives: `complete()` / `abort()` or a second connection via `cursor()` | — | 00 (author's run, 2026-12-08) |
| `con.sql()` is lazy | a bad cast in `con.sql(...)` only fails at `.show()` / `.df()` / `.fetchall()` | LazyFrame | 00b (2026-12-09) |
| Division by zero | `1/0` → `inf`; `1 // 0` and `1 % 0` raise; `TRY(expr)` → NULL, or `SET error_on_division_by_zero = false` | — | 00b (2026-12-09) |
| One pass beats a loop of counts | 6 flag counts: one `count_if(COLUMNS('^f_'))` query 0.500 s vs 6 queries 0.744 s (Polars one pass 0.286 s) on 7.1M rows | one `select` | 00b (2026-12-09) |
| When the WAL goes away | `CHECKPOINT`, a clean `con.close()` (checkpoint on shutdown), or automatically once the WAL passes `checkpoint_threshold` (default 16 MiB). A crash leaves the WAL; it is replayed on the next connect | — | 00a (2026-12-09) |
