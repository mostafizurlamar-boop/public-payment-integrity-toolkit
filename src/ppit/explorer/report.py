"""Write the explorer's alert report and data files."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ppit.benchmark.report import LF, clean_json, environment, table
from ppit.explorer import DISCLAIMER, RULES, ExplorerResult
from ppit.io import Columns


def _card(alert, df: pd.DataFrame, c: Columns, extra_cols: list[str]) -> list[str]:
    out = [
        f"#### {alert.alert_id}: vendor{'s' if len(alert.vendor_ids) > 1 else ''} {', '.join(alert.vendor_ids)}",
        "",
        alert.explanation,
        "",
        table(["Evidence", "Value"], [[k, v] for k, v in alert.evidence.items()]),
        "",
    ]
    if alert.transaction_ids:
        rows = df[df[c.transaction_id].isin(alert.transaction_ids)]
        shown = rows.head(12)
        out += [
            table(
                ["Transaction", "Date", "Amount"] + extra_cols,
                [
                    [r[c.transaction_id], r[c.date].date(), f"{r[c.amount]:,.2f}"] + [r[name] for name in extra_cols]
                    for _, r in shown.iterrows()
                ],
            ),
            "",
        ]
        if len(rows) > len(shown):
            out += [f"{len(rows) - len(shown)} more transactions are listed in `alerts.csv`.", ""]
    return out


def render_report(
    result: ExplorerResult,
    df: pd.DataFrame,
    c: Columns,
    data_path: str,
    data_sha256: str,
    command: str,
    top: int = 5,
) -> str:
    alerts = result.alerts
    extra_cols = [name for name in (result.config.invoice_col, result.config.department_col) if name in df.columns]
    by_rule = {rule: [a for a in alerts if a.rule == rule] for rule in RULES}

    out = [
        "# Procurement Anomaly and Relationship Explorer: screening leads",
        "",
        f"> **Read this first.** {DISCLAIMER}",
        "",
        "## Summary",
        "",
        f"{len(df):,} transactions to {df[c.vendor].nunique():,} vendors were screened, dated "
        f"{df[c.date].min().date()} to {df[c.date].max().date()}. {len(alerts):,} alerts were raised.",
        "",
        table(
            ["Rule", "Alerts", "Transactions involved", "Value involved"],
            [
                [
                    RULES[rule]["title"],
                    len(items),
                    f"{len({t for a in items for t in a.transaction_ids}):,}" if rule != "shared_address" else "n/a",
                    f"{sum(a.total_amount for a in items):,.2f}",
                ]
                for rule, items in by_rule.items()
            ],
        ),
        "",
        "The value involved is the total of the payments an alert refers to. It is not an estimate of loss.",
        "",
    ]
    out += [f"- **Note:** {note}" for note in result.notes]
    if result.notes:
        out.append("")

    out += [
        "## How to use this report",
        "",
        "1. Each rule below says what it looks for, what a reviewer can check, and the ordinary explanations "
        "that most often account for the pattern.",
        f"2. The {top} strongest alerts for each rule are shown in full. Every alert is in `alerts.csv`, with "
        "its explanation, evidence and transaction IDs.",
        "3. Within a rule, alerts are ordered by the strength measure stated for that rule. Strength orders "
        "the work. It is not a probability of wrongdoing.",
        "4. Record the outcome of each review. Recorded outcomes are what make it possible to measure "
        "whether a rule is useful.",
        "",
    ]

    for rule, items in by_rule.items():
        meta = RULES[rule]
        out += [
            f"## {meta['title']}",
            "",
            f"**Looks for:** {meta['looks_for']}",
            "",
            f"**Ordered by:** {meta['strength']}",
            "",
            "**What to check:**",
            "",
        ]
        out += [f"- {item}" for item in meta["what_to_check"]]
        out += ["", "**Ordinary explanations:**", ""]
        out += [f"- {item}" for item in meta["ordinary_explanations"]]
        out += [""]
        if not items:
            out += ["No alerts were raised by this rule.", ""]
            continue
        out += [f"### {len(items)} alert(s); the strongest {min(top, len(items))} shown", ""]
        for alert in items[:top]:
            out += _card(alert, df, c, extra_cols)

    kinds = result.nodes["Kind"].value_counts().to_dict() if len(result.nodes) else {}
    relations = result.edges["Relation"].value_counts().to_dict() if len(result.edges) else {}
    out += [
        "## Relationship data",
        "",
        "`graph_nodes.csv` and `graph_edges.csv` describe the relationships found in the data, in a form "
        "that graph tools such as Gephi can open directly.",
        "",
        table(
            ["Item", "Count"],
            [[f"Nodes: {kind}", f"{count:,}"] for kind, count in sorted(kinds.items())]
            + [[f"Edges: {relation}", f"{count:,}"] for relation, count in sorted(relations.items())],
        ),
        "",
        "A `paid` edge links a department to a vendor it paid and carries the number and total value of "
        "payments. A `registered_at` edge links a vendor to its address. This release does not draw the graph.",
        "",
    ]

    if result.key_check:
        out += [
            "## Check against the synthetic answer key",
            "",
            "The data screened here is synthetic and its test scenarios were inserted on purpose. The tables "
            "below compare the alerts with that answer key. They show how the rules behave on these "
            "simulated scenarios. They do not show how the rules would perform on real payments.",
            "",
            table(
                ["Inserted scenario", "Transactions", "Appear in an alert", "Share", "Rules that alerted"],
                [
                    [r["scenario"], r["transactions"], r["in_an_alert"], f"{r['share']:.1%}", r["rules"] or "none"]
                    for r in result.key_check["by_scenario"]
                ],
            ),
            "",
            table(
                ["Rule", "Transactions alerted", "Belong to an inserted scenario", "Share"],
                [
                    [RULES[r["rule"]]["title"], r["transactions_alerted"], r["in_a_scenario"], f"{r['share']:.1%}"]
                    for r in result.key_check["by_rule"]
                ],
            ),
            "",
            "An alert for repeated invoice details lists the original payment together with the repeat, and "
            "the answer key marks only the repeat, so a share of 50% is the expected result for that rule. "
            "The shared-address rule alerts on vendors, not transactions, and is not included in these tables.",
            "",
        ]

    out += [
        "## Limitations",
        "",
        f"- {DISCLAIMER}",
        "- The rules find only the patterns they describe. The absence of an alert says nothing about a "
        "transaction or a vendor.",
        "- Rule settings such as the size of a run or the multiple of a typical amount are defaults chosen "
        "for illustration. They need adjusting to an institution's own payment patterns and review capacity.",
        "- Rules that compare a vendor with its own history cannot assess a vendor with little history.",
        "- Address matching is by normalised text. It misses addresses written differently and matches "
        "unrelated businesses in one building.",
        "",
        "## Reproducing this report",
        "",
        "```",
        command,
        "```",
        "",
        table(["Input", "Value"], [["Data file", f"`{data_path}`"], ["SHA-256", f"`{data_sha256}`"]]),
        "",
        table(["Software", "Version"], [[k, v] for k, v in environment().items()]),
        "",
    ]
    return "\n".join(out)


def write_outputs(
    result: ExplorerResult,
    df: pd.DataFrame,
    c: Columns,
    out_dir: str | Path,
    data_path: str,
    data_sha256: str,
    command: str,
    top: int = 5,
) -> dict[str, Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = {
        "report": out / "alerts_report.md",
        "alerts": out / "alerts.csv",
        "json": out / "alerts.json",
        "nodes": out / "graph_nodes.csv",
        "edges": out / "graph_edges.csv",
    }
    paths["report"].write_text(
        render_report(result, df, c, Path(data_path).as_posix(), data_sha256, command, top),
        encoding="utf-8",
        newline="\n",
    )
    result.alerts_frame().to_csv(paths["alerts"], index=False, **LF)
    result.nodes.to_csv(paths["nodes"], index=False, **LF)
    result.edges.to_csv(paths["edges"], index=False, **LF)
    payload = result.to_dict()
    payload["data"] = {"file": Path(data_path).as_posix(), "sha256": data_sha256}
    payload["environment"] = environment()
    paths["json"].write_text(json.dumps(clean_json(payload), indent=2) + "\n", encoding="utf-8", newline="\n")
    return paths
