"""The landing page's chart data: sample prices, periods and trades."""

import re
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

from app.blueprints import main
from app.links import REPO_URL
from app.services import sample_data
from app.services.landing_preview import (
    build_landing_chart,
    build_positions_preview,
    build_watchlist_preview,
)
from app.services.portfolio_services import summarize_transactions
from frontend.charts import filter_data_for_period, period_price_change

ROOT = Path(__file__).resolve().parent.parent
AAPL_TRADES = [t for t in sample_data.TRANSACTIONS if t.stock.symbol == "AAPL"]


def bars(*closes):
    """Bars 30 days apart."""
    start = date(2024, 1, 1)
    return [
        {"date": (start + timedelta(days=30 * i)).isoformat(), "close": close}
        for i, close in enumerate(closes)
    ]


def period(chart, label):
    return next(p for p in chart["periods"] if p["label"] == label)


@pytest.fixture(scope="module")
def sample_chart():
    return build_landing_chart(sample_data.history("AAPL"), AAPL_TRADES)


def test_sample_periods(sample_chart):
    periods = sample_chart["periods"]
    assert [p["label"] for p in periods] == ["6M", "1Y", "5Y", "10Y", "MAX"]
    assert [p["label"] for p in periods if p["active"]] == ["1Y"]
    assert [p["label"] for p in periods if p["disabled"]] == ["10Y"]
    assert period(sample_chart, "10Y")["title"] == "Sample history begins Jul 1, 2020"
    assert period(sample_chart, "1Y")["change"] == "▲ +$34.87 (17.74%)"
    assert period(sample_chart, "5Y")["change"] == "▲ +$69.07 (42.53%)"
    assert period(sample_chart, "1Y")["x"] == pytest.approx(78.89, abs=0.01)
    assert period(sample_chart, "MAX")["x"] == 0
    assert (sample_chart["price"], sample_chart["date"]) == ("$231.48", "Sep 18, 2026")


def test_landing_and_dashboard_agree_on_every_period(sample_chart):
    df = pd.DataFrame(sample_data.history("AAPL"))
    for label in ("6M", "1Y", "5Y", "MAX"):
        change, pct = period_price_change(filter_data_for_period(df, label))
        assert period(sample_chart, label)["change"] == f"▲ +${change:,.2f} ({pct:.2f}%)"


def test_trades_sit_exactly_on_the_line(sample_chart):
    trades = sample_chart["trades"]
    assert [(t["action"], t["price"]) for t in trades] == [
        ("Bought 10", "$144.13"),
        ("Bought 5", "$143.83"),
        ("Sold 5", "$162.99"),
    ]
    points = [
        tuple(map(float, point.split(",")))
        for point in sample_chart["path"].removeprefix("M").split(" L")
    ]
    for trade in trades:
        assert any(
            abs(x - trade["x"] * 10) < 0.2 and abs(y - trade["y"] * 10) < 0.2 for x, y in points
        )
        assert sample_chart["trade_label_y"] > trade["y"]


def test_falling_and_flat_periods():
    falling = period(build_landing_chart(bars(200, 150), []), "MAX")
    assert (falling["change"], falling["direction"]) == ("▼ -$50.00 (25.00%)", "loss")
    flat = period(build_landing_chart(bars(100, 100), []), "MAX")
    assert (flat["change"], flat["direction"]) == ("$0.00 (0.00%)", "flat")


def test_short_history_highlights_max_instead_of_a_disabled_year():
    chart = build_landing_chart(bars(100, 120), [])
    assert [p["label"] for p in chart["periods"] if p["active"]] == ["MAX"]


@pytest.mark.parametrize("history", [[], bars(100)])
def test_no_chart_without_two_bars(history):
    assert build_landing_chart(history, []) is None


def test_positions_preview():
    summary = summarize_transactions(sample_data.TRANSACTIONS, quote_fn=sample_data.quotes)
    assert build_positions_preview(summary["positions"])[0] == {
        "symbol": "AAPL",
        "quantity": "10",
        "avg_cost": "$144.03",
        "value": "$2,314.80",
        "unrealized": "+$874.50",
        "direction": "gain",
    }


def test_watchlist_preview_shows_direction_without_color():
    rows = build_watchlist_preview(sample_data.COMPANIES, sample_data.QUOTES)
    assert [(r["symbol"], r["change"]) for r in rows] == [
        ("AAPL", "▼ 0.22%"),
        ("MSFT", "▲ 1.81%"),
        ("NVDA", "▼ 3.33%"),
    ]


# --- the page -----------------------------------------------------------------------


def test_note_links_point_at_real_files(client):
    html = client.get("/").get_data(as_text=True)
    paths = re.findall(rf'href="{re.escape(REPO_URL)}/blob/main/([^"]+)"', html)
    assert paths == [
        "app/services/portfolio_services.py",
        "app/services/stock_services.py",
        "tests/test_demo.py",
    ]
    assert all((ROOT / path).is_file() for path in paths)


def test_landing_shows_the_year_without_javascript(client):
    html = client.get("/").get_data(as_text=True)
    assert "--from: 78.89%" in html
    assert "▲ +$34.87 (17.74%)" in html
    assert "It uses sample prices, not market data." in html


def test_landing_survives_missing_history(client):
    main._landing_data.cache_clear()
    try:
        with patch("app.blueprints.main.history", return_value=[]):
            response = client.get("/")
    finally:
        main._landing_data.cache_clear()
    assert response.status_code == 200
    assert 'href="/demo/" class="btn btn-primary' in response.get_data(as_text=True)
