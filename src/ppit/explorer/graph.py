"""Relationships among vendors, departments and addresses.

The relationship data is written as two tables, nodes and edges, that open
directly in graph tools such as Gephi. This release builds the data and one
relationship rule (vendors sharing an address). It does not draw the graph.
"""

from __future__ import annotations

import re

import pandas as pd

from ppit.explorer.rules import Alert, _money
from ppit.io import Columns

_ABBREVIATIONS = {
    "STREET": "ST",
    "AVENUE": "AVE",
    "ROAD": "RD",
    "BOULEVARD": "BLVD",
    "DRIVE": "DR",
    "LANE": "LN",
    "SUITE": "STE",
    "NORTH": "N",
    "SOUTH": "S",
    "EAST": "E",
    "WEST": "W",
}


def normalise_address(address) -> str:
    """Upper-case an address, drop punctuation and apply common abbreviations."""
    if address is None or pd.isna(address):
        return ""
    words = re.sub(r"[^0-9A-Z ]", " ", str(address).upper()).split()
    return " ".join(_ABBREVIATIONS.get(word, word) for word in words)


def shared_addresses(
    df: pd.DataFrame, vendors: pd.DataFrame, c: Columns, address_col: str = "address"
) -> list[Alert]:
    """Vendor records that share an address."""
    if address_col not in vendors.columns:
        return []
    table = vendors.assign(_address=vendors[address_col].map(normalise_address))
    table = table[table["_address"] != ""]
    paid = df.groupby(c.vendor).agg(
        n=(c.amount, "size"), total=(c.amount, "sum"), first=(c.date, "min"), last=(c.date, "max")
    )

    alerts = []
    for address, group in table.groupby("_address", sort=True):
        ids = sorted(group[c.vendor].astype(str).unique())
        if len(ids) < 2:
            continue
        details = []
        for vendor in ids:
            if vendor in paid.index:
                p = paid.loc[vendor]
                details.append(
                    f"{vendor}: {int(p['n'])} payments totalling {_money(p['total'])}, "
                    f"first paid {p['first'].date()}"
                )
            else:
                details.append(f"{vendor}: no payments in the file")
        rows = df[df[c.vendor].isin(ids)]
        total = float(rows[c.amount].sum())
        evidence = {"Address as recorded": str(group[address_col].iloc[0]), "Vendors": ", ".join(ids)}
        if "registered_date" in group.columns:
            registered = pd.to_datetime(group.set_index(c.vendor)["registered_date"], errors="coerce").dropna()
            if len(registered):
                evidence["Registration dates"] = "; ".join(f"{v}: {d.date()}" for v, d in registered.sort_values().items())
        evidence["Combined payments"] = f"{len(rows):,} totalling {_money(total)}"
        alerts.append(
            Alert(
                rule="shared_address",
                vendor_ids=ids,
                transaction_ids=[],
                first_date=str(rows[c.date].min().date()) if len(rows) else "",
                last_date=str(rows[c.date].max().date()) if len(rows) else "",
                total_amount=total,
                strength=float(len(ids)),
                explanation=(
                    f"{len(ids)} vendor records share the address '{group[address_col].iloc[0]}'. "
                    + "; ".join(details)
                    + "."
                ),
                evidence=evidence,
            )
        )
    return alerts


def build_graph(
    df: pd.DataFrame,
    c: Columns,
    vendors: pd.DataFrame | None = None,
    department_col: str | None = None,
    address_col: str = "address",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (nodes, edges) linking departments to the vendors they pay, and vendors to addresses."""
    nodes: dict[str, dict] = {}
    edges: list[dict] = []

    names = {}
    if vendors is not None and "vendor_name" in vendors.columns:
        names = dict(zip(vendors[c.vendor].astype(str), vendors["vendor_name"].astype(str)))
    for vendor in sorted(df[c.vendor].astype(str).unique()):
        nodes[f"vendor:{vendor}"] = {"Label": names.get(vendor, vendor), "Kind": "vendor"}

    if department_col and department_col in df.columns:
        paid = (
            df.groupby([department_col, c.vendor])
            .agg(payments=(c.amount, "size"), total=(c.amount, "sum"), first=(c.date, "min"), last=(c.date, "max"))
            .reset_index()
        )
        for row in paid.itertuples(index=False):
            department, vendor = str(row[0]), str(row[1])
            nodes.setdefault(f"department:{department}", {"Label": department, "Kind": "department"})
            edges.append(
                {
                    "Source": f"department:{department}",
                    "Target": f"vendor:{vendor}",
                    "Relation": "paid",
                    "Weight": round(float(row.total), 2),
                    "Payments": int(row.payments),
                    "FirstDate": str(row.first.date()),
                    "LastDate": str(row.last.date()),
                }
            )

    if vendors is not None and address_col in vendors.columns:
        for vendor, address in zip(vendors[c.vendor].astype(str), vendors[address_col]):
            key = normalise_address(address)
            if not key:
                continue
            nodes.setdefault(f"vendor:{vendor}", {"Label": names.get(vendor, vendor), "Kind": "vendor"})
            nodes.setdefault(f"address:{key}", {"Label": str(address), "Kind": "address"})
            edges.append(
                {
                    "Source": f"vendor:{vendor}",
                    "Target": f"address:{key}",
                    "Relation": "registered_at",
                    "Weight": 1.0,
                    "Payments": 0,
                    "FirstDate": "",
                    "LastDate": "",
                }
            )

    node_table = pd.DataFrame([{"Id": key, **value} for key, value in nodes.items()], columns=["Id", "Label", "Kind"])
    edge_table = pd.DataFrame(
        edges, columns=["Source", "Target", "Relation", "Weight", "Payments", "FirstDate", "LastDate"]
    )
    return node_table, edge_table
