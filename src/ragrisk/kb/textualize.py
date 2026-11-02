"""Order-level documents: one natural-language document per sampled order."""
from __future__ import annotations

from typing import Any

import pandas as pd

from . import fmt


def order_facts(rows: pd.DataFrame) -> dict[str, Any]:
    """All numbers that appear in an order document, computed from its item rows."""
    first = rows.iloc[0]
    items = [
        {
            "product_name": r.product_name,
            "category_name": r.category_name,
            "department_name": r.department_name,
            "quantity": int(r.order_item_quantity),
            "price": float(r.order_item_product_price),
            "discount": float(r.order_item_discount),
            "discount_rate": float(r.order_item_discount_rate),
            "sales": float(r.sales),
            "net_sales": float(r.order_item_total),
            "profit": float(r.order_item_profit),
            "profit_ratio": float(r.order_item_profit_ratio),
        }
        for r in rows.itertuples()
    ]
    return {
        "order_id": int(first.order_id),
        "order_date": first.order_date,
        "shipping_date": first.shipping_date,
        "n_items": len(items),
        "total_quantity": int(rows["order_item_quantity"].sum()),
        "total_sales": round(float(rows["sales"].sum()), 2),
        "total_discount": round(float(rows["order_item_discount"].sum()), 2),
        "total_net_sales": round(float(rows["order_item_total"].sum()), 2),
        "total_profit": round(float(rows["order_item_profit"].sum()), 2),
        "days_real": int(first.days_shipping_real),
        "days_scheduled": int(first.days_shipping_scheduled),
        "delay_days": int(first.shipping_delay_days),
        "late_delivery_risk": int(first.late_delivery_risk),
        "items": items,
        "categorical": {
            "payment_type": first.payment_type,
            "customer_segment": first.customer_segment,
            "order_status": first.order_status,
            "shipping_mode": first.shipping_mode,
            "delivery_status": first.delivery_status,
            "order_city": first.order_city,
            "order_state": first.order_state,
            "order_country": first.order_country,
            "order_region": first.order_region,
            "market": first.market,
        },
    }


def _timing_sentence(f: dict[str, Any]) -> str:
    d = f["delay_days"]
    if d > 0:
        rel = f"{d} day{'s' if d != 1 else ''} later than scheduled"
    elif d < 0:
        rel = f"{-d} day{'s' if d != -1 else ''} earlier than scheduled"
    else:
        rel = "exactly as scheduled"
    return (
        f"Scheduled shipping time was {f['days_scheduled']} days and actual shipping time was "
        f"{f['days_real']} days, {rel}."
    )


def render_order(f: dict[str, Any]) -> str:
    c = f["categorical"]
    oid = f["order_id"]
    item_txt = "; ".join(
        f"{it['quantity']} x {it['product_name']} ({it['category_name']} category, "
        f"{it['department_name']} department) at a unit price of {fmt.money(it['price'])} "
        f"with a {it['discount_rate'] * 100:.0f}% discount of {fmt.money(it['discount'])}, "
        f"net sales {fmt.money(it['net_sales'])} and profit {fmt.money(it['profit'])}"
        for it in f["items"]
    )
    n = f["n_items"]
    parts = [
        f"[ORD-{oid}] Order-level record: order {oid}.",
        f"Order {oid} was placed on {fmt.date(f['order_date'])} by a {c['customer_segment']} "
        f"segment customer and paid by {c['payment_type']}. Order status: {c['order_status']}.",
        f"It contained {n} item{'s' if n != 1 else ''}: {item_txt}.",
    ]
    if n > 1:
        parts.append(
            f"Order totals: gross sales {fmt.money(f['total_sales'])}, discounts "
            f"{fmt.money(f['total_discount'])}, net sales {fmt.money(f['total_net_sales'])} "
            f"and profit {fmt.money(f['total_profit'])}."
        )
    parts += [
        f"The order was shipped on {fmt.date(f['shipping_date'])} by {c['shipping_mode']} to "
        f"{c['order_city']}, {c['order_state']}, {c['order_country']} ({c['order_region']} "
        f"region, {c['market']} market).",
        _timing_sentence(f),
        f"Delivery status: {c['delivery_status']} (late-delivery risk flag "
        f"{f['late_delivery_risk']}).",
    ]
    return " ".join(parts)


def build_order_docs(orders: pd.DataFrame) -> list[dict[str, Any]]:
    docs = []
    for oid, rows in orders.sort_values(["order_id", "product_name"]).groupby("order_id", sort=True):
        f = order_facts(rows)
        c = f["categorical"]
        docs.append({
            "doc_id": f"ORD-{oid}",
            "doc_type": "order",
            "text": render_order(f),
            "metadata": {
                "doc_id": f"ORD-{oid}",
                "doc_type": "order",
                "evidence_level": "order",
                "order_id": int(oid),
                "category": "; ".join(sorted({it["category_name"] for it in f["items"]})),
                "market": c["market"],
                "region": c["order_region"],
                "delivery_status": c["delivery_status"],
                "shipping_mode": c["shipping_mode"],
                "risk_level": "late" if f["late_delivery_risk"] else "not_late",
                "date_from": f["order_date"].strftime("%Y-%m-%d"),
                "date_to": f["shipping_date"].strftime("%Y-%m-%d"),
                "n_records": f["n_items"],
            },
        })
    return docs
