# Related open-source tools

General-purpose drift-detection libraries already exist. This toolkit does not try to replace them. Its contribution is a workflow shaped for payment and procurement review: checks named in a reviewer's terms (amounts, vendors, payment frequency, alert rate), plain-language findings, a stated limitation on every report, and guidance on what to do next.

The notes below were checked against each project's own repository in December 2026. Licences and interfaces change, so confirm them at the source before relying on them.

## River

- Repository: https://github.com/online-ml/river
- Documentation for the detector used here: https://riverml.xyz/latest/api/drift/ADWIN/
- Licence: BSD 3-Clause
- What it is: a library for machine learning on data streams. Its `river.drift` module holds change detectors, including ADWIN and Page-Hinkley, that read one value at a time and signal when the stream's behaviour shifts.

**How this toolkit uses it.** River is an optional dependency. `ppit.drift.streaming.detect_alert_rate_changes` feeds a model's alert flags to ADWIN in date order and reports where a change in the alert rate was signalled. This suits a setting where payments are scored as they arrive. The fixed-window monitor suits a periodic review.

## Alibi Detect

- Repository: https://github.com/SeldonIO/alibi-detect
- What it is: a library of outlier, adversarial and drift detectors. Its README lists drift detectors for tabular data that include Kolmogorov-Smirnov, chi-squared, a mixed-type tabular detector and Maximum Mean Discrepancy.
- Licence: the repository's licence file is the Business Source License 1.1, and the README describes the library as source-available. That licence restricts production use: the licence text grants non-production use and directs other production users to a commercial licence, with an additional grant for non-profit educational institutions under stated conditions.

**How this toolkit relates to it.** This toolkit does not depend on Alibi Detect and includes none of its code. The univariate tests in the drift monitor (Kolmogorov-Smirnov and chi-square) come from SciPy. An institution that wants multivariate detectors such as Maximum Mean Discrepancy can evaluate Alibi Detect separately, and should read its licence terms with its own legal or procurement advisers before any production use.

## Where this toolkit differs

| | General drift libraries | This toolkit's monitor |
|---|---|---|
| Input | Arrays of features | A transaction file with dates, amounts and vendor IDs |
| Checks | Generic statistical tests | Amounts, payment frequency, vendor activity, category mix, alert rate |
| Output | Test statistics and a drift flag | A written report with findings in plain language and next steps for a reviewer |
| Stated limits | Left to the user | Printed at the top of every report |
| Multivariate detection | Available | Not included |
