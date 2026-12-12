"""Command-line interface: ``ppit <command>``."""

from __future__ import annotations

import argparse
import sys

import ppit
from ppit.io import Columns, file_sha256, load_transactions


def _add_column_options(parser: argparse.ArgumentParser, with_label: bool = True) -> None:
    group = parser.add_argument_group("column names (change these if your file uses different headers)")
    group.add_argument("--id-col", default="transaction_id")
    group.add_argument("--date-col", default="date")
    group.add_argument("--amount-col", default="amount")
    group.add_argument("--vendor-col", default="vendor_id")
    if with_label:
        group.add_argument("--label-col", default="label")


def _columns(args: argparse.Namespace) -> Columns:
    return Columns(
        transaction_id=args.id_col,
        date=args.date_col,
        amount=args.amount_col,
        vendor=args.vendor_col,
        label=getattr(args, "label_col", "label"),
    )


def _cmd_make_data(args: argparse.Namespace) -> int:
    from ppit.datasets import write_payments

    paths = write_payments(args.out, seed=args.seed, n_months=args.months)
    for path in paths.values():
        print(f"wrote {path.as_posix()}")
    return 0


def _cmd_benchmark(args: argparse.Namespace) -> int:
    from ppit.benchmark import BenchmarkConfig, run_benchmark, write_outputs

    columns = _columns(args)
    df = load_transactions(args.data, columns, require_label=True)
    config = BenchmarkConfig(
        train_end=args.train_end,
        period=args.period,
        alert_rate=args.alert_rate,
        review_capacity=args.review_capacity,
        label_delay_periods=args.label_delay,
        min_label_coverage=args.min_label_coverage,
        minutes_per_alert=args.minutes_per_alert,
        seed=args.seed,
    )
    result = run_benchmark(df, config, columns)
    paths = write_outputs(result, args.out, args.data, file_sha256(args.data))
    print(f"wrote {paths['report'].as_posix()}")
    return 0


def _cmd_drift(args: argparse.Namespace) -> int:
    import pandas as pd

    from ppit.drift import DriftConfig, run_drift, write_outputs

    columns = _columns(args)
    df = load_transactions(args.data, columns)
    if args.scores:
        if not args.alert_col:
            raise ValueError("--scores needs --alert-col to name the 0/1 alert column in the scores file.")
        scores = pd.read_csv(args.scores, dtype={columns.transaction_id: str})
        for name in (columns.transaction_id, args.alert_col):
            if name not in scores.columns:
                raise ValueError(f"{args.scores}: column '{name}' not found.")
        df = df.merge(scores[[columns.transaction_id, args.alert_col]], on=columns.transaction_id, how="left")
    config = DriftConfig(
        reference_end=args.reference_end,
        recent_start=args.recent_start,
        reference_start=args.reference_start,
        recent_end=args.recent_end,
        categorical=[name for name in (args.categorical or "").split(",") if name],
        alert_col=args.alert_col,
        period=args.period,
    )
    result = run_drift(df, config, columns)
    paths = write_outputs(result, args.out, args.data, file_sha256(args.data), args.scores)
    print(f"wrote {paths['report'].as_posix()}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ppit",
        description="Public Payment Integrity Toolkit. Outputs are screening aids, not findings of fraud.",
    )
    parser.add_argument("--version", action="version", version=f"ppit {ppit.__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    make_data = commands.add_parser("make-data", help="write the synthetic payment dataset")
    make_data.add_argument("--out", required=True, help="directory to write the CSV files to")
    make_data.add_argument("--seed", type=int, default=7)
    make_data.add_argument("--months", type=int, default=24)
    make_data.set_defaults(func=_cmd_make_data)

    benchmark = commands.add_parser(
        "benchmark", help="train on older transactions, evaluate on later ones, and write a report"
    )
    benchmark.add_argument("--data", required=True, help="transaction CSV file")
    benchmark.add_argument("--out", required=True, help="directory to write the report to")
    benchmark.add_argument("--train-end", help="first day NOT used for initial training (YYYY-MM-DD)")
    benchmark.add_argument("--period", choices=["M", "Q"], default="M", help="evaluate by month or quarter")
    benchmark.add_argument("--alert-rate", type=float, default=0.02)
    benchmark.add_argument("--review-capacity", type=int, default=25, help="alerts a reviewer can examine per period")
    benchmark.add_argument("--label-delay", type=int, default=1, help="periods before outcomes are known")
    benchmark.add_argument("--min-label-coverage", type=float, default=0.8)
    benchmark.add_argument(
        "--minutes-per-alert", type=float, default=20.0, help="assumed review time per alert, for workload hours"
    )
    benchmark.add_argument("--seed", type=int, default=0)
    _add_column_options(benchmark)
    benchmark.set_defaults(func=_cmd_benchmark)

    drift = commands.add_parser(
        "drift", help="compare recent transactions with a reference period and write a report"
    )
    drift.add_argument("--data", required=True, help="transaction CSV file")
    drift.add_argument("--out", required=True, help="directory to write the report to")
    drift.add_argument("--reference-end", required=True, help="first day after the reference period (YYYY-MM-DD)")
    drift.add_argument("--reference-start", help="first day of the reference period (default: start of file)")
    drift.add_argument("--recent-start", help="first day of the recent period (default: last 90 days of file)")
    drift.add_argument("--recent-end", help="last day of the recent period (default: end of file)")
    drift.add_argument("--categorical", help="comma-separated categorical columns to compare")
    drift.add_argument("--scores", help="CSV with transaction IDs and an alert column, e.g. scored_transactions.csv")
    drift.add_argument("--alert-col", help="0/1 column marking transactions a model alerted on")
    drift.add_argument("--period", choices=["M", "Q"], default="M", help="period for the over-time table")
    _add_column_options(drift, with_label=False)
    drift.set_defaults(func=_cmd_drift)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, FileNotFoundError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
