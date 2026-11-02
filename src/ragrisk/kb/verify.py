"""Programmatic fact-check of every KB document against the golden sources (proposal §7.6).

Expected values are recomputed with plain numpy masks, a different code path
from the pandas group-bys used to write the documents. Every number printed
in a document must then equal one of the recomputed values at the precision
it is printed with. Any mismatch fails the build.
"""
from __future__ import annotations

import re
from typing import Any, Iterable

import numpy as np
import pandas as pd

from . import fmt

NUM_RE = re.compile(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?")
DOC_ID_RE = re.compile(r"^\[[^\]]+\]")


def _tokens(text: str, strip_names: Iterable[str]) -> list[str]:
    text = DOC_ID_RE.sub("", text)
    for name in strip_names:
        text = text.replace(name, " ")
    return NUM_RE.findall(text)


def _matches(token: str, values: np.ndarray) -> bool:
    t = token.replace(",", "")
    decimals = len(t.split(".")[1]) if "." in t else 0
    tol = 0.5 * 10 ** -decimals + 1e-6
    return bool(np.any(np.abs(values - float(t)) <= tol))


def _date_parts(ts: pd.Timestamp) -> list[float]:
    return [ts.day, ts.year]


def _shares(arr: np.ndarray) -> list[float]:
    vals, counts = np.unique(arr, return_counts=True)
    return list(counts / len(arr) * 100) + list(counts)


def expected_summary_values(full: pd.DataFrame, column: str, value: str) -> np.ndarray:
    col = full[column].to_numpy()
    mask = col.astype(str) == value
    n = int(mask.sum())
    late = full["late_delivery_risk"].to_numpy()[mask]
    status = full["delivery_status"].to_numpy()[mask]
    profit = full["order_item_profit"].to_numpy()[mask]
    net = full["order_item_total"].to_numpy()[mask]
    v: list[float] = [
        n,
        len(np.unique(full["order_id"].to_numpy()[mask])),
        n / len(full) * 100,
        late.mean() * 100,
        full["late_delivery_risk"].to_numpy().mean() * 100,
        abs(round(late.mean() * 100, 1) - round(full["late_delivery_risk"].to_numpy().mean() * 100, 1)),
        full["days_shipping_scheduled"].to_numpy()[mask].mean(),
        full["days_shipping_real"].to_numpy()[mask].mean(),
        full["shipping_delay_days"].to_numpy()[mask].mean(),
        full["sales"].to_numpy()[mask].sum(),
        full["order_item_discount"].to_numpy()[mask].sum(),
        net.sum(),
        profit.sum(),
        profit.sum() / net.sum() * 100,
        profit.mean(),
        full["order_item_profit"].to_numpy().mean(),
        (profit < 0).sum(),
        (profit < 0).mean() * 100,
        full["order_item_discount_rate"].to_numpy()[mask].mean() * 100,
        full["order_item_quantity"].to_numpy()[mask].mean(),
    ]
    if (late == 1).any():
        v.append(profit[late == 1].mean())
    if (late == 0).any():
        v.append(profit[late == 0].mean())
    v += _shares(status)
    for c in ["shipping_mode", "customer_segment", "category_name", "product_name", "order_status"]:
        v += _shares(full[c].to_numpy()[mask])
    for c in ["shipping_mode", "market"]:
        keys = full[c].to_numpy()[mask]
        for k in np.unique(keys):
            v.append(late[keys == k].mean() * 100)
    dates = full["order_date"].to_numpy()[mask]
    v += _date_parts(pd.Timestamp(dates.min())) + _date_parts(pd.Timestamp(dates.max()))
    return np.array(v, dtype=float)


def expected_order_values(rows: pd.DataFrame) -> np.ndarray:
    v: list[float] = [rows["order_id"].iloc[0], len(rows)]
    for c in ["order_item_quantity", "order_item_product_price", "order_item_discount",
              "order_item_total", "order_item_profit"]:
        arr = rows[c].to_numpy()
        v += list(arr) + [arr.sum()]
    v += list(rows["sales"].to_numpy()) + [rows["sales"].to_numpy().sum()]
    v += list(rows["order_item_discount_rate"].to_numpy() * 100)
    r = rows.iloc[0]
    v += [r.days_shipping_real, r.days_shipping_scheduled, abs(r.shipping_delay_days), r.late_delivery_risk]
    v += _date_parts(r.order_date) + _date_parts(r.shipping_date)
    return np.array(v, dtype=float)


def verify_kb(
    docs: list[dict[str, Any]],
    full: pd.DataFrame,
    orders: pd.DataFrame,
    kb_cfg: dict[str, Any],
    n_orders: int,
) -> dict[str, Any]:
    errors: list[str] = []
    names = sorted(
        set(full["product_name"]) | set(full["category_name"]) | set(full["department_name"])
        | set(orders["order_city"]) | set(orders["order_state"]),
        key=len, reverse=True,
    )
    names = [n for n in names if any(ch.isdigit() for ch in n)]

    ids = [d["doc_id"] for d in docs]
    if len(set(ids)) != len(ids):
        errors.append("duplicate doc_ids")
    order_docs = [d for d in docs if d["doc_type"] == "order"]
    summary_docs = [d for d in docs if d["doc_type"] != "order"]
    if len(docs) != kb_cfg["total_docs"]:
        errors.append(f"KB has {len(docs)} docs, expected {kb_cfg['total_docs']}")
    if len(order_docs) != n_orders:
        errors.append(f"{len(order_docs)} order docs, expected {n_orders}")
    if {d["metadata"]["order_id"] for d in order_docs} != set(orders["order_id"].unique()):
        errors.append("order docs do not match sampled order IDs")

    checked = 0
    for d in order_docs:
        rows = orders[orders["order_id"] == d["metadata"]["order_id"]]
        expected = expected_order_values(rows)
        for tok in _tokens(d["text"], names):
            checked += 1
            if not _matches(tok, expected):
                errors.append(f"{d['doc_id']}: number {tok} not supported by source rows")

    lo, hi = kb_cfg["summary_words_min"], kb_cfg["summary_words_max"]
    for d in summary_docs:
        m = d["metadata"]
        wc = fmt.word_count(d["text"])
        if not lo <= wc <= hi:
            errors.append(f"{d['doc_id']}: {wc} words outside [{lo}, {hi}]")
        expected = expected_summary_values(full, m["group_column"], m["group_value"])
        for tok in _tokens(d["text"], names):
            checked += 1
            if not _matches(tok, expected):
                errors.append(f"{d['doc_id']}: number {tok} not supported by full dataset")
        # Headline figures must appear verbatim.
        mask = full[m["group_column"]].astype(str) == m["group_value"]
        headline = [
            fmt.count(int(mask.sum())),
            fmt.money(full.loc[mask, "order_item_total"].sum()),
            fmt.money(full.loc[mask, "order_item_profit"].sum()),
        ]
        if d["doc_type"] != "profitability":
            headline.append(fmt.pct(full.loc[mask, "late_delivery_risk"].mean()))
        for h in headline:
            if h not in d["text"]:
                errors.append(f"{d['doc_id']}: headline figure {h} missing")

    return {"ok": not errors, "numbers_checked": checked, "errors": errors}
