import filecmp
import math

import numpy as np
import pandas as pd
import pytest

from ppit.cli import main
from ppit.drift import LIMITATION, DriftConfig, run_drift
from ppit.drift import stats as st
from ppit.drift.monitor import MATERIAL, STABLE


def test_psi_hand_checked():
    # p = (0.5, 0.5), q = (0.25, 0.75): (-0.25)ln(0.5) + (0.25)ln(1.5)
    expected = -0.25 * math.log(0.5) + 0.25 * math.log(1.5)
    assert math.isclose(st.psi_from_counts([50, 50], [25, 75]), expected)
    assert st.psi_from_counts([10, 30, 60], [20, 60, 120]) == pytest.approx(0.0, abs=1e-12)


def test_psi_handles_empty_bins():
    value = st.psi_from_counts([100, 0], [50, 50])
    assert math.isfinite(value) and value > 0.25


def test_numeric_psi_detects_a_shift():
    rng = np.random.default_rng(0)
    reference = rng.lognormal(7, 1, 5000)
    assert st.numeric_psi(reference, rng.lognormal(7, 1, 5000)) < 0.02
    assert st.numeric_psi(reference, rng.lognormal(8, 1, 5000)) > 0.25


def test_two_proportion_test_hand_checked():
    # 10/100 against 20/100: z = 0.1 / sqrt(0.15 * 0.85 * 0.02) = 1.980
    assert st.two_proportion_test(10, 100, 20, 100) == pytest.approx(0.0477, abs=0.0005)
    assert math.isnan(st.two_proportion_test(0, 0, 5, 10))


def _stationary(seed=0, n=6000):
    """Two years of transactions with no change in any distribution."""
    rng = np.random.default_rng(seed)
    days = np.sort(rng.integers(0, 730, n))
    return pd.DataFrame(
        {
            "transaction_id": [f"T{i}" for i in range(n)],
            "date": pd.Timestamp("2023-01-01") + pd.to_timedelta(days, unit="D"),
            "vendor_id": [f"V{v}" for v in rng.integers(0, 150, n)],
            "amount": np.round(rng.lognormal(7, 1, n), 2),
            "method": rng.choice(["ach", "check"], n, p=[0.7, 0.3]),
            "alert": (rng.random(n) < 0.03).astype(int),
        }
    )


CONFIG = dict(reference_end="2024-01-01", recent_start="2024-07-01", categorical=["method"], alert_col="alert")


def test_no_difference_reported_for_stationary_data():
    result = run_drift(_stationary(), DriftConfig(**CONFIG))
    assert len(result.checks) == 7
    assert {check.level for check in result.checks} == {STABLE}
    assert result.windows["n_reference"] + result.windows["n_recent"] < 6000


def test_injected_changes_are_reported():
    df = _stationary()
    recent = df["date"] >= "2024-07-01"
    rng = np.random.default_rng(1)
    df.loc[recent, "amount"] *= 3
    df.loc[recent, "vendor_id"] = "NEW" + df.loc[recent, "vendor_id"]
    df.loc[recent, "method"] = "instant"
    df.loc[recent, "alert"] = (rng.random(int(recent.sum())) < 0.10).astype(int)

    levels = {check.measure: check for check in run_drift(df, DriftConfig(**CONFIG)).checks}
    assert levels["Distribution of payment amounts"].level == MATERIAL
    assert "differs materially" in levels["Distribution of payment amounts"].statement
    assert levels["Payments to vendors not seen in the reference period"].level == MATERIAL
    assert levels["Mix of values in 'method'"].level == MATERIAL
    assert "instant" in levels["Mix of values in 'method'"].statement
    assert levels["Share of transactions alerted ('alert')"].level == MATERIAL
    assert levels["Payments per week"].level == STABLE


def test_small_alert_rate_change_is_not_flagged_without_evidence():
    df = _stationary(n=1500)
    df["alert"] = 0
    df.loc[df.index[:3], "alert"] = 1  # three alerts in the reference window
    recent = df.index[df["date"] >= "2024-07-01"]
    df.loc[recent[:2], "alert"] = 1  # a higher rate, but far too few alerts to tell
    check = run_drift(df, DriftConfig(**CONFIG)).checks[-1]
    assert check.area == "Model alert rate"
    assert check.p_value >= 0.05 and check.level == STABLE


def test_windows_must_not_overlap():
    with pytest.raises(ValueError, match="must not overlap"):
        run_drift(_stationary(), DriftConfig(reference_end="2024-06-01", recent_start="2024-01-01"))


def test_unknown_column_is_reported():
    with pytest.raises(ValueError, match="not in the data"):
        run_drift(_stationary(), DriftConfig(reference_end="2024-01-01", categorical=["nope"]))


def test_cli_end_to_end(small_payments_dir, tmp_path):
    data = str(small_payments_dir / "synthetic_payments.csv")
    bench = tmp_path / "bench"
    assert main(["benchmark", "--data", data, "--out", str(bench), "--train-end", "2023-07-01"]) == 0

    outputs = []
    for name in ("first", "second"):
        out = tmp_path / name
        args = ["drift", "--data", data, "--out", str(out), "--reference-end", "2023-07-01"]
        args += ["--recent-start", "2023-10-01", "--categorical", "payment_method,department_id"]
        args += ["--scores", str(bench / "scored_transactions.csv"), "--alert-col", "alert_static"]
        assert main(args) == 0
        outputs.append(out)

    for name in ("drift_checks.csv", "drift_by_period.csv", "amount_psi_by_period.svg"):
        assert filecmp.cmp(outputs[0] / name, outputs[1] / name, shallow=False), name

    report = (outputs[0] / "drift_report.md").read_text(encoding="utf-8")
    assert LIMITATION in report
    assert "Model alert rate" in report
    checks = pd.read_csv(outputs[0] / "drift_checks.csv")
    assert len(checks) == 8


def test_streaming_detector_signals_a_change_in_alert_rate():
    pytest.importorskip("river")
    from ppit.drift.streaming import detect_alert_rate_changes

    rng = np.random.default_rng(5)
    steady = (rng.random(4000) < 0.02).astype(int)
    assert detect_alert_rate_changes(steady) == []

    shifted = np.concatenate([steady, (rng.random(4000) < 0.10).astype(int)])
    dates = pd.date_range("2024-01-01", periods=len(shifted), freq="h")
    changes = detect_alert_rate_changes(shifted, dates=dates)
    assert changes and changes[0]["index"] >= 4000
    assert "date" in changes[0]
