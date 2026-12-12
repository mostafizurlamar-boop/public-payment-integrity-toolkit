"""Alert-volume, precision and recall measures.

Labels are floats: 1.0 (known positive), 0.0 (known negative) or NaN (outcome
not known). Transactions with an unknown outcome still generate alerts and
still take reviewer time, so they count toward alert volume. They are left out
of precision and recall, which can only be computed where the outcome is known.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score


def ratio(numerator: float, denominator: float) -> float:
    return float(numerator) / float(denominator) if denominator else float("nan")


def threshold_metrics(scores: np.ndarray, labels: np.ndarray, threshold: float) -> dict:
    """Alerts raised by a fixed score threshold, and their precision and recall."""
    alert = scores >= threshold
    known = ~np.isnan(labels)
    positive = labels == 1
    true_positives = int((alert & positive).sum())
    alerts_known = int((alert & known).sum())
    return {
        "n_alerts": int(alert.sum()),
        "alert_rate": ratio(alert.sum(), len(scores)),
        "alerts_with_known_outcome": alerts_known,
        "alert_true_positives": true_positives,
        "precision": ratio(true_positives, alerts_known),
        "recall": ratio(true_positives, positive.sum()),
    }


def top_k_metrics(scores: np.ndarray, labels: np.ndarray, k: int) -> dict:
    """Precision and recall when a reviewer examines only the ``k`` highest scores."""
    k = int(min(k, len(scores)))
    order = np.argsort(-scores, kind="stable")[:k]
    top = labels[order]
    true_positives = int((top == 1).sum())
    return {
        "top_k": k,
        "top_k_true_positives": true_positives,
        "precision_at_k": ratio(true_positives, (~np.isnan(top)).sum()),
        "recall_at_k": ratio(true_positives, (labels == 1).sum()),
    }


def average_precision(scores: np.ndarray, labels: np.ndarray) -> float:
    """Average precision over transactions with a known outcome."""
    known = ~np.isnan(labels)
    y = labels[known]
    if len(y) == 0 or y.sum() == 0 or y.sum() == len(y):
        return float("nan")
    return float(average_precision_score(y, scores[known]))


LABEL_BASED = ["precision", "recall", "precision_at_k", "recall_at_k", "average_precision"]
