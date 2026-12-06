"""Theme and constants shared by the interface."""
from rich.theme import Theme

APP_NAME = "MATRIX CALCULATOR"
TAGLINE = "Professional Linear Algebra"
VERSION = "0.1.0"

DEFAULT_PRECISION = 6
MAX_DIM = 10  # largest rows/cols accepted at the input prompt
PANEL_WIDTH = 64

THEME = Theme({
    "title": "bold cyan",
    "accent": "cyan",
    "muted": "dim",
    "ok": "bold green",
    "error": "bold red",
    "prompt": "bold cyan",
})