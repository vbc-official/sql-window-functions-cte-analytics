---
name: sql-window-functions-cte-analytics
description: >-
  Use when: Computing running totals, moving averages, cohort retention, or top-N-per-group rankings. Writes readable, single-pass analytical SQL queries using window functions, Common Table Expressions, LATERAL joins, and GROUPING SETS for reporting. Produces: Clean, formatted analytical SQL query with linear CTEs and explicit window frames. | Kích hoạt khi cần: SQL Phân tích với Window Functions, CTEs và Rollups - Viết truy vấn SQL phân tích một lượt dễ đọc bằng window functions, Common Table Expressions (CTE), LATERAL joins và GROUPING SETS phục vụ báo cáo..
---

# Analytical SQL Using Window Functions, CTEs, and Rollups (SQL Phân tích với Window Functions, CTEs và Rollups)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Database & SQL Engineering | **Repository:** `vbc-official/sql-window-functions-cte-analytics`
> **VI Summary:** Viết truy vấn SQL phân tích một lượt dễ đọc bằng window functions, Common Table Expressions (CTE), LATERAL joins và GROUPING SETS phục vụ báo cáo.

## 1. When to Use / Khi nào kích hoạt
- Computing running totals, moving averages, cohort retention, or top-N-per-group rankings.
- Replacing slow correlated subqueries or multi-step application-side loops with single-pass SQL.
- Generating multi-level subtotals and grand totals via ROLLUP, CUBE, or GROUPING SETS.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Use window functions (OVER (PARTITION BY ... ORDER BY ...)) to compute row-level aggregates without collapsing result rows.
- Structure complex transformations as linear, single-purpose CTEs with explicit column lists and early filtering.
- Be explicit with window frame bounds (ROWS BETWEEN vs RANGE BETWEEN) because the default RANGE UNBOUNDED PRECEDING can produce unexpected results with ties.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Analytical Question** | Exact metric definitions, grouping dimensions, tie-breaking rules, and time granularity. |
| **Source Tables & Volume** | Fact/dimension table schemas and approximate row counts in the query window. |
| **SQL Dialect** | PostgreSQL, DuckDB, ClickHouse, BigQuery, or MySQL 8+. |
| **Performance Target** | Interactive dashboard (< 500 ms) vs scheduled batch report. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
### Step 1: Filter Early in Base CTEs
  - Push date-range, tenant, and status filters into the earliest CTE so downstream window sorts process minimal rows.
  - In PostgreSQL 12+, remember non-recursive CTEs are inlined by default unless marked AS MATERIALIZED.

### Step 2: Select the Right Ranking and Offset Window Functions
  - Distinguish ROW_NUMBER() (unique sequence), RANK() (gaps on ties), and DENSE_RANK() (no gaps) with deterministic tie-breakers in ORDER BY.
  - Use LAG() and LEAD() with explicit default values to compute period-over-period deltas and sessionization gaps.

### Step 3: Specify Exact Window Frame Clauses
  - Use ROWS BETWEEN 6 PRECEDING AND CURRENT ROW for fixed-count rolling averages, or RANGE BETWEEN INTERVAL '7 days' PRECEDING AND CURRENT ROW for time-windowed sums.
  - For LAST_VALUE(), explicitly set ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING to avoid reading only up to the current row.

### Step 4: Use LATERAL Joins and Conditional Aggregation
  - Replace top-1-per-group window filters with CROSS JOIN LATERAL (... ORDER BY ... LIMIT 1) when an index on (group_id, sort_col DESC) exists.
  - Use COUNT(*) FILTER (WHERE condition) in PostgreSQL/DuckDB for clean pivot metrics in a single scan.

### Step 5: Generate Multi-Level Totals and Verify Edge Cases
  - Use GROUP BY GROUPING SETS / ROLLUP and GROUPING(col) to distinguish real NULLs from subtotal rows.
  - Test queries against empty sets, duplicate timestamps, and NULL metric values.

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Frame Default Warning: OVER (ORDER BY x) defaults to RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, which groups equal x values together.
- Top-N Per Group: Prefer LATERAL + LIMIT N with a supporting composite index for sparse lookups; use ROW_NUMBER() for dense full-table scans.
- Null Safety: Wrap denominators in NULLIF(denom, 0) to prevent division-by-zero errors.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Using LAST_VALUE(col) OVER (ORDER BY ts) without extending the frame to UNBOUNDED FOLLOWING, returning the current row's value instead of the partition's last value.
- [!] Omitting a tie-breaker (e.g., id) in ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC), producing non-deterministic results.
- [!] Multiplying rows unintentionally by joining two 1:N tables before aggregating instead of pre-aggregating in CTEs.

### Verification Checklist
- [ ] Clean, formatted analytical SQL query with linear CTEs and explicit window frames.
- [ ] Tie-breaking and NULL/zero-division edge-case handling verified.
- [ ] Supporting composite index recommendation for PARTITION BY + ORDER BY keys.
- [ ] EXPLAIN (ANALYZE, BUFFERS) check confirming acceptable sort/memory usage.
