"""Optional streaming change detection using the River library.

The main drift monitor compares two fixed windows. Where transactions are
scored continuously, a streaming detector can instead watch the alert stream
one transaction at a time and signal when its average shifts.

This module wraps River's ADWIN detector for that purpose. River is not
installed with the toolkit; install it with ``pip install river``.

The limitation that applies to the whole monitor applies here: a signalled
change in the alert rate is a change in the data, not evidence that fraud has
increased or that the model is less accurate.
"""

from __future__ import annotations

from typing import Iterable, Sequence


def detect_alert_rate_changes(
    alerts: Iterable[int], dates: Sequence | None = None, delta: float = 0.002
) -> list[dict]:
    """Return the points at which ADWIN signals a change in the alert rate.

    Parameters
    ----------
    alerts:
        0/1 alert flags in chronological order, one per transaction.
    dates:
        Optional transaction dates, the same length as ``alerts``. When given,
        each signalled change carries the date at which it was signalled.
    delta:
        ADWIN's significance parameter. Smaller values signal less readily.

    Each returned item gives the position in the stream at which the change
    was signalled and ADWIN's estimate of the alert rate just afterwards. A
    detector signals some time after a change begins, so the position marks
    when the change became detectable, not when it started.
    """
    try:
        from river import drift
    except ImportError as error:  # pragma: no cover - exercised only without River
        raise ImportError(
            "Streaming change detection needs the River library. Install it with: pip install river"
        ) from error

    detector = drift.ADWIN(delta=delta)
    changes: list[dict] = []
    for index, value in enumerate(alerts):
        detector.update(int(value))
        if detector.drift_detected:
            change = {"index": index, "estimated_alert_rate": float(detector.estimation)}
            if dates is not None:
                change["date"] = str(dates[index])[:10]
            changes.append(change)
    return changes
