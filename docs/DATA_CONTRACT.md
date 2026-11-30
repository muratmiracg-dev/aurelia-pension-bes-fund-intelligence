# CSV contract and data lineage

UTF-8 comma-separated files. Ratios are decimals, not percentages. Dates use
`YYYY-MM-DD`. All prices are positive total-return NAV, in TRY, after fund expenses.

| File | Required columns |
|---|---|
| `funds.csv` | `fund_id,name,category,currency,data_class,source_url,source_asof` |
| `fund_prices.csv` | `date,fund_id,nav` |
| `benchmarks.csv` | `date,category,nav,data_class,source_url,source_asof` |

Optional metadata `annual_fee_assumption` describes the synthetic generator only.
It is not separately deducted by the analytical pipeline.

`fund_id` and the whitespace-normalized fund name are unique in metadata; `fund_id`
is also unique with date in prices. The five supported
categories are `Hisse Senedi`, `Borçlanma Araçları`, `Altın`, `Para Piyasası`, `Değişken`.
These are project groupings, not authoritative EGM peer assignments.

All funds and category benchmarks require at least 757 identical NAV dates. No
orphan fund IDs, missing dates, duplicate keys, zero/negative/infinite NAV or silent
currency conversion is allowed. Every source cutoff must cover its observations.
A one-day NAV ratio of 2/3x or below, or 1.5x or above, in any fund or benchmark series is
rejected with the file, entity and date: such a move signals a decimal shift, unit change
or unadjusted split rather than a market return.
NAV dates must be daily trading days: at least 90% of consecutive dates are at most three
calendar days apart (a weekend) and no gap exceeds 14 days (a holiday break such as a nine-day
Bayram passes). Every metric treats one row as one trading day (252 per year, one-day VaR,
`1Y` = last 252 rows), so weekly or monthly NAV is rejected rather than mis-annualised.
Peer-ranking period returns must be native finite numeric values; boolean and numeric-text
values are rejected rather than silently coerced.

`data_class` must be uniformly `SYNTHETIC` or `EXTERNAL`, including benchmarks.
External records require HTTPS provenance URLs and source-as-of dates. Source URLs
are recorded evidence, not downloaded by the application. The user must independently
validate distribution rights, split/distribution adjustments and comparability.

## Generated evidence

- `fund_metrics.csv`: fund × period; category rank, return and risk metrics.
- `portfolio_metrics.csv`: full-period portfolio metrics and walk-forward diagnostics.
- `data_quality.csv`: validation gates completed by ingestion.
- `dashboard_data.json`: common dates, full NAV histories, metrics and configuration.
- `manifest.json`: source CSV SHA-256 hashes, data class, dates and counts.
- `aurelia_pension.sqlite`: relational data and SQL reporting views.

Run a rebuild from the root after modifying input contracts. A default build regenerates
the synthetic files; `--data-dir` never rewrites supplied CSV inputs.

## Preflight validation

Run `python -m aurelia_pension validate --data-dir PATH --json` before building.
Validation reads the existing three CSVs, applies the same ingestion gates as the build,
and writes no files. Success returns JSON with `status: PASS`, counts, date coverage and
the thirteen controls. A data or filesystem error returns `status: FAIL`, an error message
and process exit code 2. Source URLs are provenance declarations, not independently
verified by these gates.

Identifiers are parsed as text in both metadata and prices: leading zeros and literal
`NA` are preserved. Empty observation dates and empty source cutoffs are rejected.
All five supported categories must be present during preflight, before any artifact
output is created. `serve --data-dir PATH` always validates and rebuilds the supplied
data before opening the localhost server.
