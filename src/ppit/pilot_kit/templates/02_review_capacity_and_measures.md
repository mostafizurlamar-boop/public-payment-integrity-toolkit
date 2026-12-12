# 2. Review capacity and evaluation measures

Complete this before the pilot starts. It fixes how much review work the pilot can absorb and exactly how each result will be calculated.

## 2.1 Review capacity

| | |
|---|---|
| Number of reviewers | |
| Reviewer roles and relevant training | |
| Reviewer hours available per week for the pilot | |
| Expected minutes to review one alert | *From past records if available. State if it is an estimate.* |
| Alerts that can be reviewed per period | *Hours available divided by time per alert* |
| Review period | *Week / month / quarter* |
| What happens to alerts beyond capacity | *For example, the highest-scoring are reviewed and the rest are counted as not reviewed* |

These figures are the inputs to `--review-capacity` and `--minutes-per-alert` when running `ppit benchmark`.

## 2.2 How a review is recorded

Every reviewed alert receives exactly one outcome. Agree the categories before the pilot. Adapt the list below to the institution's own terms.

| Outcome | Meaning | Counts as a positive for precision and recall? |
|---|---|---|
| Confirmed | Review established the issue the institution is screening for | Yes |
| Not confirmed | Review found an ordinary explanation | No |
| Referred | Passed to another team; outcome pending | *Decide: usually excluded until resolved* |
| Could not be determined | Records insufficient to decide | *Decide: usually excluded* |
| Not reviewed | Alert raised but not examined | Excluded, and counted separately |

For each review, record: alert ID, reviewer, date, time spent, outcome, and a short note of the reason.

| | |
|---|---|
| Where outcomes will be recorded | |
| Second review of a sample for consistency? | *Share of alerts and who performs it* |
| Reviewers told which approach produced each alert? | *Preferably not, so that judgement is not influenced* |

## 2.3 Measures

Use the same definitions as the toolkit's reports so that pilot results and toolkit output can be compared directly.

| Measure | Definition | Reported for |
|---|---|---|
| Alert volume | Number of alerts raised per period | Every period |
| Alerts reviewed | Number of alerts given an outcome | Every period |
| Precision | Confirmed alerts divided by alerts with a known outcome | Periods with enough outcomes |
| Recall | Known positives that received an alert, divided by all known positives | Only where positives are known independently of the alerts |
| Alerts reviewed per confirmed case | Alerts with a known outcome divided by confirmed alerts | Periods with at least one confirmed case |
| Review time | Total reviewer hours, and minutes per alert | Every period |
| Alerts beyond capacity | Alerts raised minus alerts that could be reviewed | Every period |
| Drift findings | Checks reported as moderate or material by `ppit drift` | Each comparison of periods |

**Minimum numbers.** *State the smallest number of reviewed alerts and of confirmed cases below which a rate will be reported as a count only. Rates from a handful of cases mislead.*

| | |
|---|---|
| Minimum reviewed alerts to report precision | |
| Minimum known positives to report recall | |

## 2.4 Can recall be measured at all?

Recall needs positives that were found independently of the method being tested. If the only known positives are ones the method itself flagged, recall cannot be measured and should not be reported.

| | |
|---|---|
| Independent source of known positives | *For example, an audit sample, an earlier investigation, or a random sample reviewed for the pilot* |
| Size of any random sample of non-alerted records to be reviewed | |
| If none: statement that recall will not be reported | |

## 2.5 Comparison with the baseline

| | |
|---|---|
| Same records and period for both? | |
| Same reviewers and outcome categories for both? | |
| Measures to be compared | |
| How differences will be judged | *For example, counts shown side by side with the number of cases; no claim of a difference smaller than the period-to-period variation* |

## 2.6 Sign-off

| | Name and role | Date |
|---|---|---|
| Pilot lead | | |
| Review team lead | | |
| Data owner | | |
