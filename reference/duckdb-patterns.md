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
