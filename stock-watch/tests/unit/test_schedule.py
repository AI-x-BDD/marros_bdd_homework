import plistlib
from pathlib import Path

from stock_watch.schedule import COLLECTION_TIMES, LABEL, install_launch_agent, render_launch_agent


def _render(**overrides):
    options = {
        "python": Path("/repo/stock-watch/.venv/bin/python"),
        "working_directory": Path("/repo/stock-watch"),
        "log_directory": Path("/Users/me/Library/Logs/stock-watch"),
        "database_url": None,
    }
    return plistlib.loads(render_launch_agent(**{**options, **overrides}))


def test_collects_after_the_close_and_again_the_next_morning():
    assert COLLECTION_TIMES == ((18, 0), (8, 30))
    assert _render()["StartCalendarInterval"] == [{"Hour": 18, "Minute": 0}, {"Hour": 8, "Minute": 30}]


def test_runs_the_collect_command_with_the_virtualenv_python():
    agent = _render()
    assert agent["Label"] == LABEL
    assert agent["ProgramArguments"] == ["/repo/stock-watch/.venv/bin/python", "-m", "stock_watch", "collect"]
    assert agent["WorkingDirectory"] == "/repo/stock-watch"


def test_writes_output_to_a_log_file():
    agent = _render()
    assert agent["StandardOutPath"] == "/Users/me/Library/Logs/stock-watch/collect.log"
    assert agent["StandardErrorPath"] == "/Users/me/Library/Logs/stock-watch/collect.log"


def test_passes_a_database_url_only_when_given():
    assert "EnvironmentVariables" not in _render()
    agent = _render(database_url="postgresql:///other")
    assert agent["EnvironmentVariables"] == {"STOCK_WATCH_DATABASE_URL": "postgresql:///other"}


def test_install_writes_the_agent_and_reloads_it(tmp_path):
    calls = []
    plist = render_launch_agent(
        python=Path("/p"), working_directory=Path("/w"), log_directory=tmp_path / "logs", database_url=None
    )

    path = install_launch_agent(
        plist,
        agents_directory=tmp_path / "LaunchAgents",
        log_directory=tmp_path / "logs",
        uid=501,
        run=lambda args, **options: calls.append((args, options)),
    )

    assert path == tmp_path / "LaunchAgents" / f"{LABEL}.plist"
    assert path.read_bytes() == plist
    assert (tmp_path / "logs").is_dir()
    assert calls == [
        (["launchctl", "bootout", f"gui/501/{LABEL}"], {"check": False, "capture_output": True}),
        (["launchctl", "bootstrap", "gui/501", str(path)], {"check": True, "capture_output": True}),
    ]
