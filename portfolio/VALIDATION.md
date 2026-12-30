# Portfolio validation

These checks were executed on 2026-12-31 (local date), using Python 3.12.16 and the package versions in [requirements-smoke.txt](requirements-smoke.txt). They check the available public code and fixtures, not real-world model quality.

## Reproduce

From the repository root:

```bash
python -m venv .venv
# Activate the virtual environment for your OS
python -m pip install -r portfolio/requirements-smoke.txt
python portfolio/tests/verify_portfolio.py
```

## Observed results

| Check | Observed result | Scope |
|---|---|---|
| YouTube classifier | PASS — 128 generated rows, 26 test rows; training, artifact creation, model loading, inference, probability and metric range checks | Synthetic smoke test only |
| Databricks fixture | PASS — 9 records, 6 valid rows, 5 completed orders, USD 650 revenue | Independent Python reference calculation from actual SQL fixture; no Databricks runtime execution |
| Orange workflow | PASS — XML parsed, 17 widgets, 27 links with valid endpoint references | Static graph check; Orange runtime not executed |

## Evidence limitations

- The original YouTube training data and HTML template are missing; the Flask API has not been tested end to end.
- No accuracy value on real data is available. The original training label threshold is computed before splitting and needs correction before a rigorous external evaluation.
- SQL fixture results are illustrative and not production analytics.
- Orange widget execution and results require authorized data and the Orange environment.
- Industrial safety and photovoltaic projects remain design-stage concepts in this repository, not validated deployed systems.

All three checks passed using the committed source files, with no real-data performance claim. No private data or generated model weights are included.
