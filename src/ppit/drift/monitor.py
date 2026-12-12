"""Payment and Procurement Drift Monitor.

Compares a recent window of transactions with a reference window, normally the
data a screening model was developed on, and says in plain language where the
two differ.

A difference found here is a description of the data. It does not show that
fraud has increased or that a model has become inaccurate. Confirming a change
in model performance requires outcome labels for the recent period.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd

from ppit.drift import stats as st
from ppit.io import Columns

STABLE, MODERATE, MATERIAL = "stable", "moderate", "material"
LEVEL_WORDS = {
    STABLE: "is similar to",
    MODERATE: "differs moderately from",
    MATERIAL: "differs materially from",
}


@dataclass
class DriftThresholds:
    """Cut-offs that turn a statistic into a level. All are rules of thumb and can be changed."""

    psi_moderate: float = 0.10
    psi_material: float = 0.25
    relative_moderate: float = 0.20
    relative_material: float = 0.50
    new_vendor_moderate: float = 0.05
    new_vendor_material: float = 0.15
    concentration_moderate: float = 0.05
    concentration_material: float = 0.10


@dataclass
class DriftConfig:
    reference_end: str
    """First day after the reference window (YYYY-MM-DD)."""
    recent_start: str | None = None
    """First day of the recent window. Defaults to 90 days before the last date in the file."""
    reference_start: str | None = None
    recent_end: str | None = None
    categorical: list[str] = field(default_factory=list)
    """Categorical columns to compare, such as payment method or department."""
    alert_col: str | None = None
    """A 0/1 column marking transactions a model alerted on."""
    period: str = "M"
    thresholds: DriftThresholds = field(default_factory=DriftThresholds)


@dataclass
class DriftCheck:
    area: str
    measure: str
    reference: str
    recent: str
    statistic: str
    p_value: float
    level: str
    statement: str


@dataclass
class DriftResult:
    config: DriftConfig
    windows: dict
    checks: list[DriftCheck]
    by_period: pd.DataFrame
    notes: list[str]

    def checks_frame(self) -> pd.DataFrame:
        return pd.DataFrame([asdict(check) for check in self.checks])

    def to_dict(self) -> dict:
        return {
            "config": asdict(self.config),
            "windows": self.windows,
            "notes": self.notes,
            "checks": [asdict(check) for check in self.checks],
            "by_period": self.by_period.to_dict(orient="records"),
        }


def _level(value: float, moderate: float, material: float) -> str:
    if np.isnan(value):
        return STABLE
    return MATERIAL if value >= material else MODERATE if value >= moderate else STABLE


def _money(value: float) -> str:
    return f"{value:,.2f}"


def _share(value: float) -> str:
    return "n/a" if np.isnan(value) else f"{value:.1%}"


def _weekly_counts(dates: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> np.ndarray:
    """Transactions in each complete 7-day block of the window."""
    n_weeks = int(((end - start).days + 1) // 7)
    if n_weeks < 1:
        return np.array([float(len(dates))])
    block = ((dates - start).dt.days // 7).to_numpy()
    return np.bincount(block[block < n_weeks], minlength=n_weeks).astype(float)


def _vendor_month_counts(df: pd.DataFrame, columns: Columns) -> np.ndarray:
    """Number of payments each active vendor received in each month."""
    months = df[columns.date].dt.to_period("M")
    return df.groupby([df[columns.vendor], months]).size().to_numpy()


def _top_share(df: pd.DataFrame, columns: Columns, top: int = 10) -> float:
    totals = df.groupby(columns.vendor)[columns.amount].sum().sort_values(ascending=False)
    return float(totals.head(top).sum() / totals.sum()) if totals.sum() else float("nan")


def run_drift(df: pd.DataFrame, config: DriftConfig, columns: Columns | None = None) -> DriftResult:
    """Compare the recent window with the reference window.

    ``df`` must be in chronological order, as returned by ``load_transactions``.
    """
    columns = columns or Columns()
    t = config.thresholds
    dates = df[columns.date]
    first, last = dates.min(), dates.max()

    reference_start = pd.Timestamp(config.reference_start) if config.reference_start else first
    reference_end = pd.Timestamp(config.reference_end)
    recent_end = pd.Timestamp(config.recent_end) if config.recent_end else last
    recent_start = pd.Timestamp(config.recent_start) if config.recent_start else recent_end - pd.Timedelta(days=89)
    if recent_start < reference_end:
        raise ValueError(
            f"The recent window starts {recent_start.date()}, before the reference window ends "
            f"({reference_end.date()}). The two windows must not overlap."
        )

    reference = df[(dates >= reference_start) & (dates < reference_end)]
    recent = df[(dates >= recent_start) & (dates <= recent_end)]
    if reference.empty or recent.empty:
        raise ValueError(
            f"A window is empty: {len(reference)} reference and {len(recent)} recent transactions. "
            f"The file covers {first.date()} to {last.date()}."
        )
    for name in config.categorical + ([config.alert_col] if config.alert_col else []):
        if name not in df.columns:
            raise ValueError(f"Column '{name}' is not in the data. Columns found: {list(df.columns)}")

    notes: list[str] = []
    for name, window in (("reference", reference), ("recent", recent)):
        if len(window) < 200:
            notes.append(
                f"The {name} window holds only {len(window)} transactions. Comparisons based on so few "
                "records are unstable."
            )

    checks: list[DriftCheck] = []
    ref_amount = reference[columns.amount].to_numpy(dtype=float)
    new_amount = recent[columns.amount].to_numpy(dtype=float)

    # 1. Payment amounts.
    amount_psi = st.numeric_psi(ref_amount, new_amount)
    ks_statistic, ks_p = st.ks_test(ref_amount, new_amount)
    level = _level(amount_psi, t.psi_moderate, t.psi_material)
    checks.append(
        DriftCheck(
            area="Payment amounts",
            measure="Distribution of payment amounts",
            reference=f"median {_money(np.median(ref_amount))}; 95th percentile {_money(np.quantile(ref_amount, 0.95))}",
            recent=f"median {_money(np.median(new_amount))}; 95th percentile {_money(np.quantile(new_amount, 0.95))}",
            statistic=f"PSI {amount_psi:.3f}; KS {ks_statistic:.3f}",
            p_value=ks_p,
            level=level,
            statement=f"The recent distribution of payment amounts {LEVEL_WORDS[level]} the reference period.",
        )
    )

    # 2. Payment frequency: overall volume.
    ref_weekly = _weekly_counts(reference[columns.date], reference_start, reference_end - pd.Timedelta(days=1))
    new_weekly = _weekly_counts(recent[columns.date], recent_start, recent_end)
    change = float(new_weekly.mean() / ref_weekly.mean() - 1) if ref_weekly.mean() else float("nan")
    level = _level(abs(change), t.relative_moderate, t.relative_material)
    checks.append(
        DriftCheck(
            area="Payment frequency",
            measure="Payments per week",
            reference=f"{ref_weekly.mean():,.1f} per week",
            recent=f"{new_weekly.mean():,.1f} per week",
            statistic=f"change {change:+.1%}",
            p_value=float("nan"),
            level=level,
            statement=f"The recent weekly number of payments {LEVEL_WORDS[level]} the reference period.",
        )
    )

    # 3. Payment frequency: payments per vendor per month.
    ref_vm, new_vm = _vendor_month_counts(reference, columns), _vendor_month_counts(recent, columns)
    edges = np.array([0.5, 1.5, 2.5, 3.5, 5.5, np.inf])
    vm_psi = st.psi_from_counts(np.histogram(ref_vm, edges)[0], np.histogram(new_vm, edges)[0])
    level = _level(vm_psi, t.psi_moderate, t.psi_material)
    checks.append(
        DriftCheck(
            area="Payment frequency",
            measure="Payments per active vendor per month",
            reference=f"mean {ref_vm.mean():.2f}; {np.mean(ref_vm >= 6):.1%} of vendor-months with 6 or more",
            recent=f"mean {new_vm.mean():.2f}; {np.mean(new_vm >= 6):.1%} of vendor-months with 6 or more",
            statistic=f"PSI {vm_psi:.3f}",
            p_value=float("nan"),
            level=level,
            statement=f"How often individual vendors are paid in the recent period {LEVEL_WORDS[level]} the reference period.",
        )
    )

    # 4. Vendor activity: payments to vendors absent from the reference window.
    known_vendors = set(reference[columns.vendor])
    to_new = ~recent[columns.vendor].isin(known_vendors)
    new_share = float(to_new.mean())
    new_amount_share = float(recent.loc[to_new, columns.amount].sum() / recent[columns.amount].sum())
    level = _level(new_share, t.new_vendor_moderate, t.new_vendor_material)
    statement = {
        STABLE: "Few recent payments go to vendors that were absent from the reference period.",
        MODERATE: "A moderate share of recent payments goes to vendors that were absent from the reference period.",
        MATERIAL: "A large share of recent payments goes to vendors that were absent from the reference period.",
    }[level]
    checks.append(
        DriftCheck(
            area="Vendor activity",
            measure="Payments to vendors not seen in the reference period",
            reference=f"{len(known_vendors):,} vendors active",
            recent=(
                f"{_share(new_share)} of payments and {_share(new_amount_share)} of value go to "
                f"{recent.loc[to_new, columns.vendor].nunique():,} vendors not seen before"
            ),
            statistic=f"share {new_share:.3f}",
            p_value=float("nan"),
            level=level,
            statement=statement,
        )
    )

    # 5. Vendor activity: concentration.
    ref_top, new_top = _top_share(reference, columns), _top_share(recent, columns)
    level = _level(abs(new_top - ref_top), t.concentration_moderate, t.concentration_material)
    checks.append(
        DriftCheck(
            area="Vendor activity",
            measure="Share of total value paid to the 10 largest vendors",
            reference=_share(ref_top),
            recent=_share(new_top),
            statistic=f"change {100 * (new_top - ref_top):+.1f} points",
            p_value=float("nan"),
            level=level,
            statement=f"The concentration of spending among the largest vendors {LEVEL_WORDS[level]} the reference period.",
        )
    )

    # 6. Categorical columns.
    for name in config.categorical:
        counts = st.categorical_counts(reference[name], recent[name])
        cat_psi = st.psi_from_counts(counts["reference"], counts["recent"])
        level = _level(cat_psi, t.psi_moderate, t.psi_material)
        unseen = counts.index[(counts["reference"] == 0) & (counts["recent"] > 0)].tolist()
        top_ref = counts["reference"].idxmax()
        top_new = counts["recent"].idxmax()
        statement = f"The recent mix of values in '{name}' {LEVEL_WORDS[level]} the reference period."
        if unseen:
            shown = ", ".join(unseen[:5]) + (" and others" if len(unseen) > 5 else "")
            statement += f" Values not present in the reference period: {shown}."
        checks.append(
            DriftCheck(
                area="Categories",
                measure=f"Mix of values in '{name}'",
                reference=f"most common: {top_ref} ({counts['reference'].max() / counts['reference'].sum():.1%})",
                recent=f"most common: {top_new} ({counts['recent'].max() / counts['recent'].sum():.1%})",
                statistic=f"PSI {cat_psi:.3f}",
                p_value=st.chi_square_test(counts),
                level=level,
                statement=statement,
            )
        )

    # 7. Model alert rate.
    if config.alert_col:
        ref_alert = pd.to_numeric(reference[config.alert_col], errors="coerce").dropna()
        new_alert = pd.to_numeric(recent[config.alert_col], errors="coerce").dropna()
        if ref_alert.empty or new_alert.empty:
            notes.append(
                f"The alert-rate check was skipped: '{config.alert_col}' has no values in one of the windows."
            )
        else:
            ref_rate, new_rate = float(ref_alert.mean()), float(new_alert.mean())
            p_value = st.two_proportion_test(int(ref_alert.sum()), len(ref_alert), int(new_alert.sum()), len(new_alert))
            relative = new_rate / ref_rate - 1 if ref_rate else float("nan")
            level = _level(abs(relative), t.relative_moderate, t.relative_material)
            if not np.isnan(p_value) and p_value >= 0.05:
                level = STABLE
            checks.append(
                DriftCheck(
                    area="Model alert rate",
                    measure=f"Share of transactions alerted ('{config.alert_col}')",
                    reference=f"{ref_rate:.2%} ({int(ref_alert.sum()):,} of {len(ref_alert):,})",
                    recent=f"{new_rate:.2%} ({int(new_alert.sum()):,} of {len(new_alert):,})",
                    statistic=f"change {relative:+.1%}",
                    p_value=p_value,
                    level=level,
                    statement=f"The model's recent alert rate {LEVEL_WORDS[level]} the reference period.",
                )
            )

    # Period-by-period view from the end of the reference window onwards.
    later = df[dates >= reference_end]
    rows = []
    for period, chunk in later.groupby(later[columns.date].dt.to_period(config.period)):
        row = {
            "period": str(period),
            "n_transactions": int(len(chunk)),
            "median_amount": float(chunk[columns.amount].median()),
            "amount_psi": st.numeric_psi(ref_amount, chunk[columns.amount].to_numpy(dtype=float)),
            "new_vendor_share": float((~chunk[columns.vendor].isin(known_vendors)).mean()),
        }
        if config.alert_col:
            alerts = pd.to_numeric(chunk[config.alert_col], errors="coerce").dropna()
            row["alert_rate"] = float(alerts.mean()) if len(alerts) else float("nan")
        rows.append(row)

    windows = {
        "reference_start": str(reference_start.date()),
        "reference_end_exclusive": str(reference_end.date()),
        "recent_start": str(recent_start.date()),
        "recent_end": str(recent_end.date()),
        "n_reference": int(len(reference)),
        "n_recent": int(len(recent)),
    }
    return DriftResult(config=config, windows=windows, checks=checks, by_period=pd.DataFrame(rows), notes=notes)
