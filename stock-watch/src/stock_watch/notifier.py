import subprocess
from collections.abc import Callable

# Title and message arrive as argv items, never spliced into the AppleScript
# source, so quotes or "end run" in an error message cannot change the script.
_SCRIPT = ("on run argv", "display notification (item 2 of argv) with title (item 1 of argv)", "end run")


class MacNotifier:
    """Shows a macOS notification through osascript."""

    def __init__(self, run: Callable[..., object] = subprocess.run):
        self._run = run

    def notify(self, title: str, message: str) -> None:
        args = ["/usr/bin/osascript"]
        for line in _SCRIPT:
            args += ["-e", line]
        self._run([*args, title, message], check=True, timeout=10, capture_output=True)
