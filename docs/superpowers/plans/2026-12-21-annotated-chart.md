# Annotated Chart Identity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give StockWatch's landing, auth and dashboard pages one light "annotated chart" identity, with a working landing chart whose notes link to the source code.

**Architecture:** Flask and Dash stay as they are. One CSS file holds the color tokens for both; one Python module holds the same values for Plotly, and a test keeps them equal. The landing chart is a server-rendered SVG built by pure functions over the sample data, plus a few lines of script to move the highlighter.

**Tech Stack:** Python 3.11, Flask/Jinja, Dash 3.1, Plotly 6, plain CSS and JS, pytest, ruff.

**Spec:** `docs/superpowers/specs/2026-12-21-annotated-chart-design.md`
**Visual reference:** `docs/superpowers/specs/2026-12-21-annotated-chart-mockup.html`. Take spacing and sizes from its CSS. Where it and the spec differ, the spec wins.

## Global Constraints

- **Work on branch `design/annotated-chart`. Never push `main`:** Render deploys it automatically.
- Commit messages are plain English with no Co-Authored-By line (owner preference).
- No new Python or JavaScript dependencies. Do not edit `Pipfile.lock`.
- No changes to routes, callback signatures, component IDs, data sources, models, caching or API use. `fig.data[0]` stays the price line.
- Tokens: `--paper #E8EDF1`, `--sheet #FFFFFF`, `--ink #16243A`, `--ink-2 #44536A`, `--ink-3 #5B6A80`, `--grid #C3D0DB`, `--mark #FFD84D`, `--gain #0A7043`, `--loss #B4232C`.
- Yellow means "selected" or "click here" and nothing else. It never carries meaning alone: pair it with an ink underline or border. Text on yellow is always `--ink`.
- `--gain` is for gains only. `--loss` is for losses, form errors and destructive actions.
- Archivo only, with `font-variant-numeric: tabular-nums`. 3px radius on buttons, fields and badges; none on surfaces. Shadows only on the confirm dialog, toasts and open dropdown menu, which float.
- No gradients, all-caps labels or emoji icons. `#stock-input` keeps `text-transform: uppercase`, because tickers are typed there.
- The only animation is the landing highlighter sweep (0.55s), off under `prefers-reduced-motion`.
- No engineering notes inside the dashboard.
- "Listed stocks" in the pricing note is deliberate. Use the spec's note copy exactly.

**Running tests.** Baseline: 243 passed. Run the suite as two independent halves at the same time:

```bash
pipenv run pytest tests/test_[a-d]*.py -q
pipenv run pytest tests/test_[e-z]*.py -q
```

"Full suite" below means both halves, plus `pipenv run ruff check .` and `pipenv run ruff format --check .`

## Review Focus

1. **The shared token file fails to load for a signed-out visitor.** The whole demo would lose its colors. `/demo/` must link it, and it must be served without login. (Task 1)
2. **A falling or flat period.** A loss shows ▼, one minus sign and the loss tone. No change shows no arrow and is not green. The sample data has neither case, so nobody would notice. (Task 5)
3. **Many or tiny holdings in the allocation bars.** A 0.04% holding reads "<0.1%", never "0.0%", and bars are ordered largest first. (Task 3)
4. **Missing or one-bar price history on the landing page.** The page still renders with the demo button. (Task 6)
5. **Failed login.** The error appears once. Today `base.html` and the auth templates both print flashed messages, so it can appear twice. (Task 7)

## Files

| File | Responsibility |
|---|---|
| `app/static/css/tokens.css` (new) | Color and font tokens for every page |
| `frontend/theme.py` (new) | The same colors for Plotly and the browser bar |
| `app/links.py` (new) | Repo URL and links to source files |
| `app/static/img/mark.svg` (new) | Brand mark, used by Flask and Dash pages |
| `app/static/js/landing.js` (new) | Moves the highlighter and updates the change text |
| `app/services/landing_preview.py` | Landing chart, watchlist and positions view models |
| `app/static/css/style.css` | Landing and auth styles |
| `frontend/assets/custom.css` | Dashboard styles |
| `frontend/charts.py`, `portfolio_tab.py`, `shell.py`, `dashboard.py` | Markup and figure changes |
| `tests/test_theme.py`, `tests/test_landing.py` (new) | Tokens and landing tests |

---

### Task 1: Shared tokens, and every page switched to them

After this task the whole app is light and readable, with its old layout.

**Files:**
- Create: `app/static/css/tokens.css`, `frontend/theme.py`, `tests/test_theme.py`
- Modify: `app/static/css/style.css`, `frontend/assets/custom.css`, `app/templates/base.html:14-19`, `frontend/charts.py:20-40`, `frontend/portfolio_tab.py:25-31`, `frontend/dashboard.py:844-868`

**Interfaces:**
- Produces: `frontend.theme` constants `PAPER, SHEET, INK, INK_2, INK_3, GRID, MARK, GAIN, LOSS` (hex strings), `VOLUME = "#8FA1B3"`, `FONT = "Archivo, system-ui, sans-serif"`, and `FONT_URL` (the Google Fonts URL in the mockup's `<head>`). CSS variables with the token names above, plus `--font` and `--radius: 3px`.

- [ ] **Step 1: Create the branch and commit the approved spec, mockup and this plan**

```bash
git switch -c design/annotated-chart
git add docs/superpowers && git commit -m "Add the annotated chart design and plan"
```

- [ ] **Step 2: Write the failing tests** in `tests/test_theme.py`

```python
ROOT = Path(__file__).resolve().parent.parent
TOKENS = ROOT / "app/static/css/tokens.css"
OLD = re.compile(
    r"#(?:121310|1B1D18|24271F|151712|34382E|505746|F2EFE5|C4C5B8|A1A693|2FBF71|FF6B66|FF7A75"
    r"|F5C451|E4A47C|F0BA97|0B0F17|221E12|FBBF24)\b|IBM Plex|IBM\+Plex|\bInter\b['\":]"
    r"|rgba\((?:47, 191|255, 107|245, 196|228, 164|161, 166|27, 29|21, 23|251, 191|80, 87)",
    re.IGNORECASE,
)

def test_python_and_css_tokens_match():
    css = dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6});", TOKENS.read_text()))
    assert set(css) == {"paper", "sheet", "ink", "ink-2", "ink-3", "grid", "mark", "gain", "loss"}
    for name, value in css.items():
        assert getattr(theme, name.upper().replace("-", "_")) == value

def test_no_old_palette_or_fonts_remain():
    files = [p for d in ("app", "frontend") for p in (ROOT / d).rglob("*")
             if p.suffix in {".css", ".html", ".py", ".js", ".svg"}]
    assert not [str(p.relative_to(ROOT)) for p in files if OLD.search(p.read_text())]

def test_only_the_token_file_defines_tokens():
    for path in ("app/static/css/style.css", "frontend/assets/custom.css"):
        assert not re.search(r"--(paper|sheet|ink|grid|mark|gain|loss)[a-z0-9-]*:", (ROOT / path).read_text())

def test_every_page_loads_the_token_file_without_login(client):
    for page in ("/", "/auth/login", "/demo/"):
        assert "/static/css/tokens.css" in client.get(page).get_data(as_text=True)
    assert client.get("/static/css/tokens.css").status_code == 200
```

- [ ] **Step 3: Run them and see them fail**

Run: `pipenv run pytest tests/test_theme.py -q`. Expected: import error for `frontend.theme`.

- [ ] **Step 4: Create `tokens.css` and `theme.py`, and load them**

`tokens.css` also sets `color-scheme: light` on `:root`. Load it before `style.css` in `base.html`, and as `"/static/css/tokens.css"` in `_EXTERNAL_STYLESHEETS` after Bootstrap. Replace both Google Fonts links with `FONT_URL`. Set the Dash `theme-color` to `theme.SHEET`, and add a `theme-color` of `#E8EDF1` to `base.html`.

- [ ] **Step 5: Replace old variables in both stylesheets**, then delete their duplicate `:root` color, radius, shadow and font values (keep `--header-height` and `--gutter`)

| Old | New |
|---|---|
| `--bg`, `--surface-2` | `--paper` |
| `--surface`, `--well` | `--sheet` |
| `--hairline` | `--grid` |
| `--hairline-strong` | `--ink-3` |
| `--text`, `--text-2`, `--text-3` | `--ink`, `--ink-2`, `--ink-3` |
| `--accent`, `--accent-bg` as a background | `--mark`, with `--ink` text |
| `--accent`, `--accent-bright`, `--accent-border` as text, border or outline | `--ink` |
| `--notice`, `--notice-border` | `--ink` |
| `--notice-bg`, `--gain-bg`, `--loss-bg` | `transparent` |
| `--gain-border`, `--loss-border` | `currentColor` |
| `--font-ui`, `--font-data` | `--font` |
| `--radius-sm`, `--radius-md` | `--radius` |
| `--radius-lg` | `0` |
| `--focus-ring` | `outline: 2px solid var(--ink); outline-offset: 2px` on `:focus-visible` |
| `--shadow-1` | remove |
| `--shadow-2` | `0 8px 24px rgba(22, 36, 58, 0.18)`, floating elements only |

Hardcoded values: `#121310` on yellow becomes `--ink`; text on the destructive button becomes `--sheet`; other hardcoded gain/loss colors become `--gain`/`--loss`. Remove both `filter: invert(1)` rules on `.btn-close` and the dark `color-scheme` on date inputs. Set `color: var(--ink)` on gain/loss text inside `.watchlist-select--active`.

- [ ] **Step 6: Point `charts.py` and `portfolio_tab.py` at `theme`**

`COLORS` keeps its keys with values from `theme`: `flat`, `text_muted` and `spike` use `INK_3`; `hover_bg` is `SHEET`; `hover_border` and `accent` are `INK`; the three `volume_*` keys are `VOLUME`. `FONT_UI` and `FONT_DATA` become `theme.FONT`. The figure template becomes `plotly_white`. In `portfolio_tab.py`, delete `GAIN`, `LOSS`, `TEXT`, and use `theme` for the rest. Until Task 3 replaces the donut, set `PIE_PALETTE = [INK, INK_3, VOLUME, GRID]` with white slice text.

- [ ] **Step 7: Run the full suite.** Expected: 247 passed, ruff clean.
- [ ] **Step 8: Look at `/`, `/auth/login` and `/demo/` in a browser.** Every piece of text must be readable. Look hardest for yellow text and white text on white.
- [ ] **Step 9: Commit** `Move every page to one light set of color tokens`

---

### Task 2: Price chart in ink

**Files:** Modify `frontend/charts.py:336-560`. Test: `tests/test_dashboard_intraday.py`

**Interfaces:** `create_stock_chart_figure(df, symbol, period=None) -> go.Figure` keeps its signature. With volume it now has exactly two traces: `data[0]` price, `data[1]` volume.

- [ ] **Step 1: Write the failing test**

```python
@pytest.mark.parametrize("closes", [[100.0, 90.0], [90.0, 100.0]])
def test_price_line_is_straight_ink_whatever_the_direction(closes):
    df = pd.DataFrame({"date": ["2026-05-14", "2026-05-15"], "close": closes, "volume": [10, 20]})
    fig = create_stock_chart_figure(df, "AAPL", period="5D")
    assert [t.type for t in fig.data] == ["scatter", "bar"]
    assert fig.data[0].line.color == theme.INK
    assert fig.data[0].line.shape in (None, "linear")
    assert fig.data[0].fill is None
    assert fig.data[1].marker.color == theme.VOLUME
```

- [ ] **Step 2: Run it.** Expected: FAIL, four traces found.
- [ ] **Step 3: Implement.** Remove the baseline and gradient traces, the spline, and the per-bar volume colors. Delete `_hex_to_rgba`, `_direction_color` and any `COLORS` keys left unused. Correct the docstring, which describes the old gradient and direction colors.
- [ ] **Step 4: Run the full suite.** Expected: all pass.
- [ ] **Step 5: Commit** `Draw the price chart as a straight ink line`

---

### Task 3: Portfolio section

**Files:** Modify `frontend/portfolio_tab.py`, `frontend/assets/custom.css` (Portfolio sections). Test: create `tests/test_portfolio_tab.py`

**Interfaces:**
- Produces: `format_weight(weight: Decimal) -> str`, and `build_allocation_chart(summary) -> html.Div` returning HTML bars in a `html.Ul(className="allocation-bars")`. It keeps its name, so its caller is unchanged.

- [ ] **Step 1: Write the failing tests** (`text(node)` collects strings recursively, like the helper in `tests/test_stock_view.py`; reuse that one if it can be imported)

```python
@pytest.mark.parametrize("weight,label", [
    ("0.4157", "41.6%"), ("0.0004", "<0.1%"), ("1", "100.0%"), ("0.0005", "0.1%"),
])
def test_format_weight(weight, label):
    assert format_weight(Decimal(weight)) == label

def test_allocation_bars_are_ranked_and_labelled():
    rows = [("AAPL", "0.272"), ("MSFT", "0.416"), ("NVDA", "0.312")]
    summary = {"allocations": [{"symbol": s, "value": Decimal(1), "weight": Decimal(w)} for s, w in rows]}
    items = build_allocation_chart(summary).children[0].children
    assert [text(i) for i in items] == ["MSFT41.6%", "NVDA31.2%", "AAPL27.2%"]

def test_partial_allocation_says_what_it_covers():
    summary = {"allocations": [{"symbol": "AAPL", "value": Decimal(1), "weight": Decimal(1)}],
               "is_partial": True, "priced_count": 1, "holding_count": 2}
    assert "Priced holdings only (1 of 2)." in text(build_allocation_chart(summary))

def test_ledger_names_sides_in_plain_words():
    ledger = text(build_transactions_list(SampleSource().transactions(), editable=False))
    assert "Bought" in ledger and "Sold" in ledger and "BUY" not in ledger
```

- [ ] **Step 2: Run them.** Expected: import error for `format_weight`.
- [ ] **Step 3: Implement.** Round half up to one decimal. Each row is symbol, bar, percent; the bar's inline width is the weight as a share of the full track and it is `aria-hidden`. Remove the Plotly import and `PIE_PALETTE`. Ledger sides read "Bought"/"Sold" in plain ink, because green is only for gains. Stored `BUY`/`SELL` values and `transaction_label` do not change.
- [ ] **Step 4: Restyle.** Four totals in one row with ruled dividers. Positions, allocation, trade form and ledger sit directly on paper with `--grid` rules, no cards. The partial badge and coverage note use ink. The positions table keeps every column and its `.table-scroll` region.
- [ ] **Step 5: Run the full suite, then check `/demo/` → Portfolio in a browser.** Expected: all pass; no sideways page scroll at 390px.
- [ ] **Step 6: Commit** `Replace the allocation donut with ranked bars and flatten the portfolio`

---

### Task 4: Dashboard header, Market layout and states

**Files:**
- Create: `app/links.py`, `app/static/img/mark.svg`
- Modify: `frontend/shell.py`, `frontend/dashboard.py:112-395`, `frontend/stock_view.py:309-366`, `frontend/watchlist_panel.py:120-250`, `frontend/portfolio_tab.py` (empty states), `frontend/assets/custom.css`, `app/static/favicon.svg`, `tests/test_demo.py:160`, `scripts/smoke_test.py:105`, `README.md:19`
- Delete: `frontend/assets/favicon.ico`, `app/static/favicon.ico` (the old mark; no template refers to them)
- Test: `tests/test_demo.py`

**Interfaces:**
- Produces: `app.links.REPO_URL = "https://github.com/epeltz33/StockWatch"`; `app.links.source_url(path: str) -> str` returning `f"{REPO_URL}/blob/main/{path}"`; `/static/img/mark.svg`; `empty_state(message, sub=None, action=None)`, whose `icon` argument is gone.

- [ ] **Step 1: Write the failing tests**

```python
def test_only_the_demo_links_to_the_source_code(app):
    demo, live = (json.dumps(build_header(s), cls=PlotlyJSONEncoder) for s in (SampleSource(), LiveSource()))
    assert REPO_URL in demo and REPO_URL not in live

def test_demo_uses_the_shared_favicon(client):
    html = client.get("/demo/").get_data(as_text=True)
    assert "/static/favicon.svg" in html and "favicon.ico" not in html
```

Change the badge assertion at `tests/test_demo.py:160` to `"Sample data, not live prices"`.

- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Brand and header.** `mark.svg` is the mockup's mark (yellow stroke under an ink price line, `viewBox="0 0 28 20"`); `favicon.svg` is the same mark centred in a square. The brand is that image with `alt=""` plus "StockWatch". In `INDEX_STRING`, replace `{%favicon%}` with a link to `/static/favicon.svg`. Demo header order: brand, tabs, badge, "Source code", "Log in", "Create account". Change the badge text in `shell.py`, the smoke script and the README together.
- [ ] **Step 4: Market layout.** Move `_search_section(source)` into `.market-grid` as its first child, so phone and tab order stay search, chart, watchlist, details.

```css
grid-template-columns: minmax(0, 1fr) 340px;
grid-template-rows: auto auto 1fr;
grid-template-areas: "chart search" "chart watchlist" "details watchlist";
/* below 992px, one column: "search" "chart" "watchlist" "details" */
```

`.sw-card` loses its background, border, radius, shadow and padding. The chart body is the white surface. Chart height is `clamp(320px, 50vh, 520px)`, and 300px on phones. Details become one wrapping row of label and value pairs, and the "Details" heading becomes `visually-hidden`. Search placeholders become `"AAPL, MSFT or NVDA"` (built from `source.search_symbols`) and `"Ticker, such as AAPL"`.

- [ ] **Step 5: Selection and states.** The active tab, period and watchlist row are yellow with a 2px ink underline. Disabled periods are struck through at full `--ink-3`, not faded. Change chips lose their background and keep ▲/▼. Remove every `text-transform: uppercase` except `#stock-input`, and the wide letter-spacing that goes with it. Remove the icon from all `empty_state` calls and the ⚠ spans. Skeletons are flat `--grid` blocks; delete both `@keyframes`. Error lines, the badge and the "Updating" pill are ink-outlined white boxes. The phone badge stays pinned to the bottom of the screen.
- [ ] **Step 6: Run the full suite.** Expected: all pass.
- [ ] **Step 7: Check `/demo/` and a signed-in `/dash/` in a browser** at 1440, 1024 and 390px. On `/dash/`, use a local test account with an empty watchlist, a 12-stock watchlist, an unknown ticker search, the delete dialog, a toast and the open dropdown. Long company names truncate; nothing overflows.
- [ ] **Step 8: Commit** `Give the dashboard the annotated chart layout and states`

---

### Task 5: Landing chart data

**Files:** Modify `app/services/landing_preview.py`. Test: create `tests/test_landing.py`

**Interfaces:**
- Consumes: `sample_data.history`, `TRANSACTIONS`, `quotes`; `portfolio_services.summarize_transactions`.
- Produces:
  - `build_landing_chart(bars: list[dict], transactions: Iterable) -> dict | None`. Transactions are already limited to the charted symbol. Returns `None` for fewer than two bars. Keys: `path` (SVG path in a 1000×1000 box), `price_ticks` and `years` (lists of `{"pos", "label"}`), `last_y`, `price`, `date`, `start_date`, `end_date`, `trade_label_y`, `periods`, `trades`. Positions are percentages of the chart box.
  - Each period: `{"label", "x", "change", "direction", "active", "disabled", "title"}`, with `direction` one of `gain`, `loss`, `flat`.
  - Each trade: `{"x", "y", "side", "action", "price"}`.
  - `build_positions_preview(positions) -> list[dict]` with `symbol, quantity, avg_cost, value, unrealized, direction`, all formatted strings.
  - `build_watchlist_preview(companies, quotes)` keeps its keys; `change` becomes e.g. `"▼ 0.22%"`.
- `build_price_preview` stays until Task 6 stops using it.

- [ ] **Step 1: Write the failing tests**

```python
AAPL = [t for t in sample_data.TRANSACTIONS if t.stock.symbol == "AAPL"]

def bars(*closes, start=date(2024, 1, 1), step=30):
    return [{"date": (start + timedelta(days=i * step)).isoformat(), "close": c} for i, c in enumerate(closes)]

def period(chart, label):
    return next(p for p in chart["periods"] if p["label"] == label)

def test_sample_periods():
    chart = build_landing_chart(sample_data.history("AAPL"), AAPL)
    assert [p["label"] for p in chart["periods"]] == ["6M", "1Y", "5Y", "10Y", "MAX"]
    assert [p["label"] for p in chart["periods"] if p["active"]] == ["1Y"]
    assert [p["label"] for p in chart["periods"] if p["disabled"]] == ["10Y"]
    assert period(chart, "1Y")["change"] == "▲ +$34.87 (17.74%)"
    assert period(chart, "5Y")["change"] == "▲ +$69.07 (42.53%)"
    assert period(chart, "1Y")["x"] == pytest.approx(78.89, abs=0.01)
    assert period(chart, "MAX")["x"] == 0
    assert (chart["price"], chart["date"]) == ("$231.48", "Sep 18, 2026")

def test_landing_and_dashboard_agree_on_every_period():
    df = pd.DataFrame(sample_data.history("AAPL"))
    chart = build_landing_chart(sample_data.history("AAPL"), AAPL)
    for label in ("6M", "1Y", "5Y", "MAX"):
        change, pct = period_price_change(filter_data_for_period(df, label))
        assert period(chart, label)["change"] == f"▲ +${change:,.2f} ({pct:.2f}%)"

def test_trades_sit_exactly_on_the_line():
    chart = build_landing_chart(sample_data.history("AAPL"), AAPL)
    assert [(t["action"], t["price"]) for t in chart["trades"]] == [
        ("Bought 10", "$144.13"), ("Bought 5", "$143.83"), ("Sold 5", "$162.99")]
    points = [tuple(map(float, p.split(","))) for p in chart["path"].lstrip("M").split(" L")]
    for trade in chart["trades"]:
        assert any(abs(px - trade["x"] * 10) < 0.2 and abs(py - trade["y"] * 10) < 0.2 for px, py in points)
        assert chart["trade_label_y"] > trade["y"]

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
        "symbol": "AAPL", "quantity": "10", "avg_cost": "$144.03", "value": "$2,314.80",
        "unrealized": "+$874.50", "direction": "gain"}
```

- [ ] **Step 2: Run them.** Expected: import error.
- [ ] **Step 3: Implement.** Do not import from `frontend`: the landing page must work when Dash fails to load.
  - **Points:** the first bar, the last bar of each ISO week, and every bar on a trade date, in date order. All are real closes.
  - **X:** days since the first bar, scaled 0 to 94, which leaves room for axis labels.
  - **Y:** the price range rounded out to multiples of 50, scaled from 94 (low) to 30 (high), leaving room for the headline. If low equals high, add 50 to the high.
  - **Periods:** start at the first bar on or after the last date minus 182, 365, 1825 or 3650 days. A period is disabled when the first bar is more than 10 days after that cutoff, with title `Sample history begins Jul 1, 2020`. These rules match `frontend/charts.py`.
  - **`trade_label_y`:** the lowest point of the line (largest y) between the first and last trade, plus 3.5, so drop lines never cross the price line.
- [ ] **Step 4: Run the full suite.** Expected: all pass.
- [ ] **Step 5: Commit** `Build the landing chart data from the full sample history`

---

### Task 6: Landing page

**Files:**
- Create: `app/static/js/landing.js`
- Modify: `app/blueprints/main.py:17-24`, `app/templates/main/landing.html`, `app/templates/base.html` (flash container), `app/static/css/style.css` (landing section, rewritten), `app/services/landing_preview.py` (delete `build_price_preview`)
- Test: `tests/test_landing.py`

**Interfaces:**
- Consumes: Task 5's builders, `app.links.source_url` and `REPO_URL`, `/static/img/mark.svg`.
- Template context: `user, chart, watchlist, positions, source_url, repo_url`. The sample-data view models are built once by a `@lru_cache(maxsize=1)` helper, since the sample never changes.

- [ ] **Step 1: Write the failing tests**

```python
def test_note_links_point_at_real_files(client):
    html = client.get("/").get_data(as_text=True)
    paths = re.findall(rf'href="{re.escape(REPO_URL)}/blob/main/([^"]+)"', html)
    assert paths == ["app/services/portfolio_services.py", "app/services/stock_services.py", "tests/test_demo.py"]
    assert all((ROOT / p).is_file() for p in paths)

def test_landing_shows_the_year_without_javascript(client):
    html = client.get("/").get_data(as_text=True)
    assert "--from: 78.89%" in html
    assert "▲ +$34.87 (17.74%)" in html
    assert "It uses sample prices, not market data." in html

def test_landing_survives_missing_history(client):
    with patch("app.blueprints.main.history", return_value=[]):
        main._landing_data.cache_clear()
        try:
            response = client.get("/")
        finally:
            main._landing_data.cache_clear()
    assert response.status_code == 200
    assert 'href="/demo/" class="btn btn-primary' in response.get_data(as_text=True)
```

- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Build the template from the mockup's `#landing`**, with these fixed points:
  - Name the cached helper `_landing_data()`.
  - Keep `.cta-buttons` with the demo first and `class="btn btn-primary…"`. Keep "Already have an account? Log in" below it: the route tests and `scripts/smoke_test.py` both look for the login link there. Signed-in visitors get "Open dashboard" as the primary button.
  - The highlighter SVG is decorative (`aria-hidden`); the line SVG has `role="img"` and a label with its date range and "sample".
  - Period buttons use `aria-pressed`; the change text has `aria-live="polite"`.
  - Note copy is exactly as in the spec. Headline and lede are as in the mockup.
  - `base.html` prints its flash container only when there are messages, so the page has no empty strip at the top.
- [ ] **Step 4: Write `landing.js`.** On click: set `aria-pressed`, set `--from` on the highlighter, and update the change text and tone from the button's `data-*` attributes. Nothing else.
- [ ] **Step 5: Replace the old landing CSS** (`.landing-*`, `.preview-*`, `.product-preview`, `.feature*`) with the mockup's. At 900px and below, follow the spec's phone order, hide trade labels but keep the dots, and hide the "Average cost" column.
- [ ] **Step 6: Run the full suite.** Expected: all pass.
- [ ] **Step 7: Check in a browser** at 1440, 1024 and 390px: every period, keyboard focus, reduced motion, and JavaScript off. No sideways scroll.
- [ ] **Step 8: Commit** `Rebuild the landing page around an annotated chart`

---

### Task 7: Login and register

**Files:** Modify `app/templates/auth/login.html`, `app/templates/auth/register.html`, `app/templates/base.html`, `app/static/css/style.css`. Test: `tests/test_auth.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_failed_login_shows_one_error(client):
    html = client.post("/auth/login", data={"email": "nobody@example.com", "password": "wrong-password"},
                       follow_redirects=True).get_data(as_text=True)
    assert html.count("Invalid email or password") == 1
    assert "alert-danger" in html

@pytest.mark.parametrize("page", ["/auth/login", "/auth/register"])
def test_auth_pages_use_the_shared_brand_and_no_inline_styles(client, page):
    html = client.get(page).get_data(as_text=True)
    assert "/static/img/mark.svg" in html
    assert "style=" not in html
```

- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Only `base.html` prints flashed messages, using the auth templates' category mapping (`error` and `message` become `danger`). Fields, validation text and the demo link do not change. Field errors get a `field-error` class in `--loss`, linked to their input with `aria-describedby`.
- [ ] **Step 4: Run the full suite, then check both pages in a browser**, including field errors and a failed login, at 1440 and 390px.
- [ ] **Step 5: Commit** `Bring login and register into the new design`

---

### Task 8: Final check, screenshots and docs

**Files:** Modify `docs/screenshots/*.png`, `README.md`, `CLAUDE.md`

- [ ] **Step 1: Run exactly what CI runs**

```bash
pipenv run pytest tests/ -q --cov=app --cov=frontend --cov-report=term --cov-fail-under=60
pipenv run ruff check .
pipenv run ruff format --check .
```

Expected: all pass, coverage above 60%.

- [ ] **Step 2: Run the smoke test against the local server:** `pipenv run python scripts/smoke_test.py http://localhost:8080`. Expected: every check passes.
- [ ] **Step 3: Walk every page** at 1440, 1024 and 390px against the spec's "Done when" list. Record anything that could not be checked.
- [ ] **Step 4: Retake the five README screenshots** at their current pixel sizes and file names.
- [ ] **Step 5: Update the docs.** In `CLAUDE.md`, note that colors live in `tokens.css` and `frontend/theme.py` and that a test keeps them equal; mention `app/links.py`; and note that notes link to files on `main`, so renaming a linked file fails a test. Fix any README text that describes the old look.
- [ ] **Step 6: Commit** `Update screenshots and docs for the new design`
- [ ] **Step 7: Stop and report.** Pushing, opening a PR and merging to `main` need the owner's go-ahead, because merging deploys the site.
