"""Statistics for comparing a recent window with a reference window."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats


def psi_from_counts(reference_counts, recent_counts, floor: float = 1e-4) -> float:
    """Population Stability Index between two sets of bin counts.

    PSI sums ``(q - p) * ln(q / p)`` over bins, where ``p`` and ``q`` are the
    shares of the reference and recent windows in each bin. It is zero when the
    two distributions are identical and grows as they move apart. Shares are
    floored at ``floor`` so that an empty bin does not produce an infinite value.
    """
    reference = np.asarray(reference_counts, dtype=float)
    recent = np.asarray(recent_counts, dtype=float)
    if reference.sum() == 0 or recent.sum() == 0:
        return float("nan")
    p = np.clip(reference / reference.sum(), floor, None)
    q = np.clip(recent / recent.sum(), floor, None)
    return float(np.sum((q - p) * np.log(q / p)))


def quantile_edges(reference: np.ndarray, n_bins: int = 10) -> np.ndarray:
    """Bin edges at the reference window's quantiles, open at both ends."""
    inner = np.unique(np.quantile(reference, np.linspace(0, 1, n_bins + 1)[1:-1]))
    return np.concatenate(([-np.inf], inner, [np.inf]))


def numeric_psi(reference: np.ndarray, recent: np.ndarray, n_bins: int = 10) -> float:
    """PSI of a numeric variable, using bins that each hold about a tenth of the reference window."""
    edges = quantile_edges(reference, n_bins)
    return psi_from_counts(np.histogram(reference, edges)[0], np.histogram(recent, edges)[0])


def categorical_counts(reference: pd.Series, recent: pd.Series) -> pd.DataFrame:
    """Counts per category in each window, over the union of categories."""
    a = reference.fillna("(blank)").astype(str).value_counts()
    b = recent.fillna("(blank)").astype(str).value_counts()
    table = pd.DataFrame({"reference": a, "recent": b}).fillna(0).astype(int)
    return table.sort_index()


def ks_test(reference: np.ndarray, recent: np.ndarray) -> tuple[float, float]:
    """Two-sample Kolmogorov-Smirnov statistic and p-value."""
    result = stats.ks_2samp(reference, recent)
    return float(result.statistic), float(result.pvalue)


def chi_square_test(table: pd.DataFrame) -> float:
    """p-value of a chi-square test that category shares are the same in both windows."""
    observed = table[(table["reference"] + table["recent"]) > 0].to_numpy().T
    if observed.shape[1] < 2 or (observed.sum(axis=1) == 0).any():
        return float("nan")
    return float(stats.chi2_contingency(observed).pvalue)


def two_proportion_test(successes_a: int, n_a: int, successes_b: int, n_b: int) -> float:
    """Two-sided p-value for a difference between two proportions."""
    if n_a == 0 or n_b == 0:
        return float("nan")
    pooled = (successes_a + successes_b) / (n_a + n_b)
    spread = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    if spread == 0:
        return float("nan")
    z = (successes_b / n_b - successes_a / n_a) / spread
    return float(2 * stats.norm.sf(abs(z)))
