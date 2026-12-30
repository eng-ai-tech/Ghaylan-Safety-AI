# YouTube Trend Classifier

**Academic applied machine learning project** — Ghailan Al-Hamzi | ENG AI TECH

## Problem
Estimate whether a video belongs to a high-view category relative to the country's historical trending-video distribution.

## Implementation
- `train_model.py`: load country-level CSV files, derive temporal and text-length features, impute, encode, fit a Random Forest classifier, evaluate, export artifacts.
- `app.py`: Flask inference API with video-upload validation, metadata extraction and form-based feature input.
- `gunicorn.conf.py`: existing server configuration.

The prediction uses the supplied tabular features, not visual content; the video itself is inspected for metadata only. The target is defined as views at or above the country's 75th percentile **within the available trending dataset**, not a guarantee of real-world virality.

## Setup
Create a Python environment and install `requirements.txt`. Supply authorized files matching `data/*_Trending.csv`, including trending_date, publish_time, views, category_id, title, description and tags. Run `python train_model.py` to create local model artifacts. Run `python app.py` for the API, then visit `/api/health`. The original HTML template is not included; the home page will not render until it is restored.

## Evaluation and limitations
The original code reports accuracy, precision, recall and F1; no dataset or saved metrics were available for this import, so no numerical results are claimed. The split is random and the label threshold is computed before splitting. For a rigorous prospective study, use a chronological or grouped split and fit thresholds on the training data only. A trusted, locally trained model is required before inference. Model weights and raw data are intentionally excluded.

**Status:** source snapshot; training, saved model artifacts and inference successfully smoke-tested using 128 synthetic rows. The original dataset, real-data metrics, original HTML template and end-to-end Flask execution remain unverified. See the [validation report](../VALIDATION.md) and [reproducible test](../tests/verify_portfolio.py).
