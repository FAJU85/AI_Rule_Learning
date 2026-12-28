"""CLI dry-run behavior for commands that would otherwise write files."""

from __future__ import annotations

import pytest


@pytest.fixture()
def store_dir(tmp_path, monkeypatch):
    d = tmp_path / "store"
    d.mkdir()
    monkeypatch.setattr("ai_rule_learning_mcp.store.LOCAL_DIR", d)
    return d


def test_memory_add_dry_run_does_not_write(store_dir, capsys):
    from ai_rule_learning_mcp.cli import cmd_memory
    from ai_rule_learning_mcp.memory import load_memory

    cmd_memory(["add", "preference", "Always use type hints", "--dry-run"])

    out = capsys.readouterr().out
    assert "Dry run" in out
    assert "Always use type hints" in out
    assert load_memory() == []


def test_memory_clear_dry_run_does_not_clear(store_dir, capsys):
    from ai_rule_learning_mcp.cli import cmd_memory
    from ai_rule_learning_mcp.memory import add_memory
    from ai_rule_learning_mcp.memory import load_memory

    add_memory("preference", "Keep tests focused")
    cmd_memory(["clear", "--dry-run"])

    out = capsys.readouterr().out
    assert "Dry run" in out
    assert "would clear 1 memory entries" in out
    assert len(load_memory()) == 1


def test_clear_dry_run_does_not_call_injector(monkeypatch, capsys):
    from ai_rule_learning_mcp import cli

    called = False

    def _remove_rules_all():
        nonlocal called
        called = True
        return ["Claude Code"]

    monkeypatch.setattr("ai_rule_learning_mcp.injector.remove_rules_all", _remove_rules_all)

    cli.cmd_clear(["--dry-run"])

    out = capsys.readouterr().out
    assert "Dry run" in out
    assert not called


def test_sync_dry_run_no_paths_is_noop_success(monkeypatch, capsys):
    """`sync --dry-run` with no session paths is a no-op that exits 0, not an error.

    Regression: the daily-ops CLI check ran `ai-rule-learning sync --dry-run` in a
    fresh HOME with no sessions and the command exited 1, failing CI on every
    Python version. A dry run with nothing to inspect must succeed.
    """
    from ai_rule_learning_mcp import cli

    monkeypatch.setattr("ai_rule_learning_mcp.cli._default_session_paths", lambda: [])

    # Must not raise SystemExit.
    cli.cmd_sync(["--dry-run"])

    out = capsys.readouterr().out
    assert "Dry run" in out
    assert "no session paths" in out.lower()


def test_sync_no_paths_without_dry_run_still_errors(monkeypatch):
    """A real (non-dry-run) sync with no session paths must still exit non-zero.

    Guards that the dry-run no-op does not mask genuine misconfiguration.
    """
    from ai_rule_learning_mcp import cli

    monkeypatch.setattr("ai_rule_learning_mcp.cli._default_session_paths", lambda: [])

    with pytest.raises(SystemExit) as exc:
        cli.cmd_sync([])

    assert exc.value.code == 1


def test_scheduler_install_dry_run_does_not_call_scheduler(monkeypatch, capsys):
    from ai_rule_learning_mcp import cli

    called = False

    def _install():
        nonlocal called
        called = True
        return "installed"

    monkeypatch.setattr("ai_rule_learning_mcp.scheduler.install", _install)

    cli.cmd_install_cron(["--dry-run"])

    out = capsys.readouterr().out
    assert "Dry run" in out
    assert not called
