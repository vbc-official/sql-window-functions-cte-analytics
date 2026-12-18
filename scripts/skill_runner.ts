import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
  "id": "056",
  "slug": "sql-window-functions-cte-analytics",
  "title": "Analytical SQL Using Window Functions, CTEs, and Rollups",
  "description": "Writes readable, single-pass analytical SQL queries using window functions, Common Table Expressions, LATERAL joins, and GROUPING SETS for reporting.",
  "category": "Database & SQL Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Analytical Question",
      "detail": "Exact metric definitions, grouping dimensions, tie-breaking rules, and time granularity."
    },
    {
      "field": "Source Tables & Volume",
      "detail": "Fact/dimension table schemas and approximate row counts in the query window."
    },
    {
      "field": "SQL Dialect",
      "detail": "PostgreSQL, DuckDB, ClickHouse, BigQuery, or MySQL 8+."
    },
    {
      "field": "Performance Target",
      "detail": "Interactive dashboard (< 500 ms) vs scheduled batch report."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Filter Early in Base CTEs",
      "actions": [
        "Push date-range, tenant, and status filters into the earliest CTE so downstream window sorts process minimal rows.",
        "In PostgreSQL 12+, remember non-recursive CTEs are inlined by default unless marked AS MATERIALIZED."
      ]
    },
    {
      "stepTitle": "Select the Right Ranking and Offset Window Functions",
      "actions": [
        "Distinguish ROW_NUMBER() (unique sequence), RANK() (gaps on ties), and DENSE_RANK() (no gaps) with deterministic tie-breakers in ORDER BY.",
        "Use LAG() and LEAD() with explicit default values to compute period-over-period deltas and sessionization gaps."
      ]
    },
    {
      "stepTitle": "Specify Exact Window Frame Clauses",
      "actions": [
        "Use ROWS BETWEEN 6 PRECEDING AND CURRENT ROW for fixed-count rolling averages, or RANGE BETWEEN INTERVAL '7 days' PRECEDING AND CURRENT ROW for time-windowed sums.",
        "For LAST_VALUE(), explicitly set ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING to avoid reading only up to the current row."
      ]
    },
    {
      "stepTitle": "Use LATERAL Joins and Conditional Aggregation",
      "actions": [
        "Replace top-1-per-group window filters with CROSS JOIN LATERAL (... ORDER BY ... LIMIT 1) when an index on (group_id, sort_col DESC) exists.",
        "Use COUNT(*) FILTER (WHERE condition) in PostgreSQL/DuckDB for clean pivot metrics in a single scan."
      ]
    },
    {
      "stepTitle": "Generate Multi-Level Totals and Verify Edge Cases",
      "actions": [
        "Use GROUP BY GROUPING SETS / ROLLUP and GROUPING(col) to distinguish real NULLs from subtotal rows.",
        "Test queries against empty sets, duplicate timestamps, and NULL metric values."
      ]
    }
  ],
  "rules": [
    "Frame Default Warning: OVER (ORDER BY x) defaults to RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, which groups equal x values together.",
    "Top-N Per Group: Prefer LATERAL + LIMIT N with a supporting composite index for sparse lookups; use ROW_NUMBER() for dense full-table scans.",
    "Null Safety: Wrap denominators in NULLIF(denom, 0) to prevent division-by-zero errors."
  ],
  "pitfalls": [
    "Using LAST_VALUE(col) OVER (ORDER BY ts) without extending the frame to UNBOUNDED FOLLOWING, returning the current row's value instead of the partition's last value.",
    "Omitting a tie-breaker (e.g., id) in ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC), producing non-deterministic results.",
    "Multiplying rows unintentionally by joining two 1:N tables before aggregating instead of pre-aggregating in CTEs."
  ],
  "checklist": [
    "Clean, formatted analytical SQL query with linear CTEs and explicit window frames.",
    "Tie-breaking and NULL/zero-division edge-case handling verified.",
    "Supporting composite index recommendation for PARTITION BY + ORDER BY keys.",
    "EXPLAIN (ANALYZE, BUFFERS) check confirming acceptable sort/memory usage."
  ]
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
