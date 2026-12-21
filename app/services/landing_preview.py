"""View models for the landing page, built from the demo's sample data.

The chart is positioned in percentages of its box, so the same numbers place
SVG paths and HTML labels at any size. Nothing here imports the dashboard:
the landing page has to work even when Dash fails to load.
"""

import math
from datetime import date, timedelta

# Label, days back from the last close (None: all of it). Same windows and
# tolerance as the dashboard's periods in frontend/charts.py.
PERIODS = (("6M", 182), ("1Y", 365), ("5Y", 365 * 5), ("10Y", 365 * 10), ("MAX", None))
COVERAGE_TOLERANCE_DAYS = 10
DEFAULT_PERIOD = "1Y"

# The line stops short of the right edge, where the price labels are, and
# starts below the headline.
RIGHT, TOP, BOTTOM = 94, 30, 94
PRICE_STEP = 50


def _day(bar):
    return date.fromisoformat(bar["date"])


def _format_day(day):
    return f"{day:%b} {day.day}, {day.year}"


def _direction(change):
    return "gain" if change > 0 else "loss" if change < 0 else "flat"


def _arrow(change):
    return {"gain": "▲ ", "loss": "▼ ", "flat": ""}[_direction(change)]


def _signed_money(value):
    sign = "+" if value > 0 else "-" if value < 0 else ""
    return f"{sign}${abs(value):,.2f}"


def _thin(bars, keep_dates):
    """Real closes only: the first bar, each week's last, and the trade dates."""
    weekly = {_day(bar).isocalendar()[:2]: bar["date"] for bar in bars}
    keep = {bars[0]["date"], *weekly.values(), *keep_dates}
    return [bar for bar in bars if bar["date"] in keep]


def build_landing_chart(bars, transactions):
    """The whole price history, its periods, and the trades made along it.

    ``transactions`` are the ledger rows for the charted symbol. Returns None
    when there are too few bars to draw a line.
    """
    if len(bars) < 2:
        return None

    first, last = _day(bars[0]), _day(bars[-1])
    closes = {bar["date"]: bar["close"] for bar in bars}
    trades = [t for t in transactions if t.executed_at.isoformat() in closes]
    points = _thin(bars, {t.executed_at.isoformat() for t in trades})

    low = math.floor(min(p["close"] for p in points) / PRICE_STEP) * PRICE_STEP
    high = math.ceil(max(p["close"] for p in points) / PRICE_STEP) * PRICE_STEP
    if high == low:
        high += PRICE_STEP

    def x(day):
        return round((day - first).days / (last - first).days * RIGHT, 2)

    def y(price):
        return round(BOTTOM - (price - low) / (high - low) * (BOTTOM - TOP), 2)

    path = "M" + " L".join(f"{x(_day(p)) * 10:.1f},{y(p['close']) * 10:.1f}" for p in points)

    periods = []
    for label, days in PERIODS:
        cutoff = first if days is None else last - timedelta(days=days)
        start = next(bar for bar in bars if _day(bar) >= cutoff)
        change = bars[-1]["close"] - start["close"]
        disabled = first > cutoff + timedelta(days=COVERAGE_TOLERANCE_DAYS)
        periods.append(
            {
                "label": label,
                "x": x(_day(start)),
                "change": f"{_arrow(change)}{_signed_money(change)} "
                f"({abs(change) / start['close'] * 100:.2f}%)",
                "direction": _direction(change),
                "active": False,
                "disabled": disabled,
                "title": f"Sample history begins {_format_day(first)}" if disabled else None,
            }
        )
    available = {p["label"]: p for p in periods if not p["disabled"]}
    available.get(DEFAULT_PERIOD, available["MAX"])["active"] = True

    trade_label_y = None
    if trades:
        days = [t.executed_at for t in trades]
        between = [y(p["close"]) for p in points if min(days) <= _day(p) <= max(days)]
        # Just under the lowest close between the trades, so the drop lines
        # reach their labels without crossing the price line
        trade_label_y = round(max(between) + 3.5, 2)

    return {
        "path": path,
        "price_ticks": [
            {"pos": y(price), "label": f"${price:,}"} for price in range(low, high + 1, PRICE_STEP)
        ],
        "years": [
            {"pos": x(date(year, 1, 1)), "label": str(year)}
            for year in range(first.year + 1, last.year + 1)
        ],
        "last_y": y(bars[-1]["close"]),
        "price": f"${bars[-1]['close']:,.2f}",
        "date": _format_day(last),
        "start_date": _format_day(first),
        "end_date": _format_day(last),
        "trade_label_y": trade_label_y,
        "periods": periods,
        "trades": [
            {
                "x": x(t.executed_at),
                "y": y(closes[t.executed_at.isoformat()]),
                "side": t.side.lower(),
                "action": f"{'Bought' if t.side == 'BUY' else 'Sold'} {t.quantity:g}",
                "price": f"${t.price:,.2f}",
            }
            for t in trades
        ],
    }


def build_positions_preview(positions):
    """Rows for the landing portfolio table, from the demo's sample ledger."""
    return [
        {
            "symbol": p.symbol,
            "quantity": f"{p.quantity:g}",
            "avg_cost": f"${p.avg_cost:,.2f}",
            "value": f"${p.market_value:,.2f}",
            "unrealized": _signed_money(p.unrealized_pl),
            "direction": _direction(p.unrealized_pl),
        }
        for p in positions
        if p.market_value is not None
    ]


def build_price_preview(bars):
    """Map the latest year to SVG coordinates without smoothing or invented prices."""
    if len(bars) < 2:
        return None
    end = date.fromisoformat(bars[-1]["date"])
    start = end - timedelta(days=365)
    bars = [bar for bar in bars if date.fromisoformat(bar["date"]) >= start]
    if len(bars) < 2:
        return None
    prices = [bar["close"] for bar in bars]
    low = math.floor(min(prices) / 20) * 20
    high = math.ceil(max(prices) / 20) * 20
    if high == low:
        high += 20
    first = date.fromisoformat(bars[0]["date"])
    span = max((end - first).days, 1)

    def x(day):
        return 8 + (day - first).days / span * 510

    def y(price):
        return 20 + (high - price) / (high - low) * 216

    points = [(x(date.fromisoformat(bar["date"])), y(bar["close"])) for bar in bars]
    path = "M" + " L".join(f"{px:.2f},{py:.2f}" for px, py in points)
    ticks = [
        {"y": round(y(value), 2), "label": f"${value:,.0f}"} for value in range(low, high + 1, 20)
    ]
    dates = []
    for year in range(first.year, end.year + 1):
        for month in (1, 4, 7, 10):
            day = date(year, month, 1)
            if first <= day <= end:
                dates.append({"x": round(x(day), 2), "label": day.strftime("%b")})
    change = (prices[-1] / prices[0] - 1) * 100
    return {
        "path": path,
        "ticks": ticks,
        "dates": dates,
        "last_y": round(y(prices[-1]), 2),
        "price": f"${prices[-1]:,.2f}",
        "change": f"{change:+.2f}%",
        "direction": "gain" if change >= 0 else "loss",
        "date": f"{end:%b} {end.day}, {end.year}",
        "start_date": first.isoformat(),
        "end_date": end.isoformat(),
    }


def build_watchlist_preview(companies, quotes):
    """Rows for the landing watchlist table, from the demo's sample quotes."""
    rows = []
    for company in companies:
        quote = quotes.get(company.symbol)
        if quote is None:
            continue
        rows.append(
            {
                "symbol": company.symbol,
                "name": company.name,
                "price": f"${quote.price:,.2f}",
                "change": f"{_arrow(quote.change)}{abs(quote.change_pct):.2f}%",
                "direction": _direction(quote.change),
            }
        )
    return rows
