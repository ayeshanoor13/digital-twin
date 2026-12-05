import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

FACES = {
    "IDLE":      ("( • _ • )", "cyan",    "IDLE — Ready for /v or text"),
    "LISTENING": ("( ◉ ◡ ◉ )", "green",   "LISTENING — Speak into mic..."),
    "THINKING":  ("( ◔ _ ◔ )", "yellow",  "THINKING — Generating reply..."),
    "SPEAKING":  ("( ◕ 〇 ◕ )", "magenta", "SPEAKING — Voice output active..."),
}


def show_avatar(state: str, subtitle: str = ""):
    """Renders the Digital Twin status face directly inside the PowerShell terminal."""
    face, color, default_label = FACES.get(state.upper(), FACES["IDLE"])
    label = subtitle if subtitle else default_label

    body = Text()
    body.append(f"   {face}   ", style=f"bold {color}")
    body.append(f"│  {label}", style=f"bold white")

    console.print(Panel(body, border_style=color, expand=False, padding=(0, 1)))
