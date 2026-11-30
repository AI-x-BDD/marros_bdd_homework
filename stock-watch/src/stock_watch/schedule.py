import plistlib
import subprocess
from collections.abc import Callable
from pathlib import Path

LABEL = "local.stock-watch.collect-tpex-quotes"
# TPEx publishes no update time for this dataset (checked 2026-12-01), so it
# is collected after the close and again before the next open; the second run
# also picks up corrections. Revisit with the Last-Modified values in collection_runs.
COLLECTION_TIMES = ((18, 0), (8, 30))


def render_launch_agent(
    *, python: Path, working_directory: Path, log_directory: Path, database_url: str | None
) -> bytes:
    """Build the launchd agent; launchd runs a missed time when the Mac wakes up."""
    log_file = str(log_directory / "collect.log")
    agent = {
        "Label": LABEL,
        "ProgramArguments": [str(python), "-m", "stock_watch", "collect"],
        "WorkingDirectory": str(working_directory),
        "StartCalendarInterval": [{"Hour": hour, "Minute": minute} for hour, minute in COLLECTION_TIMES],
        "StandardOutPath": log_file,
        "StandardErrorPath": log_file,
    }
    if database_url:
        agent["EnvironmentVariables"] = {"STOCK_WATCH_DATABASE_URL": database_url}
    return plistlib.dumps(agent)


def install_launch_agent(
    plist: bytes,
    *,
    agents_directory: Path,
    log_directory: Path,
    uid: int,
    run: Callable[..., object] = subprocess.run,
) -> Path:
    """Write the agent into the user's LaunchAgents and (re)load it."""
    agents_directory.mkdir(parents=True, exist_ok=True)
    log_directory.mkdir(parents=True, exist_ok=True)
    path = agents_directory / f"{LABEL}.plist"
    path.write_bytes(plist)
    # bootout fails when the agent is not loaded yet; that is expected.
    run(["launchctl", "bootout", f"gui/{uid}/{LABEL}"], check=False, capture_output=True)
    run(["launchctl", "bootstrap", f"gui/{uid}", str(path)], check=True, capture_output=True)
    return path
