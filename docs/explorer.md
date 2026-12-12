# Procurement Anomaly and Relationship Explorer

## Purpose

The explorer helps a reviewer find transactions and relationships that may deserve a closer look. It applies a small set of explained rules to a transaction file and writes each result as an alert that a person can investigate.

**An alert is a screening lead, not a finding of fraud.** Every rule here also fires on ordinary, legitimate activity. Only review by a qualified person, under the institution's own procedures, can establish what happened.

## Running it

```
ppit explore --data payments.csv --out out/explorer \
  --vendors vendors.csv --approval-threshold 10000
```

| Option | Meaning |
|---|---|
| `--data` | Transaction CSV. See [data_format.md](data_format.md). |
| `--vendors` | Optional vendor CSV with the vendor ID and an `address` column. Enables the shared-address rule. `vendor_name` and `registered_date` are used if present. |
| `--approval-threshold` | Optional. The approval limit used by the below-threshold rule. |
| `--invoice-col`, `--department-col`, `--address-col` | Column names, if they differ from `invoice_number`, `department_id` and `address`. |
| `--top` | Alerts per rule shown in full in the report (default 5). All alerts are always written to `alerts.csv`. |
| `--key` | A synthetic answer key. Adds a comparison of alerts with inserted scenarios. For synthetic data only. |

A rule is skipped, and the report says so, when the data it needs is absent.

An [example report](../examples/explorer_report/alerts_report.md) is included, produced from the synthetic dataset.

## The rules

| Rule | What it looks for | Needs |
|---|---|---|
| Repeated invoice details | More than one payment to a vendor with the same invoice number, or the same amount with invoice numbers that differ only by punctuation or trailing letters, within 30 days | An invoice number column |
| Unusually frequent payments to a vendor | Five or more payments to a vendor within 7 days, where that is far above the vendor's own earlier weekly rate, or where the vendor has under 28 days of history | Dates and vendor IDs |
| Payment much larger than the vendor's usual amount | A payment at least 3 times the median of the vendor's earlier payments and well outside their spread; the vendor must have at least 8 earlier payments | Amounts and vendor IDs |
| Several payments just below the approval threshold | Three or more payments to a vendor within 7 days, each within 10% below the threshold | `--approval-threshold` |
| Vendors registered at the same address | Two or more vendor records whose addresses match after normalising case, punctuation and common abbreviations | `--vendors` with an address |

Rules that compare a vendor with its history use only payments made before the one being assessed.

The settings above are defaults chosen for illustration. Change them from Python through `ExplorerConfig`, to suit an institution's payment patterns and the number of alerts its reviewers can handle.

## What an alert contains

Each alert carries what a reviewer needs to begin:

- **An explanation in a sentence or two,** with the figures. For example: "A payment of 24,310.00 to vendor V00112 on 2024-05-14 is 5.2 times the vendor's typical payment of 4,675.00, the median of 23 earlier payments. The largest earlier payment was 7,900.00."
- **Evidence:** the specific numbers the rule used.
- **The transactions involved,** with IDs, dates, amounts, invoice numbers and departments.
- **What to check:** practical first steps for that rule.
- **Ordinary explanations:** the legitimate reasons that most often account for the pattern.

Within a rule, alerts are ordered by a stated strength measure, such as the multiple of the vendor's typical payment. Strength orders the work. It is not a probability of wrongdoing.

## Output files

| File | Content |
|---|---|
| `alerts_report.md` | Summary, each rule's guidance, and the strongest alerts in full |
| `alerts.csv` | Every alert, one per row, with explanation, evidence, checks and transaction IDs |
| `alerts.json` | The same in structured form |
| `graph_nodes.csv`, `graph_edges.csv` | Relationship data |

## Relationship data

The explorer writes the relationships in the data as a graph: vendors, departments and addresses are nodes; a `paid` edge links a department to a vendor it paid, with the number and total value of payments; a `registered_at` edge links a vendor to its address.

The two CSV files use the `Id`/`Label` and `Source`/`Target`/`Weight` headers that graph tools such as Gephi import directly.

This release builds the relationship data and one relationship rule. It does not draw the graph. A visual view of relationships among vendors, payments, departments and addresses is planned for a later version.

## Limitations

- The rules find only the patterns they describe. No alert on a transaction or vendor says nothing about it.
- Many alerts will have ordinary explanations. On the synthetic example, between a quarter and a half of the transactions flagged by some rules belong to no inserted scenario.
- A vendor with little history cannot be compared with its own past.
- Address matching is by normalised text. It misses addresses written differently and matches unrelated businesses in one building.
- The rules have not been evaluated on real payment data. How many alerts they raise, and how many are worth a reviewer's time, can only be learned from an institution's own data and recorded review outcomes.

## Python interface

```python
import pandas as pd
from ppit.explorer import ExplorerConfig, run_explorer
from ppit.io import load_transactions

df = load_transactions("examples/data/synthetic_payments.csv")
vendors = pd.read_csv("examples/data/synthetic_vendors.csv", dtype={"vendor_id": str})
result = run_explorer(df, ExplorerConfig(approval_threshold=10_000, frequency_min_count=6), vendors=vendors)

for alert in result.alerts[:3]:
    print(alert.alert_id, alert.rule, "-", alert.explanation)
```
