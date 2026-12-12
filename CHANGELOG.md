# Changelog

## 0.3.0 - 2026-12-11

- Procurement Anomaly and Relationship Explorer: `ppit explore` applies five explained rules (repeated invoice details, unusually frequent payments, payments much larger than a vendor's usual amount, clusters just below an approval threshold, vendors sharing an address). Each alert carries an explanation, evidence, the transactions involved, what to check and common ordinary explanations. Relationship data is written as node and edge tables.
- Synthetic Healthcare Claims Test Generator: `ppit make-claims` writes fictional claims with six inserted scenarios and an answer key; `ppit check-claims` runs explained checks and scores them against the key.
- Pilot Evaluation and Reviewer Report Kit: `ppit pilot-kit` copies four templates covering the pilot plan, review capacity and measures, the results report, and the record of authorised disclosure.
- Contributing guide.

## 0.2.0 - 2026-12-11

- Payment and Procurement Drift Monitor: `ppit drift` compares a recent period with a reference period across payment amounts, payment frequency, vendor activity, categorical fields and a model's alert rate, and writes a plain-language report. Every report states that a change in patterns does not prove a change in fraud or in model accuracy.
- Reviewer-workload measures in the benchmark: review hours, alerts over capacity, alerts reviewed per known positive found, and alerts needed to reach 50% and 80% recall.
- `scored_transactions.csv` now covers the training window as well as the evaluation periods, so the drift monitor can compare alert rates between them.
- Optional streaming change detection on a model's alert stream using River's ADWIN detector.
- Notes on related open-source tools (River, Alibi Detect).

## 0.1.0 - 2026-12-11

First release.

- Temporal Fraud Detection Benchmark: chronological train/evaluate split, a logistic-regression baseline, comparison of a model trained once against periodic retraining and an amount-ranking reference, and per-period alert volume, precision, recall and average precision.
- Reproducible report (Markdown, SVG charts, CSV and JSON) that records the data file hash, settings and library versions.
- Synthetic payment dataset generator with labelled test scenarios and designed-in change over time.
- Command-line interface: `ppit make-data` and `ppit benchmark`.
