"""Procurement Anomaly and Relationship Explorer."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

import pandas as pd

from ppit.explorer import rules
from ppit.explorer.graph import build_graph, normalise_address, shared_addresses
from ppit.explorer.rules import RULES, Alert
from ppit.io import Columns

DISCLAIMER = (
    "An alert is a screening lead, not a finding of fraud. Each one describes a pattern that may deserve a "
    "closer look and that also arises from ordinary, legitimate activity. Only review by a qualified person, "
    "under the institution's own procedures, can establish what happened."
)

__all__ = [
    "Alert",
    "DISCLAIMER",
    "ExplorerConfig",
    "ExplorerResult",
    "RULES",
    "check_against_key",
    "normalise_address",
    "run_explorer",
]


@dataclass
class ExplorerConfig:
    invoice_col: str = "invoice_number"
    department_col: str = "department_id"
    address_col: str = "address"
    approval_threshold: float | None = None
    """Approval threshold for the below-threshold rule. The rule is skipped when this is not given."""
    duplicate_window_days: int = 30
    frequency_window_days: int = 7
    frequency_min_count: int = 5
    outlier_min_history: int = 8
    outlier_min_ratio: float = 3.0
    threshold_band: float = 0.10


@dataclass
class ExplorerResult:
    config: ExplorerConfig
    alerts: list[Alert]
    nodes: pd.DataFrame
    edges: pd.DataFrame
    notes: list[str] = field(default_factory=list)
    key_check: dict | None = None

    def alerts_frame(self) -> pd.DataFrame:
        rows = []
        for alert in self.alerts:
            meta = RULES[alert.rule]
            rows.append(
                {
                    "alert_id": alert.alert_id,
                    "rule": alert.rule,
                    "title": meta["title"],
                    "vendor_ids": ";".join(alert.vendor_ids),
                    "n_transactions": len(alert.transaction_ids),
                    "transaction_ids": ";".join(alert.transaction_ids),
                    "first_date": alert.first_date,
                    "last_date": alert.last_date,
                    "total_amount": round(alert.total_amount, 2),
                    "strength": round(alert.strength, 4),
                    "explanation": alert.explanation,
                    "evidence": "; ".join(f"{k}: {v}" for k, v in alert.evidence.items()),
                    "what_to_check": " | ".join(meta["what_to_check"]),
                    "ordinary_explanations": " | ".join(meta["ordinary_explanations"]),
                }
            )
        columns = [
            "alert_id", "rule", "title", "vendor_ids", "n_transactions", "transaction_ids", "first_date",
            "last_date", "total_amount", "strength", "explanation", "evidence", "what_to_check",
            "ordinary_explanations",
        ]  # fmt: skip
        return pd.DataFrame(rows, columns=columns)

    def to_dict(self) -> dict:
        return {
            "config": asdict(self.config),
            "notes": self.notes,
            "alerts": [asdict(alert) for alert in self.alerts],
            "key_check": self.key_check,
        }


def run_explorer(
    df: pd.DataFrame,
    config: ExplorerConfig | None = None,
    columns: Columns | None = None,
    vendors: pd.DataFrame | None = None,
) -> ExplorerResult:
    """Apply every screening rule the data supports and build the relationship tables.

    ``df`` must be in chronological order, as returned by ``load_transactions``.
    ``vendors`` is an optional vendor table with the vendor ID and an address.
    """
    config = config or ExplorerConfig()
    c = columns or Columns()
    notes: list[str] = []
    found: list[Alert] = []

    if config.invoice_col in df.columns:
        found += rules.duplicate_invoices(df, c, config.invoice_col, config.duplicate_window_days)
    else:
        notes.append(f"The repeated-invoice rule was skipped: the data has no '{config.invoice_col}' column.")

    found += rules.frequent_payments(df, c, config.frequency_window_days, config.frequency_min_count)
    found += rules.amount_outliers(df, c, config.outlier_min_history, min_ratio=config.outlier_min_ratio)

    if config.approval_threshold:
        found += rules.below_threshold_clusters(df, c, config.approval_threshold, config.threshold_band)
    else:
        notes.append("The below-threshold rule was skipped: no approval threshold was given.")

    if vendors is not None and config.address_col in vendors.columns:
        found += shared_addresses(df, vendors, c, config.address_col)
    else:
        notes.append("The shared-address rule was skipped: no vendor file with an address column was given.")

    order = {name: position for position, name in enumerate(RULES)}
    found.sort(key=lambda a: (order[a.rule], -a.strength, a.first_date, a.vendor_ids))
    for number, alert in enumerate(found, start=1):
        alert.alert_id = f"A{number:04d}"

    department = config.department_col if config.department_col in df.columns else None
    nodes, edges = build_graph(df, c, vendors, department, config.address_col)
    return ExplorerResult(config=config, alerts=found, nodes=nodes, edges=edges, notes=notes)


def check_against_key(result: ExplorerResult, key: pd.DataFrame, id_col: str = "transaction_id") -> dict:
    """Compare alerts with a synthetic answer key.

    Returns, for each scenario in the key, how many of its transactions appear
    in at least one alert, and for each rule, how many of the transactions it
    alerted on belong to any scenario. This is meaningful only for synthetic
    data whose scenarios were inserted on purpose.
    """
    scenario = dict(zip(key[id_col].astype(str), key["scenario"].astype(str)))
    alerted_by: dict[str, set[str]] = {}
    for alert in result.alerts:
        for transaction in alert.transaction_ids:
            alerted_by.setdefault(transaction, set()).add(alert.rule)

    by_scenario = []
    for name in sorted(set(scenario.values()) - {"none"}):
        members = [t for t, s in scenario.items() if s == name]
        hit = [t for t in members if t in alerted_by]
        rules_hit = sorted({rule for t in hit for rule in alerted_by[t]})
        by_scenario.append(
            {
                "scenario": name,
                "transactions": len(members),
                "in_an_alert": len(hit),
                "share": len(hit) / len(members) if members else float("nan"),
                "rules": ", ".join(rules_hit),
            }
        )

    by_rule = []
    for rule in RULES:
        transactions = {t for alert in result.alerts if alert.rule == rule for t in alert.transaction_ids}
        if not transactions:
            continue
        in_scenario = sum(scenario.get(t, "none") != "none" for t in transactions)
        by_rule.append(
            {
                "rule": rule,
                "transactions_alerted": len(transactions),
                "in_a_scenario": in_scenario,
                "share": in_scenario / len(transactions),
            }
        )
    return {"by_scenario": by_scenario, "by_rule": by_rule}
