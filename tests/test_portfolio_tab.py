"""How the portfolio section presents allocation and the ledger."""

from decimal import Decimal

import pytest

from frontend.data_sources import SampleSource
from frontend.portfolio_tab import (
    build_allocation_chart,
    build_transactions_list,
    format_weight,
)


def text(node):
    """The visible text in a component tree."""
    if isinstance(node, (list, tuple)):
        return "".join(text(child) for child in node)
    if isinstance(node, str):
        return node
    return text(getattr(node, "children", None) or "")


@pytest.mark.parametrize(
    "weight,label",
    [("0.4157", "41.6%"), ("0.0004", "<0.1%"), ("0.0005", "0.1%"), ("1", "100.0%")],
)
def test_format_weight(weight, label):
    assert format_weight(Decimal(weight)) == label


def _allocation(*rows, **summary):
    allocations = [{"symbol": s, "value": Decimal(1), "weight": Decimal(w)} for s, w in rows]
    return build_allocation_chart({"allocations": allocations, **summary})


def test_allocation_bars_are_ranked_and_labelled():
    chart = _allocation(("AAPL", "0.272"), ("MSFT", "0.416"), ("NVDA", "0.312"))
    rows = chart.children[0].children
    assert [text(row) for row in rows] == ["MSFT41.6%", "NVDA31.2%", "AAPL27.2%"]


def test_partial_allocation_says_what_it_covers():
    chart = _allocation(("AAPL", "1"), is_partial=True, priced_count=1, holding_count=2)
    assert "Priced holdings only (1 of 2)." in text(chart)


def test_ledger_names_sides_in_plain_words():
    ledger = text(build_transactions_list(SampleSource().transactions(), editable=False))
    assert "Bought" in ledger and "Sold" in ledger
    assert "BUY" not in ledger and "SELL" not in ledger
