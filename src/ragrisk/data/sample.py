"""Reproducible stratified sample of whole orders for the order-level documents."""
from __future__ import annotations

import numpy as np
import pandas as pd


def allocate(counts: pd.Series, n: int) -> pd.Series:
    """Proportional allocation with at least 1 per non-empty stratum
    (largest-remainder rounding). `counts` is indexed by stratum."""
    counts = counts[counts > 0]
    if n < len(counts):
        raise ValueError(f"n={n} is smaller than the number of strata ({len(counts)})")
    alloc = pd.Series(1, index=counts.index)
    remaining = n - len(counts)
    quota = counts / counts.sum() * remaining
    alloc += np.floor(quota).astype(int)
    leftover = n - alloc.sum()
    order = (quota - np.floor(quota)).sort_values(ascending=False).index
    alloc[order[:leftover]] += 1
    return alloc.clip(upper=counts)


def sample_orders(df: pd.DataFrame, n_orders: int, strata: list[str], seed: int) -> list[int]:
    """Return sorted order IDs: `n_orders` whole orders stratified on order-level fields."""
    orders = df.drop_duplicates("order_id")[["order_id", *strata]]
    counts = orders.groupby(strata).size()
    alloc = allocate(counts, n_orders)
    rng = np.random.default_rng(seed)
    chosen: list[int] = []
    for key, k in alloc.items():
        key = key if isinstance(key, tuple) else (key,)
        mask = np.logical_and.reduce([orders[c].eq(v) for c, v in zip(strata, key)])
        pool = np.sort(orders.loc[mask, "order_id"].to_numpy())
        chosen.extend(rng.choice(pool, size=int(k), replace=False).tolist())
    assert len(chosen) == n_orders
    return sorted(int(x) for x in chosen)
