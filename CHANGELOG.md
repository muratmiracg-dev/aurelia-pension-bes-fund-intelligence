# Change notes

## 9 December 2026 — SQLite warehouse covered by the stale-artifact guard

### Fixed
- `tests/test_artifacts.py` compared every text artifact with a fresh build but skipped
  `artifacts/aurelia_pension.sqlite` because the file is not byte-identical between runs, so
  a stale warehouse (old metrics, a missing backtest column or an outdated view) passed CI.
  The test now compares the committed database with a fresh build by schema and content: the
  SQL of every table, view and index and every row of every table and view (floats at 10
  significant digits). The README and validation record also quoted 43 / 63 tests and 12
  quality gates; they now say 66 tests and 13 gates.

## 1 December 2026 — Daily-frequency ingestion control

### Fixed
- Weekly or monthly NAV files passed every ingestion control, yet every metric treats one row
  as one trading day: volatility was scaled by sqrt(252), "1Y" meant the last 252 rows (about
  five years of weekly data), annual return used 252 rows per year and VaR was labelled
  one-day. `load()` now requires daily trading-day dates (>= 90% of gaps <= 3 calendar days,
  none longer than 14 days; holiday breaks such as a nine-day Bayram pass) and reports the
  new "Daily observation frequency" control (13 controls). Demo results are unchanged.

## 20 November 2026 — Statistical VaR backtest

### Added
- The walk-forward VaR diagnostic reported only an exception count and rate, and the
  dashboard itself said an independence test was still needed. It now reports Kupiec
  unconditional-coverage, Christoffersen independence and conditional-coverage
  likelihood-ratio statistics with p-values (CSV, SQLite, manifest and dashboard).
  A sequence with exactly 5% exceptions that all fall on consecutive days now shows a
  clustering failure instead of looking perfect.

## 14 November 2026 — Stale-artifact guard effective in CI

### Fixed
- CI ran `python -m aurelia_pension build` in the checkout before the tests. The build
  rewrites `artifacts/` and `data/demo/`, so `tests/test_artifacts.py` compared a fresh
  build with itself and `tests/test_engine.cjs` read freshly built data: a stale committed
  snapshot passed CI. Tests now run on the committed files first; the build runs afterwards
  as a smoke test.

### Changed
- CI matrix adds Python 3.13 (already a documented local environment).

## 5 November 2026 — Ingestion controls fully tested

### Fixed
- Non-numeric NAV values (`abc`, `nan`, blank) were rejected by a raw pandas parse error
  ("Unable to parse string 'nan' at position 5", where the position was not the CSV row)
  instead of the NAV control. They now fail the NAV control with the file, spreadsheet row
  and offending value, for example
  `NAV values must be finite and strictly positive numbers: fund_prices.csv row 7 has abc`.

### Added
- `tests/test_data_contract.py` (12 tests) exercises the 11 previously untested rejection
  paths of `load()`: missing columns, header-only tables, duplicate or blank fund IDs, non-TRY
  currency, fund/benchmark data-class mismatch, blank names, non-positive, non-finite or
  non-numeric NAV, a missing benchmark category, histories shorter than 757 dates, and fund or
  benchmark observations after the declared source cutoff. `data.py` coverage is now 100%.

## 1 November 2026 — Committed report brought in line with current controls

### Fixed
- The bundled dashboard, `manifest.json`, `dashboard_data.json`, `data_quality.csv` and
  SQLite snapshot were generated before the *Unique fund names* control was added and
  still reported 10 of 11 ingestion gates. They are regenerated from the current code.
- README, Turkish summary, validation record and data contract now state 43 Python tests
  and 11 ingestion controls.
- The *Veri & yöntem* screen now HTML-escapes the reporting date range like every other
  data-derived string (defence in depth for `--data-dir` inputs; flagged by CodeQL).

### Added
- `tests/test_artifacts.py`: rebuilds the report in a temporary directory and fails if the
  committed demo inputs or text artifacts differ, so CI catches a stale snapshot.

Financial formulas, model weights and fund-level results are unchanged.

## 24 September 2026 — Documentation and ingestion reliability

### Added
- English README: project banner, live CI badges, guided walkthrough, architecture,
  metric conventions, SQL examples, command reference and troubleshooting.
- Turkish documentation for validation, external inputs and review workflows.
- Read-only `validate` command with optional JSON output and explicit exit status.
- Executable SQLite examples for peer leaders, portfolio risk and data reconciliation.
- Seven regression tests; 32 Python tests in total.

### Fixed
- `serve --data-dir` now rebuilds explicitly supplied inputs before serving.
  Invalid inputs stop startup instead of displaying an older snapshot.
- CSV identifiers preserve leading zeros and literal text labels such as `NA`.
- Category compatibility is enforced at ingestion, including standalone validation.
- Blank observation dates and source cutoffs are rejected explicitly.

Financial formulas, model weights and the bundled synthetic snapshot are unchanged.
