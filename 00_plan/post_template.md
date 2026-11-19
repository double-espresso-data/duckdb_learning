# Week NN — <Title>

![Week NN cover](../assets/week_NN/cover.png)

*DuckDB for the Single-Node Data Engineer · Week N: <Theme>*

---

## The problem
<A real data engineering pain, performance bottleneck, or claim people repeat in meetings. 2–4 sentences.>

---

## What's on disk / What the engine does
<Show the physical reality: the Parquet footer, the morsel execution, the memory profile, or the zero-copy buffer handoff. No hand-waving.>

```python
# runnable code: DuckDB / Polars / PyArrow
import duckdb
con = duckdb.connect()
```

---

## How it works
<The mechanism, in plain words, with a diagram or execution plan tree if it helps.>

---

## Measured: Benchmarks & Resources
| Metric | Pandas | Polars | DuckDB |
|---|---|---|---|
| Execution Time (s) | | | |
| Peak Memory Usage (MB) | | | |
| Disk Footprint (MB) | | | |
| Zero-Copy? (Yes/No) | No | Yes (via Arrow) | Yes (via Arrow) |

*Versions: DuckDB x.y, Polars x.y, PyArrow x.y. Hardware: <e.g., Windows Laptop, 16GB RAM, i7>.*

---

## On Fabric / Spark
<Only when the engine changes the answer: how this operation compares to Microsoft Fabric PySpark or OneLake Delta tables, and why local DuckDB is faster/cheaper for sub-100GB workloads.>

---

## Gotcha
<One trap readers will hit (e.g. file locking in multi-process environments, relations vs fetchone, or memory limits).>

---

## Argument card
- **Claim:** <one sentence you could say in a data architecture design review>
- **Evidence:** <the benchmark number, memory profile, or explain analyze tree from this post>
- **Strongest counter:** <what a sharp colleague advocating for a heavy Spark cluster would say back>
- **When the claim stops being true:** <data volume, distributed requirement, or memory scale where Spark becomes necessary>

---

## Takeaways
- 
- 
- 

**Next:** <topic only>

<!-- Style rules: Every factual claim must trace to a cell output or explain analyze tree. State versions for anything version-dependent. -->
