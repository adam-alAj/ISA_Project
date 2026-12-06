#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -x .venv/bin/python ]]; then
  PYTHON=.venv/bin/python
elif command -v python3.12 >/dev/null 2>&1; then
  PYTHON=python3.12
elif command -v python3.11 >/dev/null 2>&1; then
  PYTHON=python3.11
elif command -v python >/dev/null 2>&1; then
  PYTHON=python
else
  echo 'No usable Python 3.11/3.12 interpreter found. Create the README venv and install requirements.txt.' >&2
  exit 2
fi

mkdir -p reports/qa/evidence
checks_failed=0
# Run all tests without coverage first. Coverage instrumentation slows the
# wall-clock-budgeted planners and can turn otherwise valid UI runs into
# time_budget_exceeded results.
if ! "$PYTHON" -m pytest -q -ra 2>&1 | tee reports/qa/evidence/pytest_full.log; then
  echo 'FAIL: full pytest suite' >&2
  checks_failed=1
fi

# Measure core statement coverage separately; UI worker timing tests are
# exercised above without instrumentation. Keep the project's 85% gate.
if ! "$PYTHON" -m pytest -q -ra tests --ignore=tests/ui \
  --cov=src.environment --cov=src.robot --cov=src.algorithms \
  --cov=src.coverage --cov=src.analytics \
  --cov-report=term-missing --cov-report=html:reports/qa/coverage_html \
  --cov-fail-under=85 2>&1 | tee reports/qa/evidence/pytest_coverage.log; then
  echo 'FAIL: core coverage suite/85% threshold' >&2
  checks_failed=1
fi

# Repeat the responsiveness gate in fresh pytest processes to expose intermittent stalls.
for run in 1 2 3 4 5; do
  echo "P6 responsiveness repetition ${run}/5"
  if ! "$PYTHON" -m pytest -q -s \
      tests/ui/test_p6_gate.py::test_p6_department_coverage_responsiveness_through_terminal_stop \
      2>&1 | tee "reports/qa/evidence/p6_responsiveness_run_${run}.log"; then
    echo "FAIL: P6 responsiveness repetition ${run}" >&2
    checks_failed=1
  fi
done
if "$PYTHON" -m ruff --version >/dev/null 2>&1; then
  if ! "$PYTHON" -m ruff check src tests scripts; then checks_failed=1; fi
else
  echo 'SKIP: ruff is not installed in this interpreter.'
fi
if [[ "$checks_failed" -ne 0 ]]; then
  echo 'One or more regression, coverage, repeatability, or lint checks failed.' >&2
  exit 1
fi
echo 'PASS: regression suite, coverage, five P6 responsiveness runs, and available lint checks completed.'
