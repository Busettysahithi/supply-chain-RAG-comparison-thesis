"""Fact sheets for golden-set authoring, computed with pandas from the golden sources.

A fact sheet holds the exact facts one question is about, split into
`context` facts (may appear in the question, e.g. an order ID or a filter) and
`answer` facts (must appear in the reference answer, never in the question).

Each fact carries a clean *value* (what Gemini sees and must copy) and an
evidence *snippet* (the exact text as printed in the KB document). The build
asserts every snippet occurs literally in an evidence document, so every
reference answer is derivable from the knowledge base.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Callable

import numpy as np

from ragrisk.kb import fmt
from ragrisk.kb.summaries import MARKETS, MODES, SEGMENTS, STATUSES, Group, doc_id, group_facts, summary_groups
from ragrisk.kb.textualize import order_facts

Fact = tuple[str, str]          # (label, value)
Triple = tuple[str, str, str]   # (label, value, evidence snippet as printed in the KB)


def T(label: str, value: str, snippet: str | None = None) -> Triple:
    return (label, value, value if snippet is None else snippet)


@dataclass
class FactSheet:
    qtype: str
    subtype: str
    evidence_doc_ids: list[str]
    context: list[Fact]
    answer: list[Fact]
    guidance: str
    pandas_query: str
    snippets: list[str] = field(default_factory=list)
    answerable: bool = True
    unanswerable_kind: str | None = None
    absent_terms: list[str] = field(default_factory=list)
    split: str = ""
    qid: str = ""

    def sheet_hash(self) -> str:
        d = asdict(self)
        d.pop("qid"), d.pop("split")
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]


def _facts(triples: list[Triple]) -> list[Fact]:
    return [(lab, val) for lab, val, _ in triples]


def _snips(triples: list[Triple]) -> list[str]:
    return [s for _, _, s in triples]


# ---------------------------------------------------------------- summary metrics
# Snippets mirror the sentence templates in kb/summaries.py exactly.

def _status_mix(f):
    sn, sr = f["status_n"], f["status_rate"]
    return [T(f"items with status {s}", f"{fmt.count(sn[s])} items ({fmt.pct(sr[s])})",
              f"{fmt.count(sn[s])} ({fmt.pct(sr[s])})") for s in STATUSES]


def _late_vs_overall(f):
    diff = round(f["late_rate"] * 100, 1) - round(f["overall_late_rate"] * 100, 1)
    return [
        T("late-delivery rate", fmt.pct(f["late_rate"])),
        T("difference from the dataset-wide rate",
          f"{abs(diff):.1f} percentage points {'higher' if diff >= 0 else 'lower'}"),
        T("dataset-wide late-delivery rate", fmt.pct(f["overall_late_rate"])),
    ]


def _shipping_time(f):
    return [
        T("average scheduled shipping time", f"{fmt.days(f['sched_mean'])} days"),
        T("average actual shipping time", f"{fmt.days(f['real_mean'])} days"),
        T("average difference, actual minus scheduled", f"{fmt.signed_days(f['delay_mean'])} days"),
    ]


def _financials(f):
    return [
        T("net sales", fmt.money(f["net_sales"])),
        T("total profit", fmt.money(f["profit"])),
        T("profit margin of net sales", fmt.pct(f["margin"])),
    ]


def _sales_detail(f):
    return [
        T("gross sales", fmt.money(f["gross_sales"])),
        T("discounts", fmt.money(f["discount"])),
        T("net sales", fmt.money(f["net_sales"])),
    ]


def _mode_rates(f):
    return [T(f"late-delivery rate for {m}", fmt.pct(f["mode_late_rate"][m]),
              f"{fmt.pct(f['mode_late_rate'][m])} for {m}") for m in MODES if m in f["mode_late_rate"]]


def _mode_shares(f):
    return [T(f"share of items shipped by {m}", fmt.pct(f["mode_share"][m]),
              f"{fmt.pct(f['mode_share'][m])} {m}") for m in MODES if m in f["mode_share"]]


def _market_rates(f):
    return [T(f"late-delivery rate for {m}", fmt.pct(f["market_late_rate"][m]),
              f"{fmt.pct(f['market_late_rate'][m])} for {m}") for m in MARKETS if m in f["market_late_rate"]]


def _loss(f):
    return [T("items sold at a loss", f"{fmt.count(f['loss_n'])} items ({fmt.pct(f['loss_rate'])})")]


def _profit_late_vs_not(f):
    if f["profit_late_mean"] is None or f["profit_notlate_mean"] is None:
        return []
    return [
        T("average profit per item for late deliveries", fmt.money(f["profit_late_mean"])),
        T("average profit per item for deliveries that were not late", fmt.money(f["profit_notlate_mean"])),
    ]


def _profit_per_item_vs_overall(f):
    return [
        T("average profit per item", fmt.money(f["profit_per_item"])),
        T("average profit per item across the whole dataset", fmt.money(f["overall_profit_per_item"])),
    ]


def _top_categories(f):
    return [T(f"most frequent product category #{i + 1}", f"{k} ({fmt.count(v)} items)")
            for i, (k, v) in enumerate(f["top_categories"].items())]


def _top_products(f):
    return [T(f"most frequent product #{i + 1}", f"{k} ({fmt.count(v)} items)")
            for i, (k, v) in enumerate(f["top_products"].items())]


def _volume(f):
    return [
        T("number of order items", fmt.count(f["n_items"])),
        T("number of orders", fmt.count(f["n_orders"])),
        T("share of all order items", fmt.pct(f["share_of_items"])),
    ]


def _segment_mix(f):
    return [T(f"share of items from the {s} segment", fmt.pct(f["segment_share"][s]),
              f"{fmt.pct(f['segment_share'][s])} {s}") for s in SEGMENTS if s in f["segment_share"]]


METRICS: dict[str, tuple[Callable, str]] = {
    "late_vs_overall": (_late_vs_overall, "late-delivery rate compared with the dataset-wide rate"),
    "status_mix": (_status_mix, "breakdown of delivery statuses (late, advance, on time, cancelled)"),
    "shipping_time": (_shipping_time, "average scheduled vs actual shipping time"),
    "financials": (_financials, "net sales, total profit and profit margin"),
    "sales_detail": (_sales_detail, "gross sales, discounts and net sales"),
    "mode_rates": (_mode_rates, "late-delivery rate by shipping mode"),
    "mode_shares": (_mode_shares, "share of items by shipping mode"),
    "market_rates": (_market_rates, "late-delivery rate by market"),
    "loss": (_loss, "number and share of items sold at a loss"),
    "profit_late_vs_not": (_profit_late_vs_not, "average profit per item for late vs not-late deliveries"),
    "profit_vs_overall": (_profit_per_item_vs_overall, "average profit per item vs the dataset average"),
    "top_categories": (_top_categories, "most frequent product categories"),
    "top_products": (_top_products, "most frequent products"),
    "volume": (_volume, "number of order items and orders and their share of all items"),
    "segment_mix": (_segment_mix, "customer segment mix"),
}


# ---------------------------------------------------------------- shared context

class Ctx:
    """Shared state: docs, golden sources and per-group facts."""

    def __init__(self, docs, full, orders, kb_cfg, seed):
        self.docs = {d["doc_id"]: d for d in docs}
        self.kb_text_lower = " ".join(d["text"] for d in docs).lower()
        self.full, self.orders = full, orders
        self.rng = np.random.default_rng(seed)
        self.groups: dict[str, Group] = {
            doc_id(g): g for g in summary_groups(full, kb_cfg["top_regions"], kb_cfg["top_categories"])
        }
        self._gf: dict[str, dict] = {}
        self.order_ids = sorted(int(x) for x in orders["order_id"].unique())

    def gfacts(self, did: str) -> dict:
        if did not in self._gf:
            g = self.groups[did]
            self._gf[did] = group_facts(self.full[self.full[g.column] == g.value], self.full)
        return self._gf[did]

    def ofacts(self, oid: int) -> dict:
        return order_facts(self.orders[self.orders["order_id"] == oid].sort_values("product_name"))

    def metric(self, did: str, name: str) -> list[Triple]:
        """Metric triples for a summary doc, or [] if the doc does not print all of them."""
        triples = METRICS[name][0](self.gfacts(did))
        text = self.docs[did]["text"]
        if not triples or any(s not in text for _, _, s in triples):
            return []
        return triples

    def shuffled(self, items: list) -> list:
        idx = self.rng.permutation(len(items))
        return [items[i] for i in idx]

    def summary_ids(self, *types: str) -> list[str]:
        return [d for d, g in self.groups.items() if g.doc_type in types]


def _label(g: Group) -> str:
    return g.title.split(": ", 1)[1]


def _subject(g: Group) -> list[Fact]:
    kind = {"shipping_mode": "shipping mode", "customer_segment": "customer segment",
            "market": "market", "region": "order region", "profitability": "delivery status",
            "temporal": "order year", "department": "department", "category": "product category"}[g.doc_type]
    return [(kind, _label(g))]


def _query(g: Group, metric: str) -> str:
    return f"full[full[{g.column!r}] == {g.value!r}] -> {metric}"


def _sheet(qtype, subtype, evidence, context, triples, guidance, query, **kw) -> FactSheet:
    return FactSheet(qtype, subtype, evidence, context, _facts(triples), guidance, query,
                     snippets=_snips(triples), **kw)


# ---------------------------------------------------------------- order facets

def _days(n: int) -> str:
    return f"{n} day" if n == 1 else f"{n} days"


def _order_facets(f: dict) -> dict[str, list[Triple]]:
    c = f["categorical"]
    single = f["n_items"] == 1
    it = f["items"][0]
    if single:
        money = [T("net sales", fmt.money(it["net_sales"]), f"net sales {fmt.money(it['net_sales'])}"),
                 T("profit", fmt.money(it["profit"]), f"profit {fmt.money(it['profit'])}")]
    else:
        money = [T("order net sales (all items)", fmt.money(f["total_net_sales"]),
                   f"net sales {fmt.money(f['total_net_sales'])}"),
                 T("order profit (all items)", fmt.money(f["total_profit"]),
                   f"profit {fmt.money(f['total_profit'])}")]
    return {
        "shipping": [
            T("shipping mode", c["shipping_mode"], f"by {c['shipping_mode']}"),
            T("scheduled shipping time", _days(f["days_scheduled"]),
              f"Scheduled shipping time was {f['days_scheduled']} days"),
            T("actual shipping time", _days(f["days_real"]), f"actual shipping time was {f['days_real']} days"),
            T("delivery status", c["delivery_status"], f"Delivery status: {c['delivery_status']}"),
        ],
        "financial": money,
        "destination": [
            T("destination", f"{c['order_city']}, {c['order_state']}, {c['order_country']}"),
            T("region", c["order_region"], f"{c['order_region']} region"),
            T("market", c["market"], f"{c['market']} market"),
        ],
        "products": [T(f"item {i + 1}", f"{x['quantity']} x {x['product_name']} ({x['category_name']} category)",
                       f"{x['quantity']} x {x['product_name']} ({x['category_name']} category")
                     for i, x in enumerate(f["items"])],
        "discount": [T("discount rate", f"{it['discount_rate'] * 100:.0f}%",
                       f"{it['discount_rate'] * 100:.0f}% discount"),
                     T("discount amount", fmt.money(it["discount"]), f"discount of {fmt.money(it['discount'])}")]
        if single else [],
        "dates": [T("order date", fmt.date(f["order_date"]), f"placed on {fmt.date(f['order_date'])}"),
                  T("shipping date", fmt.date(f["shipping_date"]), f"shipped on {fmt.date(f['shipping_date'])}")],
        "status": [T("order status", c["order_status"], f"Order status: {c['order_status']}"),
                   T("payment type", c["payment_type"], f"paid by {c['payment_type']}"),
                   T("customer segment", c["customer_segment"], f"{c['customer_segment']} segment")],
    }


FACET_GUIDANCE = {
    "shipping": "how the order was shipped and whether it was delivered late",
    "financial": "the order's net sales and profit",
    "destination": "where the order was delivered",
    "products": "which products the order contained",
    "discount": "the discount applied to the order",
    "dates": "when the order was placed and shipped",
    "status": "the order status, payment type and customer segment",
}


# ---------------------------------------------------------------- generators per type

def gen_direct_factual(ctx: Ctx, n: int) -> list[FactSheet]:
    facets = list(FACET_GUIDANCE)
    out = []
    for i, oid in enumerate(ctx.shuffled(ctx.order_ids)):
        fac = _order_facets(ctx.ofacts(oid))
        options = [fa for fa in facets if fac[fa]]
        facet = options[i % len(options)]
        out.append(_sheet(
            "direct_factual", facet, [f"ORD-{oid}"], [("order ID", str(oid))], fac[facet],
            f"Ask about {FACET_GUIDANCE[facet]} for order {oid}. The question must name order {oid}.",
            f"orders[orders.order_id == {oid}] -> {facet}"))
        if len(out) == n:
            break
    return out


def gen_multi_condition(ctx: Ctx, n_order: int, n_summary: int) -> list[FactSheet]:
    o = ctx.orders.drop_duplicates("order_id").copy()
    o["order_year"] = o["order_date"].dt.year
    combos = [("shipping_mode", "order_country"), ("customer_segment", "market", "order_year"),
              ("delivery_status", "shipping_mode", "market"), ("payment_type", "order_region")]
    labels = {"shipping_mode": "shipping mode", "order_country": "destination country",
              "customer_segment": "customer segment", "market": "market", "order_year": "order year",
              "delivery_status": "delivery status", "payment_type": "payment type",
              "order_region": "destination region"}
    cands = []
    for cols in combos:
        for key, grp in o.groupby(list(cols)):
            if len(grp) == 1:
                cands.append((cols, key if isinstance(key, tuple) else (key,), int(grp["order_id"].iloc[0])))
    asks = ["financial", "shipping", "products", "dates"]
    out, used = [], set()
    for cols, key, oid in ctx.shuffled(cands):
        if oid in used:
            continue
        used.add(oid)
        ask = asks[len(out) % len(asks)]
        cond = [(labels[c], str(v)) for c, v in zip(cols, key)]
        cond_vals = {v for _, v in cond}
        triples = [t for t in _order_facets(ctx.ofacts(oid))[ask] if t[1] not in cond_vals]
        cond_txt = " and ".join(f"{lab} = {v}" for lab, v in cond)
        out.append(_sheet(
            "multi_condition", f"order:{'+'.join(cols)}", [f"ORD-{oid}"], cond, triples,
            f"Exactly one order in the order records matches ALL of these conditions: {cond_txt}. "
            f"Ask about {FACET_GUIDANCE[ask]} for the order matching these conditions. Do NOT mention "
            f"the order ID; identify the order only through the conditions. Start the question with "
            f"'In the order records,'.",
            f"orders[{' & '.join(f'({c} == {v!r})' for c, v in zip(cols, key))}] -> {ask}"))
        if len(out) == n_order:
            break

    cross = []
    for did in ctx.summary_ids("shipping_mode"):
        cross += [(did, t, "market") for t in ctx.metric(did, "market_rates")]
    for did in ctx.summary_ids("customer_segment", "market", "region", "department", "category", "temporal"):
        cross += [(did, t, "shipping mode") for t in ctx.metric(did, "mode_rates")]
    for did, (lab, val, snip), dim in ctx.shuffled(cross)[:n_summary]:
        g = ctx.groups[did]
        sub = lab.split(" for ", 1)[1]
        out.append(_sheet(
            "multi_condition", f"summary:{g.doc_type}x{dim}", [did], _subject(g) + [(dim, sub)],
            [T("late-delivery rate", val, snip)],
            f"Ask for the late-delivery rate of items that satisfy BOTH conditions "
            f"({_subject(g)[0][0]} = {_label(g)} and {dim} = {sub}).",
            _query(g, f"late rate where {dim} == {sub!r}")))
    return out


def gen_comparative(ctx: Ctx, n: int) -> list[FactSheet]:
    metrics = ["late_vs_overall", "financials", "shipping_time", "loss", "volume"]
    cands = []
    for t in ["shipping_mode", "customer_segment", "market", "region", "department", "category", "temporal"]:
        ids = ctx.summary_ids(t)
        cands += [(ids[a], ids[b]) for a in range(len(ids)) for b in range(a + 1, len(ids))]
    out = []
    for a, b in ctx.shuffled(cands):
        metric = metrics[len(out) % len(metrics)]
        ta, tb = ctx.metric(a, metric), ctx.metric(b, metric)
        if not ta or not tb:
            continue
        if metric == "late_vs_overall":  # compare the two rates only
            ta, tb = ta[:1], tb[:1]
        ga, gb = ctx.groups[a], ctx.groups[b]
        triples = [(f"{_label(ga)}: {l}", v, s) for l, v, s in ta] + [(f"{_label(gb)}: {l}", v, s) for l, v, s in tb]
        out.append(_sheet(
            "comparative", f"{ga.doc_type}:{metric}", [a, b], _subject(ga) + _subject(gb), triples,
            f"Ask a question comparing {_label(ga)} and {_label(gb)} on {METRICS[metric][1]}. "
            f"The answer must state both values and say which is higher or lower in words; "
            f"do not compute a difference.",
            f"{_query(ga, metric)} vs {_query(gb, metric)}"))
        if len(out) == n:
            break
    return out


def _single_doc(ctx: Ctx, qtype: str, doc_types: tuple, metrics: list[str], n: int) -> list[FactSheet]:
    cands = ctx.shuffled([(d, m) for d in ctx.summary_ids(*doc_types) for m in metrics if ctx.metric(d, m)])
    n_docs = len(ctx.summary_ids(*doc_types))
    out, used_docs, used = [], set(), set()
    for allow_reuse in (False, True):  # spread over documents before reusing one
        for did, m in cands:
            if (did, m) in used or (not allow_reuse and did in used_docs and len(used_docs) < n_docs):
                continue
            g = ctx.groups[did]
            out.append(_sheet(qtype, f"{g.doc_type}:{m}", [did], _subject(g), ctx.metric(did, m),
                              f"Ask about the {METRICS[m][1]} for {_label(g)}.", _query(g, m)))
            used.add((did, m))
            used_docs.add(did)
            if len(out) == n:
                return out
    return out


def gen_category_level(ctx, n):
    return _single_doc(ctx, "category_level", ("category", "department"),
                       ["late_vs_overall", "financials", "shipping_time", "mode_rates", "top_products",
                        "top_categories", "loss", "status_mix"], n)


def gen_geographic(ctx, n):
    return _single_doc(ctx, "geographic", ("market", "region"),
                       ["late_vs_overall", "financials", "shipping_time", "mode_rates", "status_mix",
                        "top_categories", "loss"], n)


def gen_profit_related(ctx: Ctx, n_summary: int, n_order: int) -> list[FactSheet]:
    out = _single_doc(ctx, "profit_related", ("profitability",),
                      ["financials", "profit_vs_overall", "loss", "sales_detail", "mode_shares"], min(n_summary, 8))
    out += _single_doc(ctx, "profit_related", ("customer_segment", "market", "shipping_mode", "category"),
                       ["profit_late_vs_not"], n_summary - len(out))
    loss_orders = [oid for oid in ctx.order_ids if ctx.ofacts(oid)["total_profit"] < 0]
    other = [oid for oid in ctx.order_ids if oid not in loss_orders]
    for oid in (ctx.shuffled(loss_orders) + ctx.shuffled(other))[:n_order]:
        out.append(_sheet(
            "profit_related", "order:profit", [f"ORD-{oid}"], [("order ID", str(oid))],
            _order_facets(ctx.ofacts(oid))["financial"],
            f"Ask whether order {oid} was profitable and what its net sales and profit were. "
            f"The question must name order {oid}.",
            f"orders[orders.order_id == {oid}] -> profit"))
    return out


def gen_risk_explanation(ctx: Ctx, n: int) -> list[FactSheet]:
    ids = ctx.shuffled(ctx.summary_ids("customer_segment", "market", "region", "department", "category",
                                      "temporal", "shipping_mode"))
    out = []
    for did in ids:
        g = ctx.groups[did]
        breakdown = "market_rates" if g.doc_type == "shipping_mode" else "mode_rates"
        parts = [ctx.metric(did, "late_vs_overall"), ctx.metric(did, "shipping_time"), ctx.metric(did, breakdown)]
        if not all(parts):
            continue
        out.append(_sheet(
            "risk_explanation", g.doc_type, [did], _subject(g), [t for p in parts for t in p],
            f"Ask which observed patterns in the data are associated with late-delivery risk for "
            f"{_label(g)} (a 'what patterns / what explains' style question). The answer must describe "
            f"patterns only (e.g. 'is associated with', 'was observed') and must not claim causation.",
            _query(g, f"late_vs_overall + shipping_time + {breakdown}")))
        if len(out) == n:
            break
    return out


def gen_trend(ctx: Ctx, n: int) -> list[FactSheet]:
    years = sorted(ctx.summary_ids("temporal"))  # YEAR-2015 .. YEAR-2018
    sets = [years[:3], years[1:3], years[2:4], [years[0], years[2]], years[:2], years]
    metrics = ["late_vs_overall", "financials", "shipping_time", "loss", "status_mix", "volume"]
    out = []
    for yrs, m in ctx.shuffled([(tuple(s), m) for s in sets for m in metrics]):
        triples: list[Triple] = []
        for did in yrs:
            mt = ctx.metric(did, m)
            if not mt:
                triples = []
                break
            if m == "late_vs_overall":
                mt = mt[:1]
            triples += [(f"{ctx.groups[did].value}: {l}", v, s) for l, v, s in mt]
        if not triples:
            continue
        labels = [str(ctx.groups[d].value) for d in yrs]
        context = [("years", ", ".join(labels))]
        guidance = f"Ask how the {METRICS[m][1]} changed across the years {', '.join(labels)}."
        if "YEAR-2018" in yrs:
            context.append(("note", "2018 covers January 2018 only"))
            guidance += " Mention that 2018 covers January only."
        out.append(_sheet("trend", f"{len(yrs)}y:{m}", list(yrs), context, triples,
                          guidance + " Describe the direction of change in words; do not compute differences.",
                          f"full.groupby('order_year') -> {m} for {labels}"))
        if len(out) == n:
            break
    return out


ABSENT_ATTRIBUTES = [
    ("the weather conditions on the delivery date", ["weather", "rain", "snow", "storm"]),
    ("the name of the carrier or courier company", ["carrier", "courier", "fedex", "dhl"]),
    ("the customer satisfaction rating or review score", ["rating", "review", "satisfaction"]),
    ("the warehouse stock level before shipment", ["stock", "inventory", "warehouse"]),
    ("the fuel cost of the shipment", ["fuel"]),
    ("the reason the item was returned", ["returned", "return reason"]),
    ("the name of the delivery driver", ["driver"]),
    ("the package weight", ["weight", "kg"]),
    ("the CO2 emissions of the delivery", ["emission", "co2", "carbon"]),
    ("the customer's age", ["age"]),
    ("the shipping insurance cost", ["insurance"]),
    ("the supplier lead time", ["supplier", "lead time"]),
    ("the parcel tracking number", ["tracking"]),
    ("the number of delivery attempts", ["attempt"]),
]


def _absent(ctx: Ctx, term: str) -> bool:
    return re.search(rf"\b{re.escape(term.lower())}\b", ctx.kb_text_lower) is None


def gen_unanswerable(ctx: Ctx, n_attr: int, n_entity: int) -> list[FactSheet]:
    out = []
    # (a) absent attribute about an entity that IS in the KB
    attrs = [(a, kw) for a, kw in ABSENT_ATTRIBUTES if all(_absent(ctx, k) for k in kw)]
    subjects = ctx.shuffled(
        [("order", str(o)) for o in ctx.order_ids]
        + [(ctx.groups[d].doc_type, _label(ctx.groups[d]))
           for d in ctx.summary_ids("shipping_mode", "market", "region", "category")])
    for i, (attr, kw) in enumerate(ctx.shuffled(attrs)[:n_attr]):
        kind, name = subjects[i]
        subj = f"order {name}" if kind == "order" else f"the {name} {kind.replace('_', ' ')}"
        out.append(FactSheet(
            "unanswerable", "absent_attribute", [], [("subject", subj), ("requested information", attr)], [],
            f"Ask for {attr} for {subj}. The DataCo data does not record this information.",
            "n/a: attribute not present in DataCo", answerable=False, unanswerable_kind="absent_attribute",
            absent_terms=kw))

    # (b) absent entity / out of range: real DataCo entities that are NOT in the 100-doc KB
    ent: list[tuple[str, str, str]] = []
    kb_numbers = set(re.findall(r"\d+", ctx.kb_text_lower))
    absent_orders = sorted(int(x) for x in ctx.full["order_id"].unique() if str(int(x)) not in kb_numbers)
    ent += [("order", str(o), "the delivery status and shipping mode") for o in ctx.shuffled(absent_orders)[:4]]
    regions = sorted(r for r in ctx.full["order_region"].unique() if _absent(ctx, r))
    ent += [("region", r, "the late-delivery rate") for r in ctx.shuffled(regions)[:3]]
    cats = sorted(c for c in ctx.full["category_name"].unique() if _absent(ctx, c))
    ent += [("product category", c, "the total profit") for c in ctx.shuffled(cats)[:3]]
    countries = sorted(c for c in ctx.full["order_country"].unique() if _absent(ctx, c))
    ent += [("destination country", c, "the average actual shipping time") for c in ctx.shuffled(countries)[:2]]
    ent += [("year", y, "the net sales") for y in ["2019", "2014"] if _absent(ctx, y)]
    for kind, name, what in ent[:n_entity]:
        subj = f"order {name}" if kind == "order" else f"{kind} {name}"
        out.append(FactSheet(
            "unanswerable", f"absent_entity:{kind.replace(' ', '_')}", [],
            [("subject", subj), ("requested information", what)], [],
            f"Ask for {what} for {subj}. Name '{name}' exactly as written.",
            f"n/a: '{name}' absent from the knowledge base", answerable=False,
            unanswerable_kind="absent_entity", absent_terms=[name]))
    return out
