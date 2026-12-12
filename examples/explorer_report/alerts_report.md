# Procurement Anomaly and Relationship Explorer: screening leads

> **Read this first.** An alert is a screening lead, not a finding of fraud. Each one describes a pattern that may deserve a closer look and that also arises from ordinary, legitimate activity. Only review by a qualified person, under the institution's own procedures, can establish what happened.

## Summary

17,834 transactions to 442 vendors were screened, dated 2023-01-02 to 2024-12-31. 454 alerts were raised.

| Rule | Alerts | Transactions involved | Value involved |
|---|---|---|---|
| Repeated invoice details | 75 | 150 | 628,392.72 |
| Unusually frequent payments to a vendor | 47 | 277 | 1,574,091.61 |
| Payment much larger than the vendor's usual amount | 280 | 280 | 6,570,819.59 |
| Several payments just below the approval threshold | 36 | 138 | 1,306,301.89 |
| Vendors registered at the same address | 16 | n/a | 5,901,718.23 |

The value involved is the total of the payments an alert refers to. It is not an estimate of loss.

## How to use this report

1. Each rule below says what it looks for, what a reviewer can check, and the ordinary explanations that most often account for the pattern.
2. The 5 strongest alerts for each rule are shown in full. Every alert is in `alerts.csv`, with its explanation, evidence and transaction IDs.
3. Within a rule, alerts are ordered by the strength measure stated for that rule. Strength orders the work. It is not a probability of wrongdoing.
4. Record the outcome of each review. Recorded outcomes are what make it possible to measure whether a rule is useful.

## Repeated invoice details

**Looks for:** More than one payment to a vendor carrying the same invoice number, or the same amount with invoice numbers that differ only by punctuation or trailing letters.

**Ordered by:** Value paid beyond the first payment.

**What to check:**

- Compare the invoices and supporting documents for each payment.
- Confirm whether the later payment was a reissue, a correction or an instalment.
- Check whether a refund or credit note already offsets the repeat.

**Ordinary explanations:**

- Instalments or part payments against one invoice.
- A payment that failed or was returned, then reissued.
- A vendor that reuses invoice numbers across years or sites.

### 75 alert(s); the strongest 5 shown

#### A0001: vendor V00077

2 payments to vendor V00077 carry the same invoice number: 28,596.38 on 2024-09-10 (invoice INV-00077-0078); 28,596.38 on 2024-09-16 (invoice INV-00077-0078).

| Evidence | Value |
|---|---|
| Payments | 2 |
| Days between first and last | 6 |
| Value beyond the first payment | 28,596.38 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T014524 | 2024-09-10 | 28,596.38 | INV-00077-0078 | D01 |
| T014701 | 2024-09-16 | 28,596.38 | INV-00077-0078 | D01 |

#### A0002: vendor V00077

2 payments to vendor V00077 carry the same invoice number: 18,638.57 on 2023-12-19 (invoice INV-00077-0048); 18,638.57 on 2024-01-02 (invoice INV-00077-0048).

| Evidence | Value |
|---|---|
| Payments | 2 |
| Days between first and last | 14 |
| Value beyond the first payment | 18,638.57 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T007677 | 2023-12-19 | 18,638.57 | INV-00077-0048 | D10 |
| T007994 | 2024-01-02 | 18,638.57 | INV-00077-0048 | D10 |

#### A0003: vendor V00105

2 payments to vendor V00105 carry the same invoice number: 12,862.01 on 2023-09-21 (invoice INV-00105-0013); 12,862.01 on 2023-10-02 (invoice INV-00105-0013).

| Evidence | Value |
|---|---|
| Payments | 2 |
| Days between first and last | 11 |
| Value beyond the first payment | 12,862.01 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T005609 | 2023-09-21 | 12,862.01 | INV-00105-0013 | D04 |
| T005818 | 2023-10-02 | 12,862.01 | INV-00105-0013 | D04 |

#### A0004: vendor V00331

2 payments to vendor V00331 carry the same invoice number: 12,221.37 on 2023-12-28 (invoice INV-00331-0007); 12,221.37 on 2023-12-31 (invoice INV-00331-0007).

| Evidence | Value |
|---|---|
| Payments | 2 |
| Days between first and last | 3 |
| Value beyond the first payment | 12,221.37 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T007933 | 2023-12-28 | 12,221.37 | INV-00331-0007 | D07 |
| T007967 | 2023-12-31 | 12,221.37 | INV-00331-0007 | D07 |

#### A0005: vendor V00154

2 payments to vendor V00154 carry the same invoice number: 12,106.98 on 2024-12-09 (invoice INV-00154-0017); 12,106.98 on 2024-12-28 (invoice INV-00154-0017).

| Evidence | Value |
|---|---|
| Payments | 2 |
| Days between first and last | 19 |
| Value beyond the first payment | 12,106.98 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T017162 | 2024-12-09 | 12,106.98 | INV-00154-0017 | D08 |
| T017771 | 2024-12-28 | 12,106.98 | INV-00154-0017 | D08 |

## Unusually frequent payments to a vendor

**Looks for:** A run of payments to one vendor within a few days that is well above the vendor's own earlier rate, or a rapid run of payments to a vendor with little or no history.

**Ordered by:** Number of payments in the run.

**What to check:**

- Identify the purchase orders or contracts behind each payment.
- Check whether the payments relate to one piece of work billed in parts.
- For a new vendor, review how and when it was set up and who approved it.

**Ordinary explanations:**

- A backlog of invoices cleared together, for example at period end.
- A new contract with frequent scheduled billing.
- Seasonal or emergency work.

### 47 alert(s); the strongest 5 shown

#### A0076: vendor V00426

Vendor V00426 received 11 payments totalling 53,500.00 in 11 day(s), from 2024-08-02 to 2024-08-12. The run begins with the vendor's first payment in the file, so there is no history to compare with.

| Evidence | Value |
|---|---|
| Payments in the run | 11 |
| Length of the run | 11 day(s) |
| Earlier activity | none: the run begins with the vendor's first payment in the file |
| Share of the run's payments that are whole hundreds | 100% |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T013511 | 2024-08-02 | 3,000.00 | INV-00426-0001 | D03 |
| T013515 | 2024-08-04 | 3,000.00 | INV-00426-0002 | D03 |
| T013516 | 2024-08-04 | 4,500.00 | INV-00426-0003 | D03 |
| T013590 | 2024-08-06 | 8,500.00 | INV-00426-0004 | D03 |
| T013637 | 2024-08-07 | 7,000.00 | INV-00426-0005 | D03 |
| T013681 | 2024-08-08 | 4,000.00 | INV-00426-0006 | D03 |
| T013714 | 2024-08-10 | 6,500.00 | INV-00426-0007 | D03 |
| T013715 | 2024-08-11 | 2,000.00 | INV-00426-0008 | D03 |
| T013750 | 2024-08-12 | 7,500.00 | INV-00426-0009 | D03 |
| T013751 | 2024-08-12 | 5,500.00 | INV-00426-0010 | D03 |
| T013752 | 2024-08-12 | 2,000.00 | INV-00426-0011 | D03 |

#### A0077: vendor V00096

Vendor V00096 received 9 payments totalling 56,246.43 in 8 day(s), from 2024-03-29 to 2024-04-05. Over the 444 days before, the vendor received 76 payments, an average of 1.20 a week.

| Evidence | Value |
|---|---|
| Payments in the run | 9 |
| Length of the run | 8 day(s) |
| Earlier activity | 76 payments in 444 days (1.20 a week) |
| Share of the run's payments that are whole hundreds | 0% |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T010169 | 2024-03-29 | 5,940.34 | INV-00096-0076 | D03 |
| T010170 | 2024-03-29 | 5,799.42 | INV-00096-0077 | D10 |
| T010209 | 2024-04-01 | 9,338.02 | INV-00096-0078 | D10 |
| T010271 | 2024-04-03 | 7,282.71 | INV-00096-0079 | D10 |
| T010272 | 2024-04-03 | 5,088.46 | INV-00096-0080 | D10 |
| T010306 | 2024-04-04 | 5,788.11 | INV-00096-0081 | D10 |
| T010307 | 2024-04-04 | 5,683.63 | INV-00096-0082 | D03 |
| T010347 | 2024-04-05 | 5,977.80 | INV-00096-0083 | D10 |
| T010348 | 2024-04-05 | 5,347.94 | INV-00096-0084 | D10 |

#### A0078: vendor V00396

Vendor V00396 received 8 payments totalling 47,938.82 in 5 day(s), from 2024-10-14 to 2024-10-18. Over the 161 days before, the vendor received 29 payments, an average of 1.26 a week.

| Evidence | Value |
|---|---|
| Payments in the run | 8 |
| Length of the run | 5 day(s) |
| Earlier activity | 29 payments in 161 days (1.26 a week) |
| Share of the run's payments that are whole hundreds | 0% |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T015532 | 2024-10-14 | 557.11 | INV-00396-0030 | D08 |
| T015533 | 2024-10-14 | 9,547.85 | INV-00396-0031 | D12 |
| T015559 | 2024-10-15 | 9,435.08 | INV-00396-0032 | D12 |
| T015602 | 2024-10-16 | 9,688.07 | INV-00396-0033 | D12 |
| T015603 | 2024-10-16 | 9,049.91 | INV-00396-0034 | D12 |
| T015604 | 2024-10-16 | 9,037.58 | INV-00396-0035 | D12 |
| T015648 | 2024-10-17 | 381.87 | INV-00396-0036 | D12 |
| T015691 | 2024-10-18 | 241.35 | INV-00396-0037 | D12 |

#### A0079: vendor V00454

Vendor V00454 received 8 payments totalling 46,000.00 in 10 day(s), from 2024-12-11 to 2024-12-20. The run begins with the vendor's first payment in the file, so there is no history to compare with.

| Evidence | Value |
|---|---|
| Payments in the run | 8 |
| Length of the run | 10 day(s) |
| Earlier activity | none: the run begins with the vendor's first payment in the file |
| Share of the run's payments that are whole hundreds | 100% |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T017265 | 2024-12-11 | 4,500.00 | INV-00454-0001 | D10 |
| T017306 | 2024-12-12 | 7,000.00 | INV-00454-0002 | D10 |
| T017307 | 2024-12-12 | 4,500.00 | INV-00454-0003 | D10 |
| T017349 | 2024-12-15 | 2,500.00 | INV-00454-0004 | D10 |
| T017394 | 2024-12-16 | 3,000.00 | INV-00454-0005 | D10 |
| T017395 | 2024-12-16 | 9,500.00 | INV-00454-0006 | D10 |
| T017493 | 2024-12-19 | 8,500.00 | INV-00454-0007 | D10 |
| T017557 | 2024-12-20 | 6,500.00 | INV-00454-0008 | D10 |

#### A0080: vendor V00453

Vendor V00453 received 8 payments totalling 48,000.00 in 10 day(s), from 2024-12-15 to 2024-12-24. The vendor was first paid 7 day(s) before this run, so there is too little history to compare with.

| Evidence | Value |
|---|---|
| Payments in the run | 8 |
| Length of the run | 10 day(s) |
| Earlier activity | 1 payments in 7 days (too little history to compare) |
| Share of the run's payments that are whole hundreds | 100% |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T017348 | 2024-12-15 | 7,500.00 | INV-00453-0002 | D09 |
| T017430 | 2024-12-17 | 8,000.00 | INV-00453-0003 | D09 |
| T017464 | 2024-12-18 | 5,500.00 | INV-00453-0004 | D09 |
| T017465 | 2024-12-18 | 5,500.00 | INV-00453-0005 | D09 |
| T017555 | 2024-12-20 | 4,500.00 | INV-00453-0006 | D09 |
| T017556 | 2024-12-20 | 3,000.00 | INV-00453-0007 | D09 |
| T017603 | 2024-12-23 | 7,000.00 | INV-00453-0008 | D09 |
| T017653 | 2024-12-24 | 7,000.00 | INV-00453-0009 | D09 |

## Payment much larger than the vendor's usual amount

**Looks for:** A payment several times larger than the vendor's typical earlier payment, measured against the spread of that vendor's own history.

**Ordered by:** Payment amount divided by the vendor's typical earlier amount.

**What to check:**

- Match the payment to its invoice, order and evidence of delivery.
- Confirm the amount against the contract or price list.
- Check for a keying error, such as a misplaced decimal point.

**Ordinary explanations:**

- A one-off capital purchase or project milestone.
- Several invoices paid as one consolidated payment.
- A contract variation or annual licence renewal.

### 280 alert(s); the strongest 5 shown

#### A0123: vendor V00348

A payment of 9,510.79 to vendor V00348 on 2024-03-14 is 36.3 times the vendor's typical payment of 262.10, the median of 8 earlier payments. The largest earlier payment was 9,422.88.

| Evidence | Value |
|---|---|
| Payment | 9,510.79 |
| Typical earlier payment (median) | 262.10 |
| Largest earlier payment | 9,422.88 |
| Earlier payments compared | 8 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T009761 | 2024-03-14 | 9,510.79 | INV-00348-0009 | D12 |

#### A0124: vendor V00047

A payment of 9,888.95 to vendor V00047 on 2024-06-11 is 29.7 times the vendor's typical payment of 333.23, the median of 54 earlier payments. The largest earlier payment was 1,868.04.

| Evidence | Value |
|---|---|
| Payment | 9,888.95 |
| Typical earlier payment (median) | 333.23 |
| Largest earlier payment | 1,868.04 |
| Earlier payments compared | 54 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T012018 | 2024-06-11 | 9,888.95 | INV-00047-0054 | D03 |

#### A0125: vendor V00047

A payment of 9,659.89 to vendor V00047 on 2024-06-13 is 28.7 times the vendor's typical payment of 336.35, the median of 57 earlier payments. The largest earlier payment was 9,888.95.

| Evidence | Value |
|---|---|
| Payment | 9,659.89 |
| Typical earlier payment (median) | 336.35 |
| Largest earlier payment | 9,888.95 |
| Earlier payments compared | 57 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T012116 | 2024-06-13 | 9,659.89 | INV-00047-0057 | D03 |

#### A0126: vendor V00047

A payment of 9,218.77 to vendor V00047 on 2024-06-12 is 27.4 times the vendor's typical payment of 336.27, the median of 56 earlier payments. The largest earlier payment was 9,888.95.

| Evidence | Value |
|---|---|
| Payment | 9,218.77 |
| Typical earlier payment (median) | 336.27 |
| Largest earlier payment | 9,888.95 |
| Earlier payments compared | 56 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T012060 | 2024-06-12 | 9,218.77 | INV-00047-0056 | D03 |

#### A0127: vendor V00287

A payment of 9,661.87 to vendor V00287 on 2024-09-17 is 26.6 times the vendor's typical payment of 363.70, the median of 84 earlier payments. The largest earlier payment was 9,346.56.

| Evidence | Value |
|---|---|
| Payment | 9,661.87 |
| Typical earlier payment (median) | 363.70 |
| Largest earlier payment | 9,346.56 |
| Earlier payments compared | 84 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T014758 | 2024-09-17 | 9,661.87 | INV-00287-0085 | D01 |

## Several payments just below the approval threshold

**Looks for:** Three or more payments to one vendor within a few days, each just under the approval threshold, that together exceed it.

**Ordered by:** Combined value divided by the approval threshold.

**What to check:**

- Check whether the payments relate to one purchase that would have needed higher approval.
- Review who requested and who approved each payment.
- Compare with the procurement rules on aggregating related purchases.

**Ordinary explanations:**

- Genuinely separate orders that happen to be similar in value.
- Standard unit pricing that sits just below the threshold.
- Recurring fixed-price services billed per site or per period.

### 36 alert(s); the strongest 5 shown

#### A0403: vendor V00265

Vendor V00265 received 5 payments between 2024-04-07 and 2024-04-09, each within 10% below the approval threshold of 10,000.00 (9,945.48, 9,931.40, 9,572.34, 9,222.19, 9,446.08). Together they total 48,117.49.

| Evidence | Value |
|---|---|
| Payments | 5 |
| Approval threshold | 10,000.00 |
| Combined value | 48,117.49 |
| Combined value as a multiple of the threshold | 4.8 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T010381 | 2024-04-07 | 9,945.48 | INV-00265-0058 | D03 |
| T010382 | 2024-04-07 | 9,931.40 | INV-00265-0059 | D03 |
| T010383 | 2024-04-07 | 9,572.34 | INV-00265-0060 | D03 |
| T010458 | 2024-04-09 | 9,222.19 | INV-00265-0061 | D03 |
| T010459 | 2024-04-09 | 9,446.08 | INV-00265-0062 | D03 |

#### A0404: vendor V00002

Vendor V00002 received 5 payments between 2024-12-11 and 2024-12-12, each within 10% below the approval threshold of 10,000.00 (9,696.08, 9,647.82, 9,813.07, 9,208.09, 9,675.08). Together they total 48,040.14.

| Evidence | Value |
|---|---|
| Payments | 5 |
| Approval threshold | 10,000.00 |
| Combined value | 48,040.14 |
| Combined value as a multiple of the threshold | 4.8 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T017220 | 2024-12-11 | 9,696.08 | INV-00002-0006 | D04 |
| T017266 | 2024-12-12 | 9,647.82 | INV-00002-0007 | D04 |
| T017267 | 2024-12-12 | 9,813.07 | INV-00002-0008 | D04 |
| T017268 | 2024-12-12 | 9,208.09 | INV-00002-0009 | D04 |
| T017269 | 2024-12-12 | 9,675.08 | INV-00002-0010 | D04 |

#### A0405: vendor V00035

Vendor V00035 received 5 payments between 2024-12-06 and 2024-12-09, each within 10% below the approval threshold of 10,000.00 (9,542.53, 9,409.30, 9,926.54, 9,246.91, 9,595.97). Together they total 47,721.25.

| Evidence | Value |
|---|---|
| Payments | 5 |
| Approval threshold | 10,000.00 |
| Combined value | 47,721.25 |
| Combined value as a multiple of the threshold | 4.8 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T017091 | 2024-12-06 | 9,542.53 | INV-00035-0048 | D02 |
| T017142 | 2024-12-07 | 9,409.30 | INV-00035-0049 | D02 |
| T017145 | 2024-12-08 | 9,926.54 | INV-00035-0050 | D02 |
| T017146 | 2024-12-08 | 9,246.91 | INV-00035-0051 | D02 |
| T017156 | 2024-12-09 | 9,595.97 | INV-00035-0052 | D02 |

#### A0406: vendor V00074

Vendor V00074 received 5 payments between 2024-11-07 and 2024-11-10, each within 10% below the approval threshold of 10,000.00 (9,791.05, 9,372.81, 9,572.60, 9,477.38, 9,500.33). Together they total 47,714.17.

| Evidence | Value |
|---|---|
| Payments | 5 |
| Approval threshold | 10,000.00 |
| Combined value | 47,714.17 |
| Combined value as a multiple of the threshold | 4.8 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T016217 | 2024-11-07 | 9,791.05 | INV-00074-0026 | D01 |
| T016264 | 2024-11-08 | 9,372.81 | INV-00074-0027 | D01 |
| T016292 | 2024-11-09 | 9,572.60 | INV-00074-0028 | D01 |
| T016299 | 2024-11-10 | 9,477.38 | INV-00074-0029 | D01 |
| T016300 | 2024-11-10 | 9,500.33 | INV-00074-0030 | D01 |

#### A0407: vendor V00290

Vendor V00290 received 5 payments between 2024-01-07 and 2024-01-09, each within 10% below the approval threshold of 10,000.00 (9,699.25, 9,273.07, 9,585.20, 9,361.29, 9,736.63). Together they total 47,655.44.

| Evidence | Value |
|---|---|
| Payments | 5 |
| Approval threshold | 10,000.00 |
| Combined value | 47,655.44 |
| Combined value as a multiple of the threshold | 4.8 |

| Transaction | Date | Amount | invoice_number | department_id |
|---|---|---|---|---|
| T008098 | 2024-01-07 | 9,699.25 | INV-00290-0018 | D02 |
| T008122 | 2024-01-08 | 9,273.07 | INV-00290-0019 | D02 |
| T008154 | 2024-01-09 | 9,585.20 | INV-00290-0020 | D02 |
| T008155 | 2024-01-09 | 9,361.29 | INV-00290-0021 | D02 |
| T008156 | 2024-01-09 | 9,736.63 | INV-00290-0022 | D02 |

## Vendors registered at the same address

**Looks for:** Two or more vendor records with the same address after normalising spelling and punctuation.

**Ordered by:** Number of vendors at the address.

**What to check:**

- Establish whether the vendors are related companies and whether that is declared.
- Check whether the vendors have competed against each other for the same work.
- Review the vendor set-up records, bank details and contacts for each.

**Ordinary explanations:**

- A shared office building, business centre or registered-agent address.
- Subsidiaries or trading names of one legitimate group.
- A duplicate vendor record for the same supplier.

### 16 alert(s); the strongest 5 shown

#### A0439: vendors V00023, V00417

2 vendor records share the address '305 Foundry St, Riverton, XX 93026'. V00023: 43 payments totalling 123,557.22, first paid 2023-01-02; V00417: 8 payments totalling 46,000.00, first paid 2024-07-13.

| Evidence | Value |
|---|---|
| Address as recorded | 305 Foundry St, Riverton, XX 93026 |
| Vendors | V00023, V00417 |
| Registration dates | V00023: 2023-01-01; V00417: 2024-07-01 |
| Combined payments | 51 totalling 169,557.22 |

#### A0440: vendors V00160, V00170

2 vendor records share the address '683 Orchard Rd, Northfield, XX 91881'. V00160: 129 payments totalling 168,052.66, first paid 2023-01-02; V00170: 34 payments totalling 77,105.78, first paid 2023-01-03.

| Evidence | Value |
|---|---|
| Address as recorded | 683 Orchard Rd, Northfield, XX 91881 |
| Vendors | V00160, V00170 |
| Registration dates | V00160: 2023-01-01; V00170: 2023-01-01 |
| Combined payments | 163 totalling 245,158.44 |

#### A0441: vendors V00261, V00453

2 vendor records share the address '209 Juniper Blvd, Eastbrook, XX 97850'. V00261: 48 payments totalling 358,295.50, first paid 2023-01-02; V00453: 10 payments totalling 57,000.00, first paid 2024-12-08.

| Evidence | Value |
|---|---|
| Address as recorded | 209 Juniper Blvd, Eastbrook, XX 97850 |
| Vendors | V00261, V00453 |
| Registration dates | V00261: 2023-01-01; V00453: 2024-12-01 |
| Combined payments | 58 totalling 415,295.50 |

#### A0442: vendors V00056, V00214

2 vendor records share the address '766 Willow Blvd, Westhaven, XX 91955'. V00056: 27 payments totalling 18,845.04, first paid 2023-01-03; V00214: 9 payments totalling 9,650.00, first paid 2023-02-10.

| Evidence | Value |
|---|---|
| Address as recorded | 766 Willow Blvd, Westhaven, XX 91955 |
| Vendors | V00056, V00214 |
| Registration dates | V00056: 2023-01-01; V00214: 2023-01-01 |
| Combined payments | 36 totalling 28,495.04 |

#### A0443: vendors V00178, V00253

2 vendor records share the address '259 Harbor St, Eastbrook, XX 95861'. V00178: 16 payments totalling 27,881.56, first paid 2023-01-03; V00253: 68 payments totalling 333,683.73, first paid 2023-01-06.

| Evidence | Value |
|---|---|
| Address as recorded | 259 Harbor St, Eastbrook, XX 95861 |
| Vendors | V00178, V00253 |
| Registration dates | V00178: 2023-01-01; V00253: 2023-01-01 |
| Combined payments | 84 totalling 361,565.29 |

## Relationship data

`graph_nodes.csv` and `graph_edges.csv` describe the relationships found in the data, in a form that graph tools such as Gephi can open directly.

| Item | Count |
|---|---|
| Nodes: address | 426 |
| Nodes: department | 12 |
| Nodes: vendor | 442 |
| Edges: paid | 831 |
| Edges: registered_at | 442 |

A `paid` edge links a department to a vendor it paid and carries the number and total value of payments. A `registered_at` edge links a vendor to its address. This release does not draw the graph.

## Check against the synthetic answer key

The data screened here is synthetic and its test scenarios were inserted on purpose. The tables below compare the alerts with that answer key. They show how the rules behave on these simulated scenarios. They do not show how the rules would perform on real payments.

| Inserted scenario | Transactions | Appear in an alert | Share | Rules that alerted |
|---|---|---|---|---|
| duplicate_payment | 75 | 75 | 100.0% | amount_outlier, duplicate_invoice, frequent_payments |
| inflated_amount | 228 | 131 | 57.5% | amount_outlier, frequent_payments |
| new_vendor_burst | 120 | 80 | 66.7% | frequent_payments |
| split_below_threshold | 138 | 138 | 100.0% | amount_outlier, below_threshold_cluster, frequent_payments |

| Rule | Transactions alerted | Belong to an inserted scenario | Share |
|---|---|---|---|
| Repeated invoice details | 150 | 75 | 50.0% |
| Unusually frequent payments to a vendor | 277 | 138 | 49.8% |
| Payment much larger than the vendor's usual amount | 280 | 204 | 72.9% |
| Several payments just below the approval threshold | 138 | 138 | 100.0% |

An alert for repeated invoice details lists the original payment together with the repeat, and the answer key marks only the repeat, so a share of 50% is the expected result for that rule. The shared-address rule alerts on vendors, not transactions, and is not included in these tables.

## Limitations

- An alert is a screening lead, not a finding of fraud. Each one describes a pattern that may deserve a closer look and that also arises from ordinary, legitimate activity. Only review by a qualified person, under the institution's own procedures, can establish what happened.
- The rules find only the patterns they describe. The absence of an alert says nothing about a transaction or a vendor.
- Rule settings such as the size of a run or the multiple of a typical amount are defaults chosen for illustration. They need adjusting to an institution's own payment patterns and review capacity.
- Rules that compare a vendor with its own history cannot assess a vendor with little history.
- Address matching is by normalised text. It misses addresses written differently and matches unrelated businesses in one building.

## Reproducing this report

```
ppit explore --data examples/data/synthetic_payments.csv --out examples/explorer_report --vendors examples/data/synthetic_vendors.csv --approval-threshold 10000 --key examples/data/synthetic_payments_key.csv --top 5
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
