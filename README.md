# 🦆 DuckDB in the Python-first lakehouse

Learning DuckDB as the reader/transformer for Microsoft Fabric Python notebooks, as a data engineer who already knows pandas and Polars.
Companion series by the same author: Delta Lake from the Log Up, 100 Days of Polars.

## ▶ What to open next
| Step | Open | Do |
|---|---|---|
| 1 | `modules/00_engine_and_audit/dev_00_syntax_step_by_step.ipynb` | review sections 1–8 (core), 15 (tables, views, transactions) |
| 2 | `modules/00_engine_and_audit/dev_00a_connections_and_transactions.ipynb` | re-run the 🔧 cells |
| 3 | `modules/00_engine_and_audit/dev_00b_data_audit.ipynb` | run it, then fill `findings.md` in the same folder |
| 4 | `modules/01_core_transforms/dev_01_core_transforms.ipynb` | run it, fill `findings.md` (built early, may be adjusted after the 00 review) |
| 5 | tell Claude | review 00 and 01 |

_Keep this table current: it is the one place that says what's next._

## 🗂 Layout
```text
duckdb_learning/
├── README.md            ← you are here (what to open next)
│
├── modules/             ← ALL active work, one folder per module
│   ├── 00_engine_and_audit/   00 syntax primer · 00a connections & transactions · 00b data audit
│   ├── 01_core_transforms/    01 raw → silver Parquet (TRY_CAST, COALESCE, dates, macros, CTAS, COPY)
│   └── NN_<topic>/
│       ├── NNx_<name>.ipynb       original (stays clean)
│       ├── dev_NNx_<name>.ipynb   your playground (run and edit this one)
│       ├── findings.md            filled after running; Claude reviews it
│       └── post_*.md              post drafts (written after review; you publish)
│
├── reference/           ← markdown only: things to look up (notebooks always live in modules/)
│   ├── ddl-and-transactions.md    how much DDL you need + autocommit/transactions
│   ├── syntax-cheatsheet.md       SQL clause order + pandas/Polars → DuckDB table
│   ├── duckdb-patterns.md         verified patterns (only things you ran)
│   └── DUCKDB_DEDICATED_SQL_GUIDE.md  AI-written, 🔬 hypotheses
│
├── archive/             ← old 5-week plan, read-only (see archive/README.md)
├── 00_plan/             ← tracker.csv (one row per module), post template, cover script, setup
├── assets/              ← blog covers
└── data/raw/            ← git-ignored: yellow/ (2026-01, 2026-02), yellow_tripdata_2024_01.parquet
```

## 📚 Modules
| # | Module | Folder | Status |
|---|---|---|---|
| 00 | Engine basics & data audit | `modules/00_engine_and_audit/` | ▶ in progress (started 2026-12-08) |
| 01 | Core transforms | `modules/01_core_transforms/` | ✅ ready (not run yet) |
| 02 | Aggregations & windows | `modules/02_aggregations_windows/` | — |
| 03 | Joins & set operations | `modules/03_joins_and_sets/` | — |
| 04 | Files in & out | `modules/04_files_in_and_out/` | — |
| 05 | Interop, memory, out-of-core | `modules/05_interop_memory_out_of_core/` | — |
| 06 | Scale & engines (local + Fabric) | `modules/06_scale_and_engines/` | — |
| 07 | Capstone: Fabric Python-kernel pipeline | `modules/07_capstone_pipeline/` | — |

Module folders are created one at a time, when the module is built. This repo runs on its own: nothing here reads or writes other project folders.

## Rules of thumb
- Work in `dev_` copies (**local only, git-ignored**). When a module is reviewed: open the original, **Restart & Run All**, commit it. Posts link to the originals, so readers see clean code with outputs.
- Every `.ipynb` lives in `modules/`; `reference/` is markdown only.
- Notebooks find the repo root themselves (`pyproject.toml`), except `00a`, which uses paths relative to its folder.
- Setup: `00_plan/setup.md`. Foundational reading: [Tabular Database Systems (TaDa course)](https://duckdb.org/library/tabular-database-systems/).
