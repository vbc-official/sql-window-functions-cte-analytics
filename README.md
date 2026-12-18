# Analytical SQL Using Window Functions, CTEs, and Rollups (SQL Phân tích với Window Functions, CTEs và Rollups)

> **Category / Danh mục:** Database & SQL Engineering | **Repository:** `vbc-official/sql-window-functions-cte-analytics` | **License:** MIT

- **EN:** Writes readable, single-pass analytical SQL queries using window functions, Common Table Expressions, LATERAL joins, and GROUPING SETS for reporting.
- **VI:** **SQL Phân tích với Window Functions, CTEs và Rollups** - Viết truy vấn SQL phân tích một lượt dễ đọc bằng window functions, Common Table Expressions (CTE), LATERAL joins và GROUPING SETS phục vụ báo cáo.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Analytical SQL Using Window Functions, CTEs, and Rollups** (**SQL Phân tích với Window Functions, CTEs và Rollups**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Computing running totals, moving averages, cohort retention, or top-N-per-group rankings.
- Replacing slow correlated subqueries or multi-step application-side loops with single-pass SQL.
- Generating multi-level subtotals and grand totals via ROLLUP, CUBE, or GROUPING SETS.

**Sample Prompts (EN / VI):**
- *"Use `sql-window-functions-cte-analytics` to execute Analytical SQL Using Window Functions, CTEs, and Rollups for my current project."*
- *"Áp dụng skill `sql-window-functions-cte-analytics` (SQL Phân tích với Window Functions, CTEs và Rollups) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Analytical SQL Using Window Functions, CTEs, and Rollups."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Use window functions (OVER (PARTITION BY ... ORDER BY ...)) to compute row-level aggregates without collapsing result rows.
- Structure complex transformations as linear, single-purpose CTEs with explicit column lists and early filtering.
- Be explicit with window frame bounds (ROWS BETWEEN vs RANGE BETWEEN) because the default RANGE UNBOUNDED PRECEDING can produce unexpected results with ties.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Analytical Question** | Exact metric definitions, grouping dimensions, tie-breaking rules, and time granularity. |
| **Source Tables & Volume** | Fact/dimension table schemas and approximate row counts in the query window. |
| **SQL Dialect** | PostgreSQL, DuckDB, ClickHouse, BigQuery, or MySQL 8+. |
| **Performance Target** | Interactive dashboard (< 500 ms) vs scheduled batch report. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Analytical Question": "<Exact metric definitions, grouping dimensions, t>",
  "Source Tables & Volume": "<Fact/dimension table schemas and approximate row>",
  "SQL Dialect": "<PostgreSQL, DuckDB, ClickHouse, BigQuery, or MyS>",
  "Performance Target": "<Interactive dashboard (< 500 ms) vs scheduled ba>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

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

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Frame Default Warning: OVER (ORDER BY x) defaults to RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, which groups equal x values together.
- Top-N Per Group: Prefer LATERAL + LIMIT N with a supporting composite index for sparse lookups; use ROW_NUMBER() for dense full-table scans.
- Null Safety: Wrap denominators in NULLIF(denom, 0) to prevent division-by-zero errors.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using LAST_VALUE(col) OVER (ORDER BY ts) without extending the frame to UNBOUNDED FOLLOWING, returning the current row's value instead of the partition's last value.
- [!] Omitting a tie-breaker (e.g., id) in ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC), producing non-deterministic results.
- [!] Multiplying rows unintentionally by joining two 1:N tables before aggregating instead of pre-aggregating in CTEs.

### Verification Checklist
- [ ] Clean, formatted analytical SQL query with linear CTEs and explicit window frames.
- [ ] Tie-breaking and NULL/zero-division edge-case handling verified.
- [ ] Supporting composite index recommendation for PARTITION BY + ORDER BY keys.
- [ ] EXPLAIN (ANALYZE, BUFFERS) check confirming acceptable sort/memory usage.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/sql-window-functions-cte-analytics.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\sql-window-functions-cte-analytics` (Windows) or `~/.gemini/config/plugins/sql-window-functions-cte-analytics` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/sql-window-functions-cte-analytics/` into `.agents/skills/sql-window-functions-cte-analytics` or `.claude/skills/sql-window-functions-cte-analytics`.

### Repository Layout / Cấu trúc tệp
```text
sql-window-functions-cte-analytics/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/sql-window-functions-cte-analytics/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
