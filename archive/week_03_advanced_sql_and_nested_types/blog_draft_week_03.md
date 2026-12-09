# SQL is Not Dead: 5 DuckDB Superpowers That Make Pandas Data Munging Obsolete

*Author: Double Espresso*  
*Series: The Single-Node Data Engineer's Guide to DuckDB (Part 3/5)*

---

## The Hook: Why SQL Got a Bad Reputation
For years, data engineers complained about SQL ergonomics:
- Writing out 50 column names just to omit one password column.
- Writing `GROUP BY 1, 2, 3, 4, 5, 6, 7` after editing an aggregation.
- Writing clunky subqueries just to filter on `ROW_NUMBER() = 1`.
- Wrestling with nested JSON in Python scripts before loading into a database.

DuckDB fixed all of this by introducing **Friendly SQL**. Here are the 5 features that completely changed how I write analytical queries.

---

## 1. `SELECT * EXCLUDE` & `REPLACE`
No more 40-line column lists:
```sql
SELECT 
    * EXCLUDE (hashed_password, ssn),
    * REPLACE (ROUND(amount * 1.18, 2) AS amount)
FROM transactions;
```

---

## 2. `GROUP BY ALL`
```sql
SELECT 
    country,
    device_category,
    traffic_source,
    COUNT(DISTINCT user_id) AS active_users,
    SUM(revenue) AS total_revenue
FROM web_analytics
GROUP BY ALL; -- Automatically detects the non-aggregate dimensions!
```

---

## 3. The `QUALIFY` Clause
Filtering on window functions without wrapping everything inside a CTE:
```sql
-- Top 3 customers per region by spending
SELECT 
    region,
    customer_id,
    total_spend,
    DENSE_RANK() OVER (PARTITION BY region ORDER BY total_spend DESC) as rank
FROM customer_spending
QUALIFY rank <= 3;
```

---

## 4. Lambda List Transformations
Python-style list comprehensions inside SQL:
```sql
SELECT 
    order_id,
    list_transform(item_prices, price -> price * 1.05) AS prices_with_tax
FROM orders;
```

---

## 5. Direct JSON & Array Unnesting
Parsing semi-structured API dumps directly into relational schemas without custom Python loops:
```sql
SELECT 
    event_id,
    UNNEST(payload.records).user_id AS user_id
FROM read_json_auto('events_2026.json');
```

---

## Next Up in Week 4
Next week, we enter Lakehouse territory: mastering **Parquet partitioning**, **predicate pushdown**, and querying **Delta Lake** and **Apache Iceberg** tables right from DuckDB before needing PySpark!
