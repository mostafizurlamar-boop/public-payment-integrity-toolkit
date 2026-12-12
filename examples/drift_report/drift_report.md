# Payment and Procurement Drift Monitor: report

> **Read this first.** A change in transaction patterns does not by itself prove that fraud has increased or that a model has become inaccurate. Confirming a change in model performance requires suitable outcome labels for the recent period.

## Summary

- **Reference period:** 2023-01-02 up to but not including 2024-01-01 (7,967 transactions).
- **Recent period:** 2024-10-01 to 2024-12-31 (2,709 transactions).
- **Checks run:** 8. Material difference: 2. Moderate difference: 1. Similar to reference: 5.

Differences found:

- **Moderate.** The recent weekly number of payments differs moderately from the reference period.
- **Material.** A large share of recent payments goes to vendors that were absent from the reference period.
- **Material.** The recent mix of values in 'payment_method' differs materially from the reference period. Values not present in the reference period: instant_transfer.

## All checks

| Area | Measure | Reference period | Recent period | Statistic | p-value | Level |
|---|---|---|---|---|---|---|
| Payment amounts | Distribution of payment amounts | median 2,453.63; 95th percentile 14,620.60 | median 2,850.21; 95th percentile 13,792.77 | PSI 0.017; KS 0.058 | < 0.001 | Stable |
| Payment frequency | Payments per week | 153.2 per week | 206.1 per week | change +34.5% | not tested | Moderate |
| Payment frequency | Payments per active vendor per month | mean 2.89; 12.5% of vendor-months with 6 or more | mean 2.91; 13.1% of vendor-months with 6 or more | PSI 0.008 | not tested | Stable |
| Vendor activity | Payments to vendors not seen in the reference period | 356 vendors active | 16.0% of payments and 17.0% of value go to 72 vendors not seen before | share 0.160 | not tested | Material |
| Vendor activity | Share of total value paid to the 10 largest vendors | 22.7% | 20.3% | change -2.4 points | not tested | Stable |
| Categories | Mix of values in 'payment_method' | most common: ach (55.1%) | most common: ach (54.3%) | PSI 1.957 | < 0.001 | Material |
| Categories | Mix of values in 'department_id' | most common: D10 (11.3%) | most common: D10 (10.4%) | PSI 0.006 | 0.366 | Stable |
| Model alert rate | Share of transactions alerted ('alert_static') | 2.01% (160 of 7,967) | 2.62% (71 of 2,709) | change +30.5% | 0.058 | Stable |

## Month by month since the reference period

Each month after the reference period is compared with the whole reference period. This shows when a difference began and whether it is growing.

![Amount PSI by period](amount_psi_by_period.svg)

| Month | Transactions | Median amount | Amount PSI | Payments to vendors not seen in reference | Alert rate |
|---|---|---|---|---|---|
| 2024-01 | 725 | 2,950.00 | 0.028 | 1.8% | 2.21% |
| 2024-02 | 742 | 2,304.12 | 0.016 | 2.4% | 2.83% |
| 2024-03 | 764 | 2,208.31 | 0.020 | 3.1% | 2.09% |
| 2024-04 | 795 | 2,575.60 | 0.019 | 6.7% | 1.76% |
| 2024-05 | 783 | 2,657.81 | 0.024 | 6.8% | 3.07% |
| 2024-06 | 848 | 2,456.07 | 0.031 | 8.6% | 2.71% |
| 2024-07 | 808 | 2,781.86 | 0.022 | 9.7% | 2.35% |
| 2024-08 | 834 | 2,992.63 | 0.033 | 10.4% | 2.64% |
| 2024-09 | 859 | 2,710.33 | 0.021 | 14.1% | 2.10% |
| 2024-10 | 924 | 2,711.64 | 0.023 | 15.9% | 3.46% |
| 2024-11 | 894 | 3,107.52 | 0.033 | 14.1% | 1.68% |
| 2024-12 | 891 | 2,835.82 | 0.010 | 18.0% | 2.69% |

## What a reviewer can do next

1. **Look for an ordinary explanation.** New contracts, price changes, a new financial year, a change of payment system, a reorganisation, or a change in how the data is extracted all alter these measures without any wrongdoing.
2. **Check the data pipeline.** Confirm that the recent file is complete and that no field has changed meaning, units or format.
3. **If the alert rate has moved, sample the alerts.** Reviewing a sample from the recent period shows whether the model is reacting to something of interest or to the ordinary change found in step 1.
4. **If recent outcome labels exist, measure performance directly.** Run `ppit benchmark` over a period that includes them. Only labels can show whether precision or recall has changed.
5. **Record what was found and decided,** including a decision to take no action.

## How levels are assigned

Levels are assigned from the size of a difference, using the rule-of-thumb cut-offs below. They can be changed for a run. p-values are shown for information: with thousands of transactions, very small differences are statistically significant, so significance alone is not used to assign a level.

| Statistic | Moderate from | Material from |
|---|---|---|
| Population Stability Index (PSI) | 0.1 | 0.25 |
| Relative change in weekly payments or in alert rate | 20% | 50% |
| Share of payments to vendors not seen in the reference period | 5% | 15% |
| Change in the 10 largest vendors' share of value | 5 points | 10 points |

A change in alert rate is reported as similar to the reference when a two-proportion test gives p of 0.05 or more, whatever its size.

## Limitations

- A change in transaction patterns does not by itself prove that fraud has increased or that a model has become inaccurate. Confirming a change in model performance requires suitable outcome labels for the recent period.
- The monitor compares distributions. It cannot tell a harmless change from a harmful one.
- A result of no difference does not show that a model is still accurate. A model can lose accuracy while the measured distributions stay the same.
- The share of payments to vendors not seen before grows with the gap between the two periods and with a shorter reference period. Compare like with like.
- Where the reference period is the data a model was trained on, its alert rate there is fixed by how the threshold was set, and a moderate rise afterwards is common for any model.

## Reproducing this report

```
ppit drift --data examples/data/synthetic_payments.csv --out examples/drift_report --reference-start 2023-01-02 --reference-end 2024-01-01 --recent-start 2024-10-01 --recent-end 2024-12-31 --period M --categorical payment_method,department_id --scores examples/benchmark_report/scored_transactions.csv --alert-col alert_static
```

| Input | Value |
|---|---|
| Data file | `examples/data/synthetic_payments.csv` |
| SHA-256 | `9dd7cc459e2778fd170c9dd3120cb1bbaaacc3cef5a669257a5467307a89d752` |

| Software | Version |
|---|---|
| public-payment-integrity-toolkit | 0.3.0 |
| python | 3.12.10 |
| numpy | 2.5.4 |
| pandas | 3.1.1 |
| scikit-learn | 1.9.1 |
| scipy | 1.18.1 |

Files written alongside this report: `drift_checks.csv`, `drift_by_period.csv`, `drift.json` and the chart. The report contains no timestamp, so a repeat run with the same inputs and library versions produces identical files.
