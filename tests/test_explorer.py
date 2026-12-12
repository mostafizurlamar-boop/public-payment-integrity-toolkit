import filecmp

import pandas as pd
import pytest

from ppit.cli import main
from ppit.explorer import DISCLAIMER, RULES, ExplorerConfig, check_against_key, normalise_address, run_explorer
from ppit.explorer import rules
from ppit.io import Columns

C = Columns()


def _frame(rows):
    df = pd.DataFrame(rows, columns=["transaction_id", "date", "vendor_id", "amount", "invoice_number"])
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values(["date", "transaction_id"]).reset_index(drop=True)


def _steady(vendor, start, n, amount, every_days=14, prefix="s"):
    """An ordinary vendor paid the same sort of amount at a steady interval."""
    dates = pd.date_range(start, periods=n, freq=f"{every_days}D")
    return [(f"{prefix}{i}", d, vendor, amount + i, f"{vendor}-{i:04d}") for i, d in enumerate(dates)]


def test_duplicate_invoice_same_number():
    df = _frame(_steady("V1", "2024-01-01", 6, 500) + [("dup", "2024-02-20", "V1", 502.0, "V1-0002")])
    alerts = rules.duplicate_invoices(df, C, "invoice_number")
    assert len(alerts) == 1
    assert set(alerts[0].transaction_ids) == {"s2", "dup"}
    assert "same invoice number" in alerts[0].explanation
    assert alerts[0].strength == 502.0


def test_duplicate_invoice_altered_number_needs_same_amount():
    base = _steady("V1", "2024-01-01", 6, 500)
    same_amount = _frame(base + [("dup", "2024-02-05", "V1", 502.0, "V1-0002-A")])
    assert len(rules.duplicate_invoices(same_amount, C, "invoice_number")) == 1

    different_amount = _frame(base + [("dup", "2024-02-05", "V1", 75.0, "V1-0002-A")])
    assert rules.duplicate_invoices(different_amount, C, "invoice_number") == []


def test_same_invoice_number_at_different_vendors_is_not_a_duplicate():
    df = _frame([("a", "2024-01-01", "V1", 100.0, "0001"), ("b", "2024-01-02", "V2", 100.0, "0001")])
    assert rules.duplicate_invoices(df, C, "invoice_number") == []


def test_frequent_payments_against_own_history():
    burst = [(f"b{i}", f"2024-09-0{i + 1}", "V1", 900.0, f"B{i}") for i in range(6)]
    df = _frame(_steady("V1", "2024-01-01", 12, 500) + _steady("V2", "2024-01-01", 30, 80, every_days=7, prefix="t") + burst)
    alerts = rules.frequent_payments(df, C)
    assert len(alerts) == 1
    assert alerts[0].vendor_ids == ["V1"]
    assert set(alerts[0].transaction_ids) == {f"b{i}" for i in range(6)}
    assert "an average of" in alerts[0].explanation


def test_frequent_payments_to_a_new_vendor():
    burst = [(f"b{i}", f"2024-09-0{i + 1}", "NEW", 1000.0, f"B{i}") for i in range(5)]
    alerts = rules.frequent_payments(_frame(burst), C)
    assert len(alerts) == 1
    assert "no history to compare with" in alerts[0].explanation


def test_amount_outlier_uses_only_earlier_payments():
    rows = _steady("V1", "2024-01-01", 10, 500) + [("big", "2024-06-01", "V1", 5000.0, "X")]
    alerts = rules.amount_outliers(_frame(rows), C)
    assert [a.transaction_ids for a in alerts] == [["big"]]
    assert "times the vendor's typical payment" in alerts[0].explanation
    assert alerts[0].strength == pytest.approx(5000 / 504.5)

    # The same large payment made first, before any history exists, cannot be assessed.
    early = [("big", "2023-12-01", "V1", 5000.0, "X")] + _steady("V1", "2024-01-01", 10, 500)
    assert rules.amount_outliers(_frame(early), C) == []


def test_below_threshold_cluster():
    cluster = [(f"c{i}", f"2024-03-0{i + 1}", "V1", 9500.0 + i, f"C{i}") for i in range(3)]
    spread = [(f"d{i}", f"2024-0{i + 4}-15", "V2", 9600.0, f"D{i}") for i in range(3)]
    over = [(f"e{i}", "2024-03-05", "V3", 10000.0, f"E{i}") for i in range(3)]
    alerts = rules.below_threshold_clusters(_frame(cluster + spread + over), C, threshold=10000)
    assert len(alerts) == 1
    assert alerts[0].vendor_ids == ["V1"]
    assert alerts[0].strength == pytest.approx(28503 / 10000)


def test_normalise_address():
    assert normalise_address("12 Maple Street, Northfield") == normalise_address("12 MAPLE ST. Northfield")
    assert normalise_address(None) == ""


def test_shared_address_and_skipped_rules():
    df = _frame(_steady("V1", "2024-01-01", 3, 500) + _steady("V2", "2024-01-01", 3, 700, prefix="t"))
    vendors = pd.DataFrame(
        {"vendor_id": ["V1", "V2", "V3"], "address": ["1 Main Street", "1 main st.", "9 Other Rd"]}
    )
    result = run_explorer(df.drop(columns="invoice_number"), ExplorerConfig(), C, vendors)
    assert [a.rule for a in result.alerts] == ["shared_address"]
    assert result.alerts[0].vendor_ids == ["V1", "V2"]
    assert any("repeated-invoice rule was skipped" in note for note in result.notes)
    assert any("below-threshold rule was skipped" in note for note in result.notes)
    assert set(result.nodes["Kind"]) == {"vendor", "address"}


def test_every_alert_carries_an_explanation_and_checks(small_transactions, small_payments):
    result = run_explorer(small_transactions, ExplorerConfig(approval_threshold=10_000), C, small_payments.vendors)
    assert result.alerts
    frame = result.alerts_frame()
    assert frame["alert_id"].is_unique
    for column in ("explanation", "evidence", "what_to_check", "ordinary_explanations"):
        assert frame[column].str.len().gt(0).all(), column
    assert set(frame["rule"]) <= set(RULES)
    assert {"paid", "registered_at"} == set(result.edges["Relation"])


def test_inserted_scenarios_are_found_on_synthetic_data(small_transactions, small_payments):
    result = run_explorer(small_transactions, ExplorerConfig(approval_threshold=10_000), C, small_payments.vendors)
    check = check_against_key(result, small_payments.key)
    share = {row["scenario"]: row["share"] for row in check["by_scenario"]}
    assert share["duplicate_payment"] == 1.0
    assert share["split_below_threshold"] == 1.0
    # Bursts spread thinly over three weeks fall below the default run size, so only part is found.
    assert 0.3 < share["new_vendor_burst"] < 1.0


def test_cli_end_to_end(small_payments_dir, tmp_path):
    outputs = []
    for name in ("first", "second"):
        out = tmp_path / name
        args = ["explore", "--data", str(small_payments_dir / "synthetic_payments.csv"), "--out", str(out)]
        args += ["--vendors", str(small_payments_dir / "synthetic_vendors.csv"), "--approval-threshold", "10000"]
        args += ["--key", str(small_payments_dir / "synthetic_payments_key.csv")]
        assert main(args) == 0
        outputs.append(out)
    for name in ("alerts.csv", "graph_nodes.csv", "graph_edges.csv"):
        assert filecmp.cmp(outputs[0] / name, outputs[1] / name, shallow=False), name
    report = (outputs[0] / "alerts_report.md").read_text(encoding="utf-8")
    assert DISCLAIMER in report
    assert "Check against the synthetic answer key" in report
