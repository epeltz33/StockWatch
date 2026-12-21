# Annotated chart: a new visual identity for StockWatch

Status: approved 2026-12-21, built on the current Dash app (React considered and declined).
Mockup (throwaway, not production code): `2026-12-21-annotated-chart-mockup.html`

## Why

StockWatch is mainly seen by hiring managers and recruiters judging full-stack and
backend craft. In ten seconds they should think: "This is a polished, working
financial dashboard I can try in one click, and the engineering underneath it is
deliberate and production-minded."

Today the look is close to a common default (near-black, one warm accent, Inter plus
IBM Plex Mono, nested rounded cards), and nothing in the app links to its public
source code.

## Goals

- The landing page shows a working chart, not a picture of one.
- `/demo/` stays one click away and is the primary action.
- The page backs up its engineering claims, and each claim links to the code.
- Landing, login, register, `/dash/` and `/demo/` look like one product.

## Non-goals

- No changes to routes, callbacks, data sources, models, caching or API use.
- No dark theme or theme switcher.
- No new Python or JavaScript dependencies.
- Hosting is out of scope. The free-tier cold start (about 30s per the README) is a
  separate decision for the owner.

## Anti-goals

- Engineering notes inside the dashboard. It must feel like a real product.
- A claim on the page that the code or tests do not support.
- Sample prices that could be mistaken for live ones.

## Approaches considered

1. **Annotated chart (chosen).** A light, chart-paper look with notes pinned to a real
   chart. It shows the product and the reasoning on one screen. It costs the most,
   because every chart color has to be retuned for light.
2. **Refined dark.** Cheapest and safest, but looks like many other finance dashboards.
3. **Quote board.** Striking, but pushes the chart into second place.

## The idea

A price chart someone has marked up by hand: navy ink on cool chart paper, plus one
yellow highlighter. **Yellow always means "selected" or "click here".** Nothing else is
yellow. Everything around the highlighter stays quiet.

## Tokens

| Token | Value | Use |
|---|---|---|
| `--paper` | `#E8EDF1` | Page background |
| `--sheet` | `#FFFFFF` | Chart surface, header, notes, fields |
| `--ink` | `#16243A` | Text, price line, borders on controls |
| `--ink-2` | `#44536A` | Secondary text |
| `--ink-3` | `#5B6A80` | Axis labels, disabled text (not on yellow) |
| `--grid` | `#C3D0DB` | Grid lines and table rules only |
| `--mark` | `#FFD84D` | Highlighter |
| `--gain` | `#0A7043` | Gains only |
| `--loss` | `#B4232C` | Losses, form errors and destructive actions |

Measured contrast: every text color is at least 4.67:1 on paper and 5.50:1 on white. Ink
on yellow is 11.27:1. Yellow on paper is only 1.17:1, so yellow is never the only signal:
selected items also get an ink underline or `aria-pressed`/`aria-current`, and yellow
buttons have an ink border. On a yellow row, gain and loss text switches to ink and
the ▲/▼ carries direction.

**Type:** Archivo only (variable, width 62–125, weight 400–700, Google Fonts), with
`font-variant-numeric: tabular-nums`. Tabular figures were checked in the browser: "1111"
and "8888" measure the same width.

| Role | Size | Weight / width |
|---|---|---|
| Landing headline | `clamp(38px, 4.7vw, 66px)` | 650 / 84% |
| Large price | 64px | 600 / 70% |
| Section heading | 26px (22px in the dashboard) | 650 / 88% |
| Body | 16px | 400 / 100% |
| Labels and captions | 13–14px | 400–600 / 100% |

**Shape:** 3px radius on buttons, fields and badges; none on surfaces. No shadows except
on the confirm dialog and toasts, which float. No gradients, all-caps labels or emoji icons.

**Motion:** one effect. Changing the period on the landing chart sweeps the highlighter to
its new start in 0.55s. It is off under `prefers-reduced-motion`.

**Mark:** an ink price line over a short highlighter stroke. It replaces the ▲, the current
landing mark and both favicons.

## Landing page

```
[mark] StockWatch                              Source code   Log in
Track the stocks you follow                      AAPL Apple Inc.
and the positions you hold.                              $231.48
One-line description                          ▲ +$34.87 (17.74%)
[Try the demo] [Create an account]           6M [1Y] 5Y 10Y MAX
                                             ▒▒╱╲▒╱╲▒●  ── $250
  ╱╲__╱╲___╱╲__●___╱╲●__╱○__╱
 ╱         Bought 10  Bought 5  Sold 5
                [note → portfolio_services.py]
---------------------------------------------------------------
Watchlist table + note        Portfolio table + note
Footer: data credit, sample-price notice, not financial advice
```

- **Chart:** the full AAPL sample history (July 2020 to September 2026), edge to edge.
  The server renders it as SVG from weekly closes: the last real close of each week,
  never smoothed or invented.
- **Periods:** 6M, 1Y (default), 5Y and MAX highlight that stretch of the line and
  update the change beside the price. The line itself never moves. The server supplies each
  period's start position and change; a few lines of script swap them. 10Y is disabled,
  because the history is shorter than that.
- **Without JavaScript:** the page shows the 1Y highlight and change, and all links work.
- **Trades:** the sample portfolio's AAPL buys and sells sit on the line at their real dates.
- **Tables:** the sample watchlist and sample positions, from the same data as `/demo/`.
- **Signed-in visitors** see "Open dashboard" as the primary action, as today.

### Notes

| Placed at | Copy | Links to |
|---|---|---|
| Trades on the chart | Average cost and profit are replayed from the marked trades every time, never stored. | `app/services/portfolio_services.py` |
| Watchlist | Listed stocks are priced from two whole-market API calls, however many you follow. | `app/services/stock_services.py` |
| Portfolio | The demo is read-only. Tests confirm it never calls the market API, writes to the database or shows anyone's account. | `tests/test_demo.py` |

Links go to the file on the `main` branch, not to a line number, so they do not go stale.
"Listed" matters in the second note: OTC tickers can need one extra call each.

## Login and register

Paper background, new mark, one white form surface, no card shadow. Same fields,
validation, messages and demo link. Inline styles move to the stylesheet.

## Dashboard (`/dash/` and `/demo/`)

- **Header:** white, with the mark, Market and Portfolio tabs, and account controls. The
  demo adds the "Sample data, not live prices" badge (ink outline, no longer yellow) and a
  "Source code" link. `/dash/` has no source link.
- **Market:** the chart is the largest thing on the page. Symbol, price and change sit
  above it on paper, periods to the right, details as one row of labelled values below.
  Search and the watchlist form the right column. Nested cards and stat tiles go away.
- **Chart:** ink line, no gradient fill, blue-grey volume bars, light grid. Direction comes
  from the ▲/▼ change text rather than the line color. Straight segments replace the
  spline, which can draw prices that never happened.
- **Portfolio:** four totals in one row, then the positions table, then the ledger. The
  allocation donut becomes ranked horizontal bars in ink, labelled with symbol and percent.
  They stay readable with many holdings and need no color palette.
- **Every state is restyled:** loading skeletons, "Updating" pill, empty states, errors,
  "Change unavailable", partial totals, toasts, the confirm dialog, dropdown and date
  picker. Partial-total and sample notices use an ink outline and text, not yellow.

## Phones (390px)

- Landing order: headline, actions, price and periods, chart, note, tables.
- Trade dots stay on the chart but their text labels are hidden, because they collide.
- The landing portfolio table drops "Average cost". The dashboard positions table keeps
  every column and scrolls inside its own region, as today.
- The page never scrolls sideways.

## How it is built

- **One source for CSS tokens:** new `app/static/css/tokens.css`, loaded by `base.html`
  and by both Dash apps through `external_stylesheets`. The duplicate `:root` blocks in
  `style.css` and `custom.css` go away.
- **One source for Python colors:** new `frontend/theme.py`, used by `charts.py`,
  `portfolio_tab.py` and the `theme-color` tag in `dashboard.py` (still the old blue).
  A test checks that its values match `tokens.css`.
- `app/services/landing_preview.py` gains the full-history path, period data and trade
  positions, and stays a set of pure functions over sample data.
- Component IDs, callback signatures and the class names used by tests or
  `stockwatch.js` stay the same. `fig.data[0]` stays the price line.
- `.cta-buttons` keeps its order: demo first, then register and log in.
- README screenshots are retaken at the end, since they still show the blue version.

## Done when

- The full test suite, `ruff check` and `ruff format --check` pass.
- New tests cover: tokens matching between CSS and Python; period starts and changes;
  trade positions; note links pointing at files that exist in the repo.
- Every page is checked in a browser at 1440, 1024 and 390px, including keyboard focus,
  empty, error and loading states, with no sideways scroll or console errors.
- No old palette values, Inter or IBM Plex Mono remain in `app/` or `frontend/`.

## Left to the builder

Exact spacing, hover treatments, the split of work into commits, and how the
allocation bars are marked up, provided the rules above hold.
