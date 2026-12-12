"""Write the drift monitor's report and data files."""

from __future__ import annotations

import json
import math
from pathlib import Path

from ppit.benchmark.report import LF, clean_json, environment, table
from ppit.charts import line_chart_svg
from ppit.drift.monitor import MATERIAL, MODERATE, STABLE, DriftResult

LIMITATION = (
    "A change in transaction patterns does not by itself prove that fraud has increased or that a model "
    "has become inaccurate. Confirming a change in model performance requires suitable outcome labels "
    "for the recent period."
)
LEVEL_LABEL = {STABLE: "Stable", MODERATE: "Moderate", MATERIAL: "Material"}


def _p(value: float) -> str:
    if value is None or math.isnan(value):
        return "not tested"
    return "< 0.001" if value < 0.001 else f"{value:.3f}"


def _command(result: DriftResult, data_path: str, out_dir: str, scores_path: str | None) -> str:
    c, w = result.config, result.windows
    parts = [
        f"ppit drift --data {data_path} --out {out_dir}",
        f"--reference-start {w['reference_start']} --reference-end {w['reference_end_exclusive']}",
        f"--recent-start {w['recent_start']} --recent-end {w['recent_end']} --period {c.period}",
    ]
    if c.categorical:
        parts.append(f"--categorical {','.join(c.categorical)}")
    if scores_path:
        parts.append(f"--scores {scores_path}")
    if c.alert_col:
        parts.append(f"--alert-col {c.alert_col}")
    return " ".join(parts)


def render_report(
    result: DriftResult, data_path: str, data_sha256: str, out_dir: str, scores_path: str | None = None
) -> str:
    c, w, t = result.config, result.windows, result.config.thresholds
    checks = result.checks
    counts = {level: sum(check.level == level for check in checks) for level in (MATERIAL, MODERATE, STABLE)}
    flagged = [check for check in checks if check.level != STABLE]

    out = [
        "# Payment and Procurement Drift Monitor: report",
        "",
        f"> **Read this first.** {LIMITATION}",
        "",
        "## Summary",
        "",
        f"- **Reference period:** {w['reference_start']} up to but not including {w['reference_end_exclusive']} "
        f"({w['n_reference']:,} transactions).",
        f"- **Recent period:** {w['recent_start']} to {w['recent_end']} ({w['n_recent']:,} transactions).",
        f"- **Checks run:** {len(checks)}. Material difference: {counts[MATERIAL]}. Moderate difference: "
        f"{counts[MODERATE]}. Similar to reference: {counts[STABLE]}.",
    ]
    if flagged:
        out += ["", "Differences found:", ""]
        out += [f"- **{LEVEL_LABEL[check.level]}.** {check.statement}" for check in flagged]
    else:
        out += ["", "No check found a moderate or material difference between the two periods."]
    out += [f"- **Note:** {note}" for note in result.notes]

    out += [
        "",
        "## All checks",
        "",
        table(
            ["Area", "Measure", "Reference period", "Recent period", "Statistic", "p-value", "Level"],
            [
                [
                    check.area,
                    check.measure,
                    check.reference,
                    check.recent,
                    check.statistic,
                    _p(check.p_value),
                    LEVEL_LABEL[check.level],
                ]
                for check in checks
            ],
        ),
        "",
    ]

    periods = result.by_period
    if len(periods):
        unit = "Month" if c.period == "M" else "Quarter"
        has_alerts = "alert_rate" in periods.columns
        out += [
            f"## {unit} by {unit.lower()} since the reference period",
            "",
            f"Each {unit.lower()} after the reference period is compared with the whole reference period. "
            "This shows when a difference began and whether it is growing.",
            "",
            "![Amount PSI by period](amount_psi_by_period.svg)",
            "",
            table(
                [unit, "Transactions", "Median amount", "Amount PSI", "Payments to vendors not seen in reference"]
                + (["Alert rate"] if has_alerts else []),
                [
                    [
                        r["period"],
                        f"{int(r['n_transactions']):,}",
                        f"{r['median_amount']:,.2f}",
                        f"{r['amount_psi']:.3f}",
                        f"{r['new_vendor_share']:.1%}",
                    ]
                    + (["n/a" if math.isnan(r["alert_rate"]) else f"{r['alert_rate']:.2%}"] if has_alerts else [])
                    for _, r in periods.iterrows()
                ],
            ),
            "",
        ]

    out += [
        "## What a reviewer can do next",
        "",
        "1. **Look for an ordinary explanation.** New contracts, price changes, a new financial year, a "
        "change of payment system, a reorganisation, or a change in how the data is extracted all alter "
        "these measures without any wrongdoing.",
        "2. **Check the data pipeline.** Confirm that the recent file is complete and that no field has "
        "changed meaning, units or format.",
        "3. **If the alert rate has moved, sample the alerts.** Reviewing a sample from the recent period "
        "shows whether the model is reacting to something of interest or to the ordinary change found in "
        "step 1.",
        "4. **If recent outcome labels exist, measure performance directly.** Run `ppit benchmark` over a "
        "period that includes them. Only labels can show whether precision or recall has changed.",
        "5. **Record what was found and decided,** including a decision to take no action.",
        "",
        "## How levels are assigned",
        "",
        "Levels are assigned from the size of a difference, using the rule-of-thumb cut-offs below. "
        "They can be changed for a run. p-values are shown for information: with thousands of "
        "transactions, very small differences are statistically significant, so significance alone "
        "is not used to assign a level.",
        "",
        table(
            ["Statistic", "Moderate from", "Material from"],
            [
                ["Population Stability Index (PSI)", f"{t.psi_moderate:g}", f"{t.psi_material:g}"],
                [
                    "Relative change in weekly payments or in alert rate",
                    f"{t.relative_moderate:.0%}",
                    f"{t.relative_material:.0%}",
                ],
                [
                    "Share of payments to vendors not seen in the reference period",
                    f"{t.new_vendor_moderate:.0%}",
                    f"{t.new_vendor_material:.0%}",
                ],
                [
                    "Change in the 10 largest vendors' share of value",
                    f"{100 * t.concentration_moderate:g} points",
                    f"{100 * t.concentration_material:g} points",
                ],
            ],
        ),
        "",
        "A change in alert rate is reported as similar to the reference when a two-proportion test gives "
        "p of 0.05 or more, whatever its size.",
        "",
        "## Limitations",
        "",
        f"- {LIMITATION}",
        "- The monitor compares distributions. It cannot tell a harmless change from a harmful one.",
        "- A result of no difference does not show that a model is still accurate. A model can lose "
        "accuracy while the measured distributions stay the same.",
        "- The share of payments to vendors not seen before grows with the gap between the two periods "
        "and with a shorter reference period. Compare like with like.",
        "- Where the reference period is the data a model was trained on, its alert rate there is fixed "
        "by how the threshold was set, and a moderate rise afterwards is common for any model.",
        "",
        "## Reproducing this report",
        "",
        "```",
        _command(result, data_path, out_dir, scores_path),
        "```",
        "",
        table(["Input", "Value"], [["Data file", f"`{data_path}`"], ["SHA-256", f"`{data_sha256}`"]]),
        "",
        table(["Software", "Version"], [[k, v] for k, v in environment().items()]),
        "",
        "Files written alongside this report: `drift_checks.csv`, `drift_by_period.csv`, `drift.json` and "
        "the chart. The report contains no timestamp, so a repeat run with the same inputs and library "
        "versions produces identical files.",
        "",
    ]
    return "\n".join(out)


def write_outputs(
    result: DriftResult, out_dir: str | Path, data_path: str, data_sha256: str, scores_path: str | None = None
) -> dict[str, Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    data_label = Path(data_path).as_posix()
    scores_label = Path(scores_path).as_posix() if scores_path else None
    t = result.config.thresholds
    paths = {
        "report": out / "drift_report.md",
        "checks": out / "drift_checks.csv",
        "by_period": out / "drift_by_period.csv",
        "json": out / "drift.json",
        "chart": out / "amount_psi_by_period.svg",
    }
    paths["report"].write_text(
        render_report(result, data_label, data_sha256, Path(out_dir).as_posix(), scores_label),
        encoding="utf-8",
        newline="\n",
    )
    result.checks_frame().to_csv(paths["checks"], index=False, float_format="%.6g", **LF)
    result.by_period.to_csv(paths["by_period"], index=False, float_format="%.6f", **LF)
    payload = result.to_dict()
    payload["data"] = {"file": data_label, "sha256": data_sha256}
    payload["environment"] = environment()
    paths["json"].write_text(json.dumps(clean_json(payload), indent=2) + "\n", encoding="utf-8", newline="\n")
    periods = result.by_period
    paths["chart"].write_text(
        line_chart_svg(
            periods["period"].tolist() if len(periods) else [],
            {"Payment amounts": periods["amount_psi"].tolist() if len(periods) else []},
            "Payment amounts compared with the reference period",
            "Population Stability Index (0 = identical)",
            scale="decimal",
            reference_lines={"moderate": t.psi_moderate, "material": t.psi_material},
        ),
        encoding="utf-8",
        newline="\n",
    )
    return paths
