"""One set of colors: tokens.css for pages, frontend.theme for Plotly."""

import re
from pathlib import Path

from frontend import theme

ROOT = Path(__file__).resolve().parent.parent
TOKENS = ROOT / "app/static/css/tokens.css"
# Colors and fonts of the retired dark theme
OLD = re.compile(
    r"#(?:121310|1B1D18|24271F|151712|34382E|505746|F2EFE5|C4C5B8|A1A693|2FBF71|FF6B66|FF7A75"
    r"|F5C451|E4A47C|F0BA97|0B0F17|221E12|FBBF24)\b|IBM Plex|IBM\+Plex|\bInter\b['\":]"
    r"|rgba\((?:47, 191|255, 107|245, 196|228, 164|161, 166|27, 29|21, 23|251, 191|80, 87)",
    re.IGNORECASE,
)


def test_python_and_css_tokens_match():
    css = dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6});", TOKENS.read_text()))
    names = {"paper", "sheet", "ink", "ink-2", "ink-3", "grid", "mark", "gain", "loss"}
    assert set(css) == names
    for name, value in css.items():
        assert getattr(theme, name.upper().replace("-", "_")) == value


def test_no_old_palette_or_fonts_remain():
    files = [
        path
        for folder in ("app", "frontend")
        for path in (ROOT / folder).rglob("*")
        if path.suffix in {".css", ".html", ".py", ".js", ".svg"}
    ]
    assert not [str(p.relative_to(ROOT)) for p in files if OLD.search(p.read_text())]


def test_only_the_token_file_defines_tokens():
    for path in ("app/static/css/style.css", "frontend/assets/custom.css"):
        css = (ROOT / path).read_text()
        assert not re.search(r"--(paper|sheet|ink|grid|mark|gain|loss)[a-z0-9-]*:", css)


def test_every_page_loads_the_token_file_without_login(client):
    for page in ("/", "/auth/login", "/demo/"):
        assert "/static/css/tokens.css" in client.get(page).get_data(as_text=True)
    assert client.get("/static/css/tokens.css").status_code == 200


def test_empty_chart_does_not_say_where_search_is():
    # Search sits beside the chart on wide screens and above it on phones
    source = (ROOT / "frontend" / "dashboard.py").read_text()
    assert "Search for a symbol like AAPL to see its chart." in source
    assert "AAPL above" not in source
