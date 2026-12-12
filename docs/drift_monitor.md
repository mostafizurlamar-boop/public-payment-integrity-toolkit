# Payment and Procurement Drift Monitor

## Purpose

A screening model is developed on data from one period and used on data from another. The monitor warns an analyst when recent transactions look materially different from the data the model was developed on, and says where the difference lies in words a reviewer can act on. A finding reads, for example: "The recent distribution of payment amounts differs materially from the reference period."

## The limitation that governs every result

**A change in transaction patterns does not by itself prove that fraud has increased or that a model has become inaccurate. Confirming a change in model performance requires suitable outcome labels for the recent period.**

The monitor describes data. Prices rise, contracts change, a financial year turns over, a payment system is replaced. All of these move the measures below without any wrongdoing. The reverse also holds: a result of no difference does not show that a model is still accurate.

The statement above is printed at the top of every report the monitor writes.

## Running it

```
ppit drift --data payments.csv --out out/drift \
  --reference-end 2024-01-01 --recent-start 2024-10-01 \
  --categorical payment_method,department_id
```

| Option | Meaning |
|---|---|
| `--reference-end` | First day after the reference period. Required. Usually the model's training cut-off. |
| `--reference-start` | First day of the reference period. Default: the start of the file. |
| `--recent-start` | First day of the recent period. Default: the last 90 days of the file. |
| `--recent-end` | Last day of the recent period. Default: the end of the file. |
| `--categorical` | Comma-separated categorical columns to compare. |
| `--alert-col` | A 0/1 column marking transactions a model alerted on. |
| `--scores` | A separate CSV holding the transaction ID and the alert column, joined to the data by ID. |
| `--period` | `M` or `Q`: the period used in the over-time table. |

To include a model's alert rate, pass the scored file written by the benchmark:

```
ppit benchmark --data payments.csv --out out/benchmark --train-end 2024-01-01
ppit drift --data payments.csv --out out/drift --reference-end 2024-01-01 --recent-start 2024-10-01 \
  --scores out/benchmark/scored_transactions.csv --alert-col alert_static
```

An [example report](../examples/drift_report/drift_report.md) is included, produced from the synthetic dataset.

## What is checked

| Area | Measure | Statistic used for the level |
|---|---|---|
| Payment amounts | Distribution of amounts | Population Stability Index (PSI) over ten bins set at the reference period's deciles. A Kolmogorov-Smirnov test is shown for information. |
| Payment frequency | Payments per week | Relative change in the weekly mean |
| Payment frequency | Payments per active vendor per month | PSI over the bins 1, 2, 3, 4 to 5, and 6 or more |
| Vendor activity | Payments to vendors not seen in the reference period | Share of recent payments |
| Vendor activity | Share of value paid to the ten largest vendors | Change in percentage points |
| Categories | Mix of values in each named column | PSI over categories. A chi-square test is shown for information. Values absent from the reference period are listed. |
| Model alert rate | Share of transactions alerted | Relative change, reported only when a two-proportion test gives p below 0.05 |

The report also compares each month or quarter after the reference period with the whole reference period, which shows when a difference began and whether it is growing.

## Levels

Each check is given one of three levels: similar to the reference, moderate difference, or material difference. The cut-offs are printed in every report.

| Statistic | Moderate from | Material from |
|---|---|---|
| PSI | 0.10 | 0.25 |
| Relative change in weekly payments or alert rate | 20% | 50% |
| Share of payments to vendors not seen before | 5% | 15% |
| Change in the ten largest vendors' share of value | 5 points | 10 points |

These are rules of thumb. The PSI cut-offs of 0.10 and 0.25 are a long-standing convention in credit-scoring practice, not a statistical law. Set your own from Python with `DriftThresholds` once you have seen how the measures behave on your institution's data across ordinary periods.

Levels are based on the size of a difference, not on statistical significance. With thousands of transactions, a difference too small to matter will still be statistically significant.

## What to do with a finding

1. Look for an ordinary explanation: new contracts, price changes, a new financial year, a change of payment system, a reorganisation, or a change in how the data is extracted.
2. Check the data pipeline: is the recent file complete, and has any field changed meaning, units or format?
3. If the alert rate has moved, review a sample of recent alerts.
4. If recent outcome labels exist, run the benchmark over a period that includes them. Only labels can show whether precision or recall has changed.
5. Record what was found and decided, including a decision to take no action.

## Things to watch for

- The share of payments going to vendors not seen before grows with the gap between the two periods and with a shorter reference period. Compare periods of similar length and separation.
- Where the reference period is a model's training data, its alert rate there is fixed by how the threshold was chosen. A moderate rise on later data is common for any model.
- Seasonal patterns look like drift when the two periods cover different parts of the year. Where a year or more of history exists, compare with the same months a year earlier.

## Python interface

```python
from ppit.drift import DriftConfig, DriftThresholds, run_drift
from ppit.io import load_transactions

df = load_transactions("examples/data/synthetic_payments.csv")
config = DriftConfig(
    reference_end="2024-01-01",
    recent_start="2024-10-01",
    categorical=["payment_method"],
    thresholds=DriftThresholds(psi_moderate=0.05),
)
for check in run_drift(df, config).checks:
    print(check.level, "-", check.statement)
```

## Streaming detection with River

The monitor compares two fixed windows. Where transactions are scored continuously, `ppit.drift.streaming.detect_alert_rate_changes` passes a chronological 0/1 alert stream through the ADWIN detector from the [River](https://github.com/online-ml/river) library and returns the points at which a change in the alert rate was signalled. River is optional: `pip install river`.

```python
import pandas as pd
from ppit.drift.streaming import detect_alert_rate_changes

scored = pd.read_csv("out/benchmark/scored_transactions.csv")
for change in detect_alert_rate_changes(scored["alert_static"], dates=scored["date"]):
    print(change)
```

A detector signals some time after a change begins. The same limitation applies: a signalled change is a change in the data.

See [related_tools.md](related_tools.md) for how this monitor relates to River and Alibi Detect.
