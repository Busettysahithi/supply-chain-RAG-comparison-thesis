"""Aggregate summary documents (~200 words each) computed on the FULL cleaned dataset.

Each summary is built from fixed-slot sentences filled by pandas; no LLM is
involved, so every number is exact. Core sentences are always present;
optional sentences are appended in priority order until the target length is
reached without exceeding the maximum.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from . import fmt

STATUSES = ["Late delivery", "Advance shipping", "Shipping on time", "Shipping canceled"]
MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SEGMENTS = ["Consumer", "Corporate", "Home Office"]
MARKETS = ["Africa", "Europe", "LATAM", "Pacific Asia", "USCA"]


@dataclass(frozen=True)
class Group:
    doc_type: str      # shipping_mode | customer_segment | market | region | profitability | temporal | department | category
    prefix: str        # doc-id prefix
    column: str        # column of the cleaned dataset the group filters on
    value: Any
    title: str         # e.g. "Shipping mode summary: First Class"
    scope: str         # e.g. "shipped by First Class"


def summary_groups(full: pd.DataFrame, top_regions: int, top_categories: int) -> list[Group]:
    g: list[Group] = []
    for m in MODES:
        g.append(Group("shipping_mode", "SHIP", "shipping_mode", m,
                       f"Shipping mode summary: {m}", f"shipped by {m}"))
    for s in SEGMENTS:
        g.append(Group("customer_segment", "SEG", "customer_segment", s,
                       f"Customer segment summary: {s}", f"placed by {s} segment customers"))
    for m in MARKETS:
        g.append(Group("market", "MKT", "market", m,
                       f"Market summary: {m}", f"delivered to the {m} market"))
    for r in full["order_region"].value_counts().head(top_regions).index:
        g.append(Group("region", "REG", "order_region", r,
                       f"Region summary: {r}", f"delivered to the {r} region"))
    for s in STATUSES:
        g.append(Group("profitability", "PROF", "delivery_status", s,
                       f"Profitability summary by delivery status: {s}",
                       f"with delivery status {s}"))
    for y in sorted(full["order_year"].unique()):
        g.append(Group("temporal", "YEAR", "order_year", int(y),
                       f"Yearly summary: {y}", f"ordered in {y}"))
    for d in sorted(full["department_name"].unique()):
        g.append(Group("department", "DEPT", "department_name", d,
                       f"Department summary: {d}", f"from the {d} department"))
    for c in full["category_name"].value_counts().head(top_categories).index:
        g.append(Group("category", "CAT", "category_name", c,
                       f"Product category summary: {c}", f"in the {c} category"))
    return g


def doc_id(g: Group) -> str:
    return f"{g.prefix}-{fmt.slug(str(g.value))}"


def group_facts(sub: pd.DataFrame, full: pd.DataFrame) -> dict[str, Any]:
    n = len(sub)
    status_n = sub["delivery_status"].value_counts().reindex(STATUSES, fill_value=0)
    late = sub["late_delivery_risk"] == 1
    net = float(sub["order_item_total"].sum())
    profit = float(sub["order_item_profit"].sum())
    return {
        "n_items": n,
        "n_orders": int(sub["order_id"].nunique()),
        "share_of_items": n / len(full),
        "date_min": sub["order_date"].min(),
        "date_max": sub["order_date"].max(),
        "status_n": status_n.astype(int).to_dict(),
        "status_rate": (status_n / n).to_dict(),
        "late_rate": float(late.mean()),
        "overall_late_rate": float(full["late_delivery_risk"].mean()),
        "sched_mean": float(sub["days_shipping_scheduled"].mean()),
        "real_mean": float(sub["days_shipping_real"].mean()),
        "delay_mean": float(sub["shipping_delay_days"].mean()),
        "gross_sales": float(sub["sales"].sum()),
        "discount": float(sub["order_item_discount"].sum()),
        "net_sales": net,
        "profit": profit,
        "margin": profit / net,
        "profit_per_item": profit / n,
        "overall_profit_per_item": float(full["order_item_profit"].mean()),
        "loss_n": int((sub["order_item_profit"] < 0).sum()),
        "loss_rate": float((sub["order_item_profit"] < 0).mean()),
        "profit_late_mean": float(sub.loc[late, "order_item_profit"].mean()) if late.any() else None,
        "profit_notlate_mean": float(sub.loc[~late, "order_item_profit"].mean()) if (~late).any() else None,
        "mode_late_rate": sub.groupby("shipping_mode")["late_delivery_risk"].mean().to_dict(),
        "mode_share": (sub["shipping_mode"].value_counts() / n).to_dict(),
        "market_late_rate": sub.groupby("market")["late_delivery_risk"].mean().to_dict(),
        "segment_share": (sub["customer_segment"].value_counts() / n).to_dict(),
        "top_categories": sub["category_name"].value_counts().head(3).to_dict(),
        "top_products": sub["product_name"].value_counts().head(3).to_dict(),
        "top_order_status": (sub["order_status"].value_counts() / n).head(3).to_dict(),
        "avg_discount_rate": float(sub["order_item_discount_rate"].mean()),
        "avg_quantity": float(sub["order_item_quantity"].mean()),
    }


# ---------- sentences ----------

def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _core(g: Group, f: dict[str, Any], did: str) -> list[str]:
    s = [
        f"[{did}] {g.title}.",
        f"This summary describes all {fmt.count(f['n_items'])} order items "
        f"({fmt.count(f['n_orders'])} orders) {g.scope} in the DataCo dataset, with order dates "
        f"from {fmt.date(f['date_min'])} to {fmt.date(f['date_max'])}, representing "
        f"{fmt.pct(f['share_of_items'])} of all order items.",
    ]
    if g.doc_type != "profitability":
        sn, sr = f["status_n"], f["status_rate"]
        s.append(
            f"Of these items, {fmt.count(sn['Late delivery'])} ({fmt.pct(sr['Late delivery'])}) were "
            f"delivered late, {fmt.count(sn['Advance shipping'])} ({fmt.pct(sr['Advance shipping'])}) "
            f"were shipped in advance, {fmt.count(sn['Shipping on time'])} "
            f"({fmt.pct(sr['Shipping on time'])}) were shipped on time and "
            f"{fmt.count(sn['Shipping canceled'])} ({fmt.pct(sr['Shipping canceled'])}) were cancelled."
        )
        # Difference of the *displayed* (1 dp) rates, so the sentence is arithmetically
        # consistent for a reader: 55.0% vs 54.8% -> 0.2 points.
        diff = round(f["late_rate"] * 100, 1) - round(f["overall_late_rate"] * 100, 1)
        direction = "higher" if diff >= 0 else "lower"
        s.append(
            f"The late-delivery rate of {fmt.pct(f['late_rate'])} is {abs(diff):.1f} percentage points "
            f"{direction} than the dataset-wide rate of {fmt.pct(f['overall_late_rate'])}."
        )
    s.append(
        f"Scheduled shipping time averaged {fmt.days(f['sched_mean'])} days and actual shipping time "
        f"averaged {fmt.days(f['real_mean'])} days, an average difference of "
        f"{fmt.signed_days(f['delay_mean'])} days."
    )
    if g.doc_type == "shipping_mode":
        rates = [f"{fmt.pct(f['market_late_rate'][m])} for {m}" for m in MARKETS if m in f["market_late_rate"]]
        s.append(f"By market, late-delivery rates were {_join(rates)}.")
    elif g.doc_type == "profitability":
        shares = [f"{fmt.pct(f['mode_share'][m])} {m}" for m in MODES if m in f["mode_share"]]
        s.append(f"By shipping mode, these items were {_join(shares)}.")
    else:
        rates = [f"{fmt.pct(f['mode_late_rate'][m])} for {m}" for m in MODES if m in f["mode_late_rate"]]
        s.append(f"By shipping mode, late-delivery rates were {_join(rates)}.")
    s.append(
        f"Gross sales totalled {fmt.money(f['gross_sales'])}, discounts {fmt.money(f['discount'])}, "
        f"net sales {fmt.money(f['net_sales'])} and total profit {fmt.money(f['profit'])}, a profit "
        f"margin of {fmt.pct(f['margin'])} of net sales."
    )
    return s


def _optional(g: Group, f: dict[str, Any]) -> list[str]:
    o: list[str] = []
    if g.doc_type == "profitability":
        o.append(
            f"Average profit per item was {fmt.money(f['profit_per_item'])}, compared with "
            f"{fmt.money(f['overall_profit_per_item'])} across the whole dataset."
        )
    elif f["profit_late_mean"] is not None and f["profit_notlate_mean"] is not None:
        o.append(
            f"Average profit per item was {fmt.money(f['profit_late_mean'])} for late deliveries and "
            f"{fmt.money(f['profit_notlate_mean'])} for deliveries that were not late."
        )
    o.append(f"{fmt.count(f['loss_n'])} items ({fmt.pct(f['loss_rate'])}) were sold at a loss.")
    if g.doc_type == "category":
        top = [f"{k} ({fmt.count(v)} items)" for k, v in f["top_products"].items()]
        o.append(f"The most frequent products were {_join(top)}.")
    else:
        top = [f"{k} ({fmt.count(v)} items)" for k, v in f["top_categories"].items()]
        o.append(f"The most frequent product categories were {_join(top)}.")
    if g.doc_type != "customer_segment":
        shares = [f"{fmt.pct(f['segment_share'][x])} {x}" for x in SEGMENTS if x in f["segment_share"]]
        o.append(f"By customer segment, items were {_join(shares)}.")
    st = [f"{k} ({fmt.pct(v)})" for k, v in f["top_order_status"].items()]
    o.append(f"The most common order statuses were {_join(st)}.")
    o.append(
        f"The average discount rate was {fmt.pct(f['avg_discount_rate'])} and the average quantity "
        f"per item was {f['avg_quantity']:.2f}."
    )
    if g.doc_type not in ("market", "region", "shipping_mode"):
        rates = [f"{fmt.pct(f['market_late_rate'][m])} for {m}" for m in MARKETS if m in f["market_late_rate"]]
        o.append(f"By market, late-delivery rates were {_join(rates)}.")
    return o


CLOSING = (
    "These figures describe observed patterns in the DataCo data and do not by themselves "
    "establish the cause of late deliveries."
)


def render_summary(g: Group, f: dict[str, Any], did: str, target: int, max_words: int) -> str:
    sentences = _core(g, f, did)
    words = sum(fmt.word_count(x) for x in sentences) + fmt.word_count(CLOSING)
    for opt in _optional(g, f):
        if words >= target:
            break
        w = fmt.word_count(opt)
        if words + w <= max_words:
            sentences.append(opt)
            words += w
    sentences.append(CLOSING)
    return " ".join(sentences)


def risk_level(late_rate: float, high_min: float, low_max: float) -> str:
    if late_rate >= high_min:
        return "high"
    return "low" if late_rate < low_max else "medium"


def build_summary_docs(full: pd.DataFrame, kb_cfg: dict[str, Any]) -> list[dict[str, Any]]:
    lo, hi = kb_cfg["summary_words_min"], kb_cfg["summary_words_max"]
    target = (lo + hi) // 2
    docs = []
    for g in summary_groups(full, kb_cfg["top_regions"], kb_cfg["top_categories"]):
        sub = full[full[g.column] == g.value]
        f = group_facts(sub, full)
        did = doc_id(g)
        text = render_summary(g, f, did, target, hi)
        wc = fmt.word_count(text)
        if not lo <= wc <= hi:
            raise ValueError(f"{did}: {wc} words, outside [{lo}, {hi}]")
        docs.append({
            "doc_id": did,
            "doc_type": g.doc_type,
            "text": text,
            "metadata": {
                "doc_id": did,
                "doc_type": g.doc_type,
                "evidence_level": "summary",
                "group_column": g.column,
                "group_value": str(g.value),
                "category": g.value if g.column == "category_name" else "",
                "market": g.value if g.column == "market" else "",
                "region": g.value if g.column == "order_region" else "",
                "delivery_status": g.value if g.column == "delivery_status" else "",
                "shipping_mode": g.value if g.column == "shipping_mode" else "",
                "risk_level": risk_level(f["late_rate"], kb_cfg["risk_high_min"], kb_cfg["risk_low_max"]),
                "date_from": f["date_min"].strftime("%Y-%m-%d"),
                "date_to": f["date_max"].strftime("%Y-%m-%d"),
                "n_records": f["n_items"],
                "word_count": wc,
            },
        })
    return docs
