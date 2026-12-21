"""Colors and font for Plotly figures and the browser bar.

Plotly can't read CSS variables, so these repeat app/static/css/tokens.css;
tests/test_theme.py keeps the two equal.
"""

PAPER = "#E8EDF1"
SHEET = "#FFFFFF"
INK = "#16243A"
INK_2 = "#44536A"
INK_3 = "#5B6A80"
GRID = "#C3D0DB"
MARK = "#FFD84D"
GAIN = "#0A7043"
LOSS = "#B4232C"

# Figures only: volume sits behind the price line, quieter than any text
VOLUME = "#8FA1B3"

FONT = "Archivo, system-ui, sans-serif"
FONT_URL = (
    "https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..700&display=swap"
)
