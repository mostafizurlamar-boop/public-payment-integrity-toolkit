# Changelog

## 0.1.0 - 2026-12-11

First release.

- Temporal Fraud Detection Benchmark: chronological train/evaluate split, a logistic-regression baseline, comparison of a model trained once against periodic retraining and an amount-ranking reference, and per-period alert volume, precision, recall and average precision.
- Reproducible report (Markdown, SVG charts, CSV and JSON) that records the data file hash, settings and library versions.
- Synthetic payment dataset generator with labelled test scenarios and designed-in change over time.
- Command-line interface: `ppit make-data` and `ppit benchmark`.
