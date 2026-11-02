import pandas as pd
import pytest

from ragrisk.data.sample import allocate, sample_orders


def test_allocate_proportional_with_minimum_one():
    counts = pd.Series({"a": 900, "b": 90, "c": 10})
    alloc = allocate(counts, 10)
    assert alloc.sum() == 10
    assert (alloc >= 1).all()
    assert alloc["a"] > alloc["b"] >= alloc["c"]


def test_allocate_rejects_too_few():
    with pytest.raises(ValueError):
        allocate(pd.Series({"a": 1, "b": 1, "c": 1}), 2)


def test_sample_orders_is_deterministic_and_whole_orders():
    df = pd.DataFrame({
        "order_id": [1, 1, 2, 3, 4, 5, 6, 6],
        "s": ["x", "x", "x", "y", "y", "y", "x", "x"],
    })
    a = sample_orders(df, 4, ["s"], seed=7)
    b = sample_orders(df, 4, ["s"], seed=7)
    assert a == b
    assert len(set(a)) == 4
    assert set(a) <= {1, 2, 3, 4, 5, 6}
