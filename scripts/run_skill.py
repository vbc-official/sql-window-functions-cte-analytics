#!/usr/bin/env python3
"""Python runner and input validator for sql-window-functions-cte-analytics."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
