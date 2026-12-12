# Pilot Evaluation and Reviewer Report Kit

## Purpose

The kit makes it easier for a university, public agency or healthcare organisation to evaluate the toolkit in a consistent way. It is a set of four templates that fix, before a pilot begins, what the pilot is for and how its result will be judged, and that record afterwards what happened and what may be said about it.

## What the kit is not

A template is preparation. A blank or completed template is not an approved pilot, and it is not evidence that any institution has adopted, endorsed or evaluated the toolkit.

**As of this release, no pilot has been conducted.** A pilot on an institution's data would take place only with that institution's authorisation, on data it has approved, under its own procedures. Results would be reported accurately, including results that fall short, and only as far as the institution permits.

## Getting the templates

```
ppit pilot-kit --out pilot/
```

This copies the blank templates into a folder. An existing kit is never overwritten unless `--force` is given. The templates can also be read in the repository under [`src/ppit/pilot_kit/templates`](../src/ppit/pilot_kit/templates).

| Template | When | Covers |
|---|---|---|
| [`01_pilot_plan.md`](../src/ppit/pilot_kit/templates/01_pilot_plan.md) | Before any data is touched | Purpose, questions, scope, data and outcome labels, approvals, timeline, baseline, criteria decided in advance, risks |
| [`02_review_capacity_and_measures.md`](../src/ppit/pilot_kit/templates/02_review_capacity_and_measures.md) | Before the pilot starts | Reviewer capacity, how review outcomes are recorded, the definition of each measure, whether recall can be measured |
| [`03_results_report.md`](../src/ppit/pilot_kit/templates/03_results_report.md) | When the pilot ends | What was done, departures from the plan, results against the baseline, limitations, lessons learned, decision |
| [`04_disclosure_authorization.md`](../src/ppit/pilot_kit/templates/04_disclosure_authorization.md) | Before anything is shared | What the institution has authorised for public disclosure, the agreed wording, who authorised it |

## How the kit connects to the toolkit

- The review capacity and minutes per alert recorded in template 2 are the `--review-capacity` and `--minutes-per-alert` inputs to `ppit benchmark`.
- The measures in template 2 use the same definitions as the toolkit's reports, so the two can be compared directly.
- Each toolkit report ends with a "Reproducing this report" block giving the command, the data file hash and the software versions. Template 3 asks for these, so a reader can see exactly what was run.
- Template 2 asks whether recall can be measured at all. Where the only known positives are ones the method itself flagged, it cannot, and the template says to leave it out.

## Design choices

**Criteria are set first.** Template 1 asks what result would count as worth pursuing, and what would not, before the pilot runs. A result judged against criteria chosen afterwards carries little weight.

**A baseline is required.** A precision figure alone says little. The plan names the current process, or a simple reference such as reviewing the largest payments first, to compare with.

**Shortfalls are reported.** Template 3 has places for alerts that were never reviewed, departures from the plan, and criteria that were not met.

**Disclosure defaults to nothing.** Template 4 starts from the position that nothing is public, including the fact that the pilot took place, until a named person with authority records otherwise. It also asks for the exact wording that may be used, because a pilot is not an adoption or an endorsement.

**Alerts stay alerts.** The results template states that a count of alerts, or of alerts confirmed on review, is not a count of fraud.

## A suggested dry run

Before using an institution's data, complete templates 1 and 2 against the synthetic dataset and run the whole process once. This tests the workflow and the reviewers' recording method without any sensitive data. A dry run on synthetic data is a rehearsal. It is not a pilot and produces no evidence about real payments.

The templates are record-keeping aids. They are not legal advice and do not replace an institution's own agreements, policies or approval processes.
