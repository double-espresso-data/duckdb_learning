# 🦆 The Comprehensive Guide to DuckDB's Dedicated SQL Operations

The official DuckDB SQL introduction page is intentionally a minimal index. In reality, DuckDB contains dozens of **dialect-specific, non-standard SQL operations** that make it radically more expressive and concise than standard ANSI SQL or PostgreSQL.

This guide catalogs the **6 Pillars of DuckDB Dedicated SQL Operations** with concrete examples.

---

## 1. Ergonomic "Friendly SQL" (DuckDB-Exclusive Syntax)

### A. `FROM`-First Syntax
You don't have to start queries with `SELECT`. You can start with `FROM`:
```sql
-- Query an entire table with just 1 line:
FROM sales;

-- Filter and select starting from the source:
FROM sales
SELECT order_id, amount
WHERE amount > 100;
```

### B. `SELECT * EXCLUDE (...)` and `SELECT * REPLACE (...)`
Avoid typing 40 columns when you only want to omit or mutate one:
```sql
-- Omit sensitive PII columns:
SELECT * EXCLUDE (password_hash, ssn)
FROM customers;

-- Mutate columns in-place without re-typing the entire schema:
SELECT 
    * EXCLUDE (ssn),
    * REPLACE (ROUND(salary * 1.10, 2) AS salary)
FROM employees;
```

### C. Dynamic `COLUMNS(...)` Expressions (Regex & Multi-Column Aggregations)
DuckDB allows programmatic column selection using strings or regular expressions:
```sql
-- Select all columns starting with 'fare_' or 'trip_':
SELECT COLUMNS('^(fare|trip)_.*') 
FROM 'nyc_taxi.parquet' 
LIMIT 5;

-- Calculate MIN and MAX dynamically across all columns matching a regex, with dynamic aliases (\0 = matched column name):
SELECT 
    MIN(COLUMNS('(?i).*_amount$')) AS "min_\0", 
    MAX(COLUMNS('(?i).*_amount$')) AS "max_\0"
FROM 'nyc_taxi.parquet';
```

### D. `GROUP BY ALL` and `ORDER BY ALL`
Eliminate `GROUP BY 1, 2, 3, 4, 5`:
```sql
SELECT 
    vendor_id,
    rate_code,
    payment_type,
    COUNT(*) AS total_trips,
    ROUND(AVG(trip_distance), 2) AS avg_distance
FROM 'nyc_taxi.parquet'
GROUP BY ALL
ORDER BY ALL DESC;
```

### E. The `QUALIFY` Clause (Direct Window Filtering)
In ANSI SQL, filtering by `ROW_NUMBER()` requires a CTE or subquery. In DuckDB:
```sql
-- Top 3 highest-spending customers per state:
SELECT 
    customer_state,
    customer_id,
    total_spend,
    DENSE_RANK() OVER (PARTITION BY customer_state ORDER BY total_spend DESC) AS rank
FROM customer_orders
QUALIFY rank <= 3;
```

### F. Lateral Column Aliasing
You can immediately reuse an alias created in the `SELECT` clause within the same `SELECT`, `WHERE`, or `GROUP BY`:
```sql
SELECT 
    trip_distance,
    fare_amount,
    (fare_amount / NULLIF(trip_distance, 0)) AS rate_per_mile,
    CASE WHEN rate_per_mile > 5.0 THEN 'High' ELSE 'Standard' END AS tier -- Reused immediately!
FROM 'nyc_taxi.parquet'
WHERE rate_per_mile > 2.0; -- Reused in WHERE clause!
```

---

## 2. Specialized Analytical Joins

### A. `ASOF JOIN` (Time-Series & Nearest-Event Matching)
In event logs, finance, and IoT, timestamps rarely match exactly. `ASOF JOIN` matches each left row to the closest preceding or succeeding row in the right table without an expensive subquery:
```sql
-- Match each trade with the most recent quote before or at the trade time:
SELECT 
    t.trade_time,
    t.symbol,
    t.price AS trade_price,
    q.price AS quote_price
FROM trades t
ASOF JOIN quotes q
    ON t.symbol = q.symbol
   AND t.trade_time >= q.quote_time;
```

### B. `POSITIONAL JOIN`
Matches rows based purely on row index ($i$-th row of Table A with $i$-th row of Table B), equivalent to Python's `zip()`:
```sql
SELECT * FROM table_a POSITIONAL JOIN table_b;
```

---

## 3. In-Database Reshaping & Instant Profiling

### A. `SUMMARIZE` (The In-Database `df.describe()`)
Generates a full statistical profile (column name, type, min, max, approx_unique, avg, stddev, null_percentage) across all columns in parallel:
```sql
SUMMARIZE FROM 'nyc_taxi.parquet';
```

### B. Native `PIVOT` and `UNPIVOT`
Transform data from long to wide format and vice versa with clean syntax:
```sql
-- Pivot payments by payment type across vendor IDs:
PIVOT 'nyc_taxi.parquet'
ON payment_type
USING SUM(fare_amount)
GROUP BY vendor_id;

-- Unpivot (melt) wide columns back to key-value rows:
UNPIVOT quarterly_sales
ON q1, q2, q3, q4
INTO
    NAME quarter
    VALUE revenue;
```

### C. Reservoir & Bernoulli Sampling
Extract true random samples directly from raw files without loading the full dataset:
```sql
-- Read exactly 10,000 random rows using reservoir sampling:
SELECT * FROM 'nyc_taxi.parquet' USING SAMPLE 10000 ROWS (RESERVOIR);

-- Read roughly 5% of data:
SELECT * FROM 'nyc_taxi.parquet' USING SAMPLE 5% (BERNOULLI);
```

---

## 4. Complex Nested Data & Lambda Functions

### A. `LIST` Operations with Python-Style Lambdas
DuckDB treats lists as first-class collections with functional programming primitives:
```sql
SELECT 
    [10, 25, 40, 55, 70] AS scores,
    scores[1] AS first_score,                     -- 1-based indexing
    scores[2:4] AS slice_middle,                  -- Slicing [start:end]
    list_transform(scores, x -> x * 1.1) AS bonus, -- Lambda multiplication
    list_filter(scores, x -> x >= 50) AS passed;   -- Lambda filter
```

### B. `STRUCT` and `MAP`
Key-value records with strong typing and dot navigation:
```sql
SELECT 
    {'driver_id': 101, 'rating': 4.9, 'shifts': ['morning', 'night']} AS driver,
    driver.driver_id,
    driver.shifts[1] AS primary_shift;
```

### C. `UNNEST`
Explodes an array or struct into multiple relational rows:
```sql
SELECT 
    order_id,
    UNNEST(items) AS item
FROM order_batches;
```

---

## 5. Native Semi-Structured JSON Engine

You don't need external libraries or custom Python parsers to query JSON:
```sql
-- Extract raw JSON fields using path operators:
SELECT 
    payload->>'$.user.id' AS user_id,
    payload->'$.event_tags' AS tags,
    CAST(payload->>'$.amount' AS DOUBLE) AS amount
FROM read_json_auto('events.json');
```

---

## 6. Lakehouse Direct I/O & Modifying CTEs

### A. Zero-Ingestion File Scanning
Query disk, S3, or Azure directly in the `FROM` clause:
```sql
SELECT * FROM 'data/raw/*.parquet';
SELECT * FROM read_csv_auto('data/raw/*.csv', header=true);
```

### B. Data-Modifying Pipelines (CTEs with DDL/DML)
Chain inserts and transformations in a single atomic SQL script:
```sql
WITH inserted_users AS (
    INSERT INTO users (username, role)
    VALUES ('anita', 'admin')
    RETURNING id, username
)
INSERT INTO audit_log (user_id, action)
SELECT id, 'USER_CREATED' FROM inserted_users;
```
