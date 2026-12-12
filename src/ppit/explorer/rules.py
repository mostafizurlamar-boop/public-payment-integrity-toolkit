"""Screening rules for payment and procurement transactions.

Each rule looks for one pattern that a reviewer may want to examine and
returns alerts that say, in plain words, what was seen and what it was
compared with.

An alert is a screening lead. It is not a finding of fraud, and every rule
here also fires on ordinary, legitimate activity. ``RULES`` lists common
ordinary explanations for each rule so that a reviewer sees them beside the
alert.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import stats

from ppit.io import Columns


@dataclass
class Alert:
    rule: str
    vendor_ids: list[str]
    transaction_ids: list[str]
    first_date: str
    last_date: str
    total_amount: float
    strength: float
    explanation: str
    evidence: dict[str, str] = field(default_factory=dict)
    alert_id: str = ""


RULES: dict[str, dict] = {
    "duplicate_invoice": {
        "title": "Repeated invoice details",
        "looks_for": "More than one payment to a vendor carrying the same invoice number, or the same amount "
        "with invoice numbers that differ only by punctuation or trailing letters.",
        "strength": "Value paid beyond the first payment.",
        "what_to_check": [
            "Compare the invoices and supporting documents for each payment.",
            "Confirm whether the later payment was a reissue, a correction or an instalment.",
            "Check whether a refund or credit note already offsets the repeat.",
        ],
        "ordinary_explanations": [
            "Instalments or part payments against one invoice.",
            "A payment that failed or was returned, then reissued.",
            "A vendor that reuses invoice numbers across years or sites.",
        ],
    },
    "frequent_payments": {
        "title": "Unusually frequent payments to a vendor",
        "looks_for": "A run of payments to one vendor within a few days that is well above the vendor's own "
        "earlier rate, or a rapid run of payments to a vendor with little or no history.",
        "strength": "Number of payments in the run.",
        "what_to_check": [
            "Identify the purchase orders or contracts behind each payment.",
            "Check whether the payments relate to one piece of work billed in parts.",
            "For a new vendor, review how and when it was set up and who approved it.",
        ],
        "ordinary_explanations": [
            "A backlog of invoices cleared together, for example at period end.",
            "A new contract with frequent scheduled billing.",
            "Seasonal or emergency work.",
        ],
    },
    "amount_outlier": {
        "title": "Payment much larger than the vendor's usual amount",
        "looks_for": "A payment several times larger than the vendor's typical earlier payment, measured "
        "against the spread of that vendor's own history.",
        "strength": "Payment amount divided by the vendor's typical earlier amount.",
        "what_to_check": [
            "Match the payment to its invoice, order and evidence of delivery.",
            "Confirm the amount against the contract or price list.",
            "Check for a keying error, such as a misplaced decimal point.",
        ],
        "ordinary_explanations": [
            "A one-off capital purchase or project milestone.",
            "Several invoices paid as one consolidated payment.",
            "A contract variation or annual licence renewal.",
        ],
    },
    "below_threshold_cluster": {
        "title": "Several payments just below the approval threshold",
        "looks_for": "Three or more payments to one vendor within a few days, each just under the approval "
        "threshold, that together exceed it.",
        "strength": "Combined value divided by the approval threshold.",
        "what_to_check": [
            "Check whether the payments relate to one purchase that would have needed higher approval.",
            "Review who requested and who approved each payment.",
            "Compare with the procurement rules on aggregating related purchases.",
        ],
        "ordinary_explanations": [
            "Genuinely separate orders that happen to be similar in value.",
            "Standard unit pricing that sits just below the threshold.",
            "Recurring fixed-price services billed per site or per period.",
        ],
    },
    "shared_address": {
        "title": "Vendors registered at the same address",
        "looks_for": "Two or more vendor records with the same address after normalising spelling and punctuation.",
        "strength": "Number of vendors at the address.",
        "what_to_check": [
            "Establish whether the vendors are related companies and whether that is declared.",
            "Check whether the vendors have competed against each other for the same work.",
            "Review the vendor set-up records, bank details and contacts for each.",
        ],
        "ordinary_explanations": [
            "A shared office building, business centre or registered-agent address.",
            "Subsidiaries or trading names of one legitimate group.",
            "A duplicate vendor record for the same supplier.",
        ],
    },
}


def _money(value: float) -> str:
    return f"{value:,.2f}"


def _alert(rule: str, rows: pd.DataFrame, c: Columns, strength: float, explanation: str, evidence: dict) -> Alert:
    return Alert(
        rule=rule,
        vendor_ids=sorted(rows[c.vendor].astype(str).unique()),
        transaction_ids=rows[c.transaction_id].astype(str).tolist(),
        first_date=str(rows[c.date].min().date()),
        last_date=str(rows[c.date].max().date()),
        total_amount=float(rows[c.amount].sum()),
        strength=float(strength),
        explanation=explanation,
        evidence=evidence,
    )


def _runs(flagged: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping (first_row, last_row) ranges into separate runs."""
    runs: list[tuple[int, int]] = []
    for lo, hi in sorted(flagged):
        if runs and lo <= runs[-1][1]:
            runs[-1] = (runs[-1][0], max(runs[-1][1], hi))
        else:
            runs.append((lo, hi))
    return runs


def duplicate_invoices(df: pd.DataFrame, c: Columns, invoice_col: str, window_days: int = 30) -> list[Alert]:
    """Payments to one vendor that repeat an invoice number, or nearly do."""
    if invoice_col not in df.columns:
        return []
    raw = df[invoice_col].astype("string")
    compact = raw.str.upper().str.replace(r"[^0-9A-Z]", "", regex=True)
    stem = compact.str.replace(r"[A-Z]+$", "", regex=True)
    stem = stem.where(stem.str.len() >= 4, compact)
    work = df[raw.notna() & (compact.fillna("") != "")].assign(_stem=stem)
    work = work[work.duplicated([c.vendor, "_stem"], keep=False)]

    alerts = []
    for (vendor, _), group in work.groupby([c.vendor, "_stem"], sort=True):
        if len(group) < 2:
            continue
        same_number = group[group.duplicated(invoice_col, keep=False)]
        if len(same_number) >= 2:
            rows, kind = same_number, "the same invoice number"
        else:
            rows = group[group.duplicated(c.amount, keep=False)]
            span = (rows[c.date].max() - rows[c.date].min()).days if len(rows) else 0
            if len(rows) < 2 or span > window_days:
                continue
            kind = "the same amount and invoice numbers that differ only by punctuation or trailing letters"
        rows = rows.sort_values(c.date, kind="mergesort")
        payments = "; ".join(
            f"{_money(a)} on {d.date()} (invoice {i})" for a, d, i in zip(rows[c.amount], rows[c.date], rows[invoice_col])
        )
        alerts.append(
            _alert(
                "duplicate_invoice",
                rows,
                c,
                strength=rows[c.amount].sum() - rows[c.amount].iloc[0],
                explanation=f"{len(rows)} payments to vendor {vendor} carry {kind}: {payments}.",
                evidence={
                    "Payments": str(len(rows)),
                    "Days between first and last": str((rows[c.date].max() - rows[c.date].min()).days),
                    "Value beyond the first payment": _money(rows[c.amount].sum() - rows[c.amount].iloc[0]),
                },
            )
        )
    return alerts


def frequent_payments(
    df: pd.DataFrame,
    c: Columns,
    window_days: int = 7,
    min_count: int = 5,
    min_history_days: int = 28,
    p_value: float = 0.001,
) -> list[Alert]:
    """Runs of payments to one vendor far above that vendor's own earlier rate."""
    alerts = []
    for vendor, group in df.groupby(c.vendor, sort=True):
        if len(group) < min_count:
            continue
        group = group.sort_values(c.date, kind="mergesort")
        days = (group[c.date] - group[c.date].iloc[0]).dt.days.to_numpy()
        index = np.arange(len(days))
        left = np.searchsorted(days, days - (window_days - 1), side="left")
        count = index - left + 1
        history_days = days - (window_days - 1)

        flagged = []
        for i in index[count >= min_count]:
            if history_days[i] >= min_history_days:
                weekly_rate = left[i] / (history_days[i] / 7.0)
                if stats.poisson.sf(count[i] - 1, max(weekly_rate * window_days / 7.0, 1e-9)) < p_value:
                    flagged.append((int(left[i]), int(i)))
            else:
                flagged.append((int(left[i]), int(i)))

        for lo, hi in _runs(flagged):
            rows = group.iloc[lo : hi + 1]
            prior_days = int(days[lo])
            n = len(rows)
            span = int(days[hi] - days[lo]) + 1
            head = (
                f"Vendor {vendor} received {n} payments totalling {_money(rows[c.amount].sum())} in {span} day(s), "
                f"from {rows[c.date].min().date()} to {rows[c.date].max().date()}."
            )
            if prior_days >= min_history_days:
                rate = lo / (prior_days / 7.0)
                tail = (
                    f" Over the {prior_days} days before, the vendor received {lo} payments, "
                    f"an average of {rate:.2f} a week."
                )
                earlier = f"{lo} payments in {prior_days} days ({rate:.2f} a week)"
            elif lo == 0:
                tail = " The run begins with the vendor's first payment in the file, so there is no history to compare with."
                earlier = "none: the run begins with the vendor's first payment in the file"
            else:
                tail = (
                    f" The vendor was first paid {prior_days} day(s) before this run, so there is too little "
                    "history to compare with."
                )
                earlier = f"{lo} payments in {prior_days} days (too little history to compare)"
            alerts.append(
                _alert(
                    "frequent_payments",
                    rows,
                    c,
                    strength=n,
                    explanation=head + tail,
                    evidence={
                        "Payments in the run": str(n),
                        "Length of the run": f"{span} day(s)",
                        "Earlier activity": earlier,
                        "Share of the run's payments that are whole hundreds": f"{np.mean(rows[c.amount] % 100 == 0):.0%}",
                    },
                )
            )
    return alerts


def amount_outliers(
    df: pd.DataFrame, c: Columns, min_history: int = 8, z_cut: float = 4.0, min_ratio: float = 3.0
) -> list[Alert]:
    """Payments several times larger than the vendor's typical earlier payment."""
    alerts = []
    for vendor, group in df.groupby(c.vendor, sort=True):
        if len(group) <= min_history:
            continue
        group = group.sort_values(c.date, kind="mergesort")
        amounts = group[c.amount].to_numpy(dtype=float)
        logs = np.log(np.maximum(amounts, 0.01))
        for i in range(min_history, len(group)):
            prior = logs[:i]
            median = np.median(prior)
            scale = max(1.4826 * np.median(np.abs(prior - median)), 0.15)
            typical = float(np.exp(median))
            ratio = amounts[i] / typical
            if (logs[i] - median) / scale >= z_cut and ratio >= min_ratio:
                row = group.iloc[[i]]
                alerts.append(
                    _alert(
                        "amount_outlier",
                        row,
                        c,
                        strength=ratio,
                        explanation=(
                            f"A payment of {_money(amounts[i])} to vendor {vendor} on {row[c.date].iloc[0].date()} is "
                            f"{ratio:.1f} times the vendor's typical payment of {_money(typical)}, the median of "
                            f"{i} earlier payments. The largest earlier payment was {_money(amounts[:i].max())}."
                        ),
                        evidence={
                            "Payment": _money(amounts[i]),
                            "Typical earlier payment (median)": _money(typical),
                            "Largest earlier payment": _money(float(amounts[:i].max())),
                            "Earlier payments compared": str(i),
                        },
                    )
                )
    return alerts


def below_threshold_clusters(
    df: pd.DataFrame, c: Columns, threshold: float, band: float = 0.10, window_days: int = 7, min_count: int = 3
) -> list[Alert]:
    """Several payments to one vendor, each just under the approval threshold, close together."""
    near = df[(df[c.amount] >= threshold * (1 - band)) & (df[c.amount] < threshold)]
    alerts = []
    for vendor, group in near.groupby(c.vendor, sort=True):
        if len(group) < min_count:
            continue
        group = group.sort_values(c.date, kind="mergesort")
        days = (group[c.date] - group[c.date].iloc[0]).dt.days.to_numpy()
        index = np.arange(len(days))
        left = np.searchsorted(days, days - (window_days - 1), side="left")
        flagged = [(int(left[i]), int(i)) for i in index[(index - left + 1) >= min_count]]
        for lo, hi in _runs(flagged):
            rows = group.iloc[lo : hi + 1]
            total = float(rows[c.amount].sum())
            amounts = ", ".join(_money(a) for a in rows[c.amount])
            alerts.append(
                _alert(
                    "below_threshold_cluster",
                    rows,
                    c,
                    strength=total / threshold,
                    explanation=(
                        f"Vendor {vendor} received {len(rows)} payments between {rows[c.date].min().date()} and "
                        f"{rows[c.date].max().date()}, each within {band:.0%} below the approval threshold of "
                        f"{_money(threshold)} ({amounts}). Together they total {_money(total)}."
                    ),
                    evidence={
                        "Payments": str(len(rows)),
                        "Approval threshold": _money(threshold),
                        "Combined value": _money(total),
                        "Combined value as a multiple of the threshold": f"{total / threshold:.1f}",
                    },
                )
            )
    return alerts
