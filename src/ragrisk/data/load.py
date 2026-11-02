"""Raw DataCo loading: latin-1 decode, header strip, snake_case rename."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

# Raw header (stripped) -> project column name. Columns not listed here are
# dropped in clean.py with a documented reason.
RENAME = {
    "Type": "payment_type",
    "Days for shipping (real)": "days_shipping_real",
    "Days for shipment (scheduled)": "days_shipping_scheduled",
    "Delivery Status": "delivery_status",
    "Late_delivery_risk": "late_delivery_risk",
    "Category Name": "category_name",
    "Department Name": "department_name",
    "Product Name": "product_name",
    "Customer Segment": "customer_segment",
    # Per DescriptionDataCoSupplyChain.csv these are the *store* location,
    # not the customer's delivery address, so they are renamed accordingly.
    "Customer City": "store_city",
    "Customer State": "store_state",
    "Customer Country": "store_country",
    "Market": "market",
    "Order Region": "order_region",
    "Order Country": "order_country",
    "Order State": "order_state",
    "Order City": "order_city",
    "Order Id": "order_id",
    "order date (DateOrders)": "order_date",
    "shipping date (DateOrders)": "shipping_date",
    "Shipping Mode": "shipping_mode",
    "Order Status": "order_status",
    "Order Item Product Price": "order_item_product_price",
    "Order Item Quantity": "order_item_quantity",
    "Order Item Discount": "order_item_discount",
    "Order Item Discount Rate": "order_item_discount_rate",
    "Sales": "sales",
    "Order Item Total": "order_item_total",
    # Varies between items of the same order, so it is item-level profit
    # despite the raw name.
    "Order Profit Per Order": "order_item_profit",
    "Order Item Profit Ratio": "order_item_profit_ratio",
}


def load_raw(path: Path | str, encoding: str = "latin-1") -> pd.DataFrame:
    df = pd.read_csv(path, encoding=encoding)
    df.columns = [c.strip() for c in df.columns]
    return df
