#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="056"
SKILL_SLUG="sql-window-functions-cte-analytics"
REPO_URL="https://github.com/vbc-official/sql-window-functions-cte-analytics.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Analytical Question" "Exact metric definitions, grouping dimensions, tie-breaking rules, and time granularity."
  printf '  - %s: %s\n' "Source Tables & Volume" "Fact/dimension table schemas and approximate row counts in the query window."
  printf '  - %s: %s\n' "SQL Dialect" "PostgreSQL, DuckDB, ClickHouse, BigQuery, or MySQL 8+."
  printf '  - %s: %s\n' "Performance Target" "Interactive dashboard (< 500 ms) vs scheduled batch report."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Clean, formatted analytical SQL query with linear CTEs and explicit window frames."
  printf '%s\n' "2. [ ] Tie-breaking and NULL/zero-division edge-case handling verified."
  printf '%s\n' "3. [ ] Supporting composite index recommendation for PARTITION BY + ORDER BY keys."
  printf '%s\n' "4. [ ] EXPLAIN (ANALYZE, BUFFERS) check confirming acceptable sort/memory usage."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
