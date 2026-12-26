"""Storage directories and sensitive files must be owner-only (0700 / 0600).

Local storage under ~/.ai-rule-learning holds learned rules, the active-rules
selection and explicit consent records. On a shared host these must not be
world-readable. Regression: an audit found the directory at 0755 and
consent.json / active_rules.json at 0644.
"""

from __future__ import annotations

import os
import stat
from pathlib import Path

import pytest

posix_only = pytest.mark.skipif(os.name != "posix", reason="POSIX permission model only")


def _mode(p: Path) -> int:
    return stat.S_IMODE(p.stat().st_mode)


@posix_only
def test_ensure_dir_is_owner_only(tmp_path):
    from ai_rule_learning_mcp import store

    d = tmp_path / "store"
    store._ensure_dir(d)

    assert _mode(d) == 0o700


@posix_only
def test_ensure_dir_heals_preexisting_loose_perms(tmp_path):
    from ai_rule_learning_mcp import store

    d = tmp_path / "store"
    d.mkdir()
    # chmod explicitly: mkdir(mode=...) is masked by the process umask, so under
    # a restrictive umask (e.g. 0o077) the start state would not be 0o755.
    os.chmod(d, 0o755)
    assert _mode(d) == 0o755

    store._ensure_dir(d)

    assert _mode(d) == 0o700


@posix_only
def test_secure_file_perms_sets_0600(tmp_path):
    from ai_rule_learning_mcp import store

    f = tmp_path / "secret.json"
    f.write_text("{}", encoding="utf-8")
    os.chmod(f, 0o644)

    store.secure_file_perms(f)

    assert _mode(f) == 0o600


@posix_only
def test_record_consent_hardens_dir_and_file(tmp_path, monkeypatch):
    # Resolve ~ to the temp dir so both the consent file and its home-copy stay here.
    monkeypatch.setenv("HOME", str(tmp_path))

    from ai_rule_learning_mcp import community

    community.record_consent("ARL_CONTRIBUTE=true")

    consent = tmp_path / ".ai-rule-learning" / "consent.json"
    assert consent.exists()
    assert _mode(consent.parent) == 0o700
    assert _mode(consent) == 0o600
