# Module 00 · Engine basics & data audit — findings

_Date run: · DuckDB version: · Polars version:_

Copy the 📝 Findings table from `dev_00b_data_audit.ipynb` here after running it. Claude reviews this file and the notebook outputs, then marks each line ✅ verified / ❌ corrected.

| Check | DuckDB result | Same as Spark? |
|---|---|---|
| 🔍 Is `con.sql` lazy (where did the bad cast fail)? | | — |
| 🔍 `1 // 0`, `1 % 0` | | (Spark ANSI off: null) |
| Rows (per file + total) | | |
| Timestamp type (DuckDB / Polars) | | |
| Months present | | |
| Flag counts | | |
| Duplicates all-column / business key (groups, rows) | | |
| Which column differs in the key duplicates | | |
| Loop vs one pass (time) | | |
| Row groups / threads | | |
| Data read by `COUNT(*)` | | |
| New syntax that still feels unclear | | — |

## Part A (00a) notes
- WAL lifecycle (2026-12-09): WAL exists while the connection is open → `False` after `con.close()` (close = checkpoint); `checkpoint_threshold` = 16.0 MiB
- Rollback exercise: 
- Questions that came up: autocommit vs `begin()` (answered 2026-12-08, see `reference/ddl-and-transactions.md`)

## Review (Claude)
_pending_
