"""Cleaning and preprocessing (proposal Tables 7.3 and 7.4).

`clean()` returns the cleaned frame plus a log dict that is written to the
golden-source manifest, so every rule applied is documented for the thesis.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .country_names import COUNTRY_ES_TO_EN, COUNTRY_SAME_IN_EN, STORE_COUNTRY_TO_EN
from .load import RENAME

DROPPED_COLUMNS = {
    # Customer PII (Table 7.3)
    "Customer Fname": "customer PII",
    "Customer Lname": "customer PII",
    "Customer Email": "customer PII (already masked)",
    "Customer Password": "customer PII (already masked)",
    "Customer Street": "customer PII",
    "Customer Zipcode": "customer PII",
    # Identifiers (Table 7.3); Order Id is kept (decision D3)
    "Customer Id": "identifier",
    "Order Customer Id": "identifier",
    "Order Item Id": "identifier",
    "Order Item Cardprod Id": "identifier",
    "Product Card Id": "identifier",
    "Product Category Id": "identifier",
    "Category Id": "identifier",
    "Department Id": "identifier",
    # Duplicates (verified identical to a kept column)
    "Product Price": "duplicate of Order Item Product Price",
    "Benefit per order": "duplicate of Order Profit Per Order",
    "Sales per customer": "duplicate of Order Item Total",
    # Constant / empty / unusable
    "Product Status": "constant (always 0)",
    "Product Description": "always empty",
    "Product Image": "URL, no analytical value",
    "Order Zipcode": "86% missing",
    "Latitude": "store coordinates",
    "Longitude": "store coordinates",
}

MONEY_COLUMNS = [
    "order_item_product_price", "order_item_discount", "sales",
    "order_item_total", "order_item_profit",
]
RATIO_COLUMNS = ["order_item_discount_rate", "order_item_profit_ratio"]
INT_COLUMNS = [
    "days_shipping_real", "days_shipping_scheduled", "late_delivery_risk",
    "order_item_quantity", "order_id",
]
# Fields that describe the order, not the item; must be constant per order.
ORDER_LEVEL_COLUMNS = [
    "order_date", "shipping_date", "shipping_mode", "delivery_status",
    "late_delivery_risk", "days_shipping_real", "days_shipping_scheduled",
    "order_status", "payment_type", "customer_segment", "market",
    "order_region", "order_country", "order_state", "order_city",
]


def _normalise_text(s: pd.Series) -> pd.Series:
    return s.astype("string").str.strip().str.replace(r"\s+", " ", regex=True)


def clean(raw: pd.DataFrame, date_format: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    log: dict[str, Any] = {"raw_rows": len(raw), "raw_columns": len(raw.columns)}

    expected = set(RENAME) | set(DROPPED_COLUMNS)
    unknown = set(raw.columns) - expected
    missing = expected - set(raw.columns)
    if unknown or missing:
        raise ValueError(f"Unexpected schema. unknown={unknown} missing={missing}")

    df = raw.drop(columns=list(DROPPED_COLUMNS)).rename(columns=RENAME)
    log["dropped_columns"] = DROPPED_COLUMNS

    # Duplicate-record handling
    n_dup = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    log["exact_duplicates_removed"] = n_dup

    # Categorical standardisation
    text_cols = [c for c in df.columns if df[c].dtype == object]
    for c in text_cols:
        df[c] = _normalise_text(df[c])

    unmapped = set(df["order_country"].unique()) - set(COUNTRY_ES_TO_EN) - COUNTRY_SAME_IN_EN
    if unmapped:
        raise ValueError(f"Unmapped order_country values: {sorted(unmapped)}")
    df["order_country"] = df["order_country"].replace(COUNTRY_ES_TO_EN)

    unmapped = set(df["store_country"].unique()) - set(STORE_COUNTRY_TO_EN)
    if unmapped:
        raise ValueError(f"Unmapped store_country values: {sorted(unmapped)}")
    df["store_country"] = df["store_country"].replace(STORE_COUNTRY_TO_EN)
    log["categorical_standardisation"] = (
        "strip + collapse whitespace on all text columns; order_country Spanish->English "
        f"({len(COUNTRY_ES_TO_EN)} names translated); store_country 'EE. UU.'->'United States'"
    )

    # Missing-value treatment: categorical -> "Unknown"; numeric kept as NaN
    # (rendered as "data not available" at textualisation time).
    missing_counts = {c: int(n) for c, n in df.isna().sum().items() if n}
    for c in text_cols:
        df[c] = df[c].fillna("Unknown")
    log["missing_values_before_treatment"] = missing_counts

    # Date conversion
    for c in ["order_date", "shipping_date"]:
        df[c] = pd.to_datetime(df[c], format=date_format)

    # Numerical-data validation / format fixes (float32 artefacts in the raw CSV,
    # e.g. 314.6400146 -> 314.64)
    for c in MONEY_COLUMNS + RATIO_COLUMNS:
        df[c] = pd.to_numeric(df[c], errors="raise").round(2)
    for c in INT_COLUMNS:
        df[c] = pd.to_numeric(df[c], errors="raise").astype("int64")
    log["numeric_rounding"] = "money and ratio columns rounded to 2 dp"

    # Derived fields
    df["shipping_delay_days"] = df["days_shipping_real"] - df["days_shipping_scheduled"]
    df["order_year"] = df["order_date"].dt.year.astype("int64")
    df["order_quarter"] = df["order_date"].dt.to_period("Q").astype(str).str.replace("Q", "-Q")
    df["order_month"] = df["order_date"].dt.strftime("%Y-%m")

    validate(df)
    log["clean_rows"] = len(df)
    log["clean_columns"] = list(df.columns)
    return df, log


def validate(df: pd.DataFrame) -> None:
    """Integrity assertions; raises AssertionError on any violation."""
    late = df["delivery_status"].eq("Late delivery").astype(int)
    assert (late == df["late_delivery_risk"]).all(), "late_delivery_risk != (status == Late delivery)"

    gross = df["order_item_product_price"] * df["order_item_quantity"]
    assert np.allclose(df["sales"], gross, atol=0.03), "sales != price * quantity"

    net = df["sales"] - df["order_item_discount"]
    assert np.allclose(df["order_item_total"], net, atol=0.03), "order_item_total != sales - discount"

    per_order = df.groupby("order_id")[ORDER_LEVEL_COLUMNS].nunique()
    bad = per_order.columns[(per_order > 1).any()].tolist()
    assert not bad, f"order-level fields vary within an order: {bad}"

    required = ORDER_LEVEL_COLUMNS + MONEY_COLUMNS + RATIO_COLUMNS + ["order_id", "product_name"]
    assert not df[required].isna().any().any(), "nulls in required columns"
