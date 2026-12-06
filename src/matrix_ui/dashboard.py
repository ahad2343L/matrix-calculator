"""Application header."""
from rich import box
from rich.align import Align
from rich.console import Group
from rich.panel import Panel
from rich.text import Text

from .styles import APP_NAME, PANEL_WIDTH, TAGLINE, VERSION


def render_dashboard() -> Panel:
    body = Group(
        Align.center(Text(APP_NAME, style="title")),
        Align.center(Text(TAGLINE, style="accent")),
        Align.center(Text(f"Version {VERSION}", style="muted")),
        Text(),
        Text("Welcome! Create matrices, run operations, and see clear results.",
             justify="center"),
    )
    return Panel(body, box=box.DOUBLE, border_style="accent",
                 padding=(1, 2), width=PANEL_WIDTH)