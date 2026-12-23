# Master Operations & Maintenance Checklist — FAJU85/AI_Rule_Learning

Overall Status: [ ] GREEN | [ ] DEGRADED | [ ] INCIDENT (P0/P1)

How this maps to automation:

- **Daily, automated** — `.github/workflows/daily-ops.yml` (06:00 UTC /
  09:00 Asia/Riyadh, plus manual dispatch): Python 3.11–3.13 matrix,
  `mcp>=1.0.0,<2.0.0` constraint, Ruff, MCP package tests, wheel build +
  CLI smoke (`--help`, `status`, `sync --dry-run` in an isolated HOME),
  repo hygiene / marker / injection / secret scan, `pip-audit` + SBOM of
  the shipped package, Gitleaks, actionlint. Failures open or update one
  `daily-check-failure` issue; GREEN days only log.
- **On push / pull request, automated** — `ci.yml` (Ruff, mypy, root +
  MCP tests, Markdown/commit lint) and `security.yml` (Gitleaks, npm
  audit; also weekly on Mondays).
- **Daily / weekly, manual** — the items below marked _(daily)_ or
  _(weekly)_ that automation cannot judge. Everything else is covered by
  the workflows above; check the run/issue instead of redoing it by hand.

## 1. Session Ingestion, Sync Pipeline & OS Scheduler

- [ ] _(daily)_ Dry-run: `ai-rule-learning sync --dry-run` exits 0 with no
      traceback (automated in daily-ops with an isolated HOME; also check
      on the real machine where sessions live).
- [ ] _(daily)_ Log audit: `sync.log` has no failed JSONL parses, UTF-8
      decoding errors, malformed timestamps, or truncated lines.
- [ ] _(weekly)_ Source directories still exist and match current agent
      tool versions (no silent path migrations after agent updates).
- [ ] _(weekly)_ `processed.jsonl` / `processed_ids.txt` valid, readable,
      no duplicate/corrupted lines.
- [ ] _(weekly)_ Idempotency: sync twice on the same window appends zero
      duplicates to `rules.jsonl`, `memory.jsonl`, `processed.jsonl`.
- [ ] _(daily)_ OS scheduler (cron / LaunchAgent / systemd timer) ran in
      its SLA window and exited 0.
- [ ] _(weekly)_ No stale lockfiles; concurrent manual + scheduled sync
      cannot corrupt JSONL appends.
- [ ] _(weekly)_ Log rotation / disk usage within bounds.

## 2. Rules, Memory & Skills Lifecycle (Data Quality)

- [ ] _(daily)_ `ai-rule-learning status`: record active / pending /
      archived / rejected counts; flag pending items older than 7 days.
- [ ] _(weekly)_ `analyze` + `review_rule_health`: review low-confidence,
      high-rejection, or negative-trend rules.
- [ ] _(weekly)_ `suggest_duplicate_rules`: merge overlaps, resolve
      contradictions.
- [ ] _(weekly)_ Prune rules past `STALE_DAYS = 90` with no recent hits.
- [ ] _(weekly)_ Schema: every `rules.jsonl` / `memory.jsonl` record has
      required keys, valid types/timestamps, no null identifiers.
- [ ] _(weekly)_ Generated `skills/` files: valid structure, no orphaned
      temp files or broken references.
- [ ] _(weekly)_ `record_feedback` writes persist and move health scores.
- [ ] _(weekly)_ Backup snapshot of `rules.jsonl`, `memory.jsonl`,
      `consent.json` exists before any bulk merge/prune/migration.

## 3. Agent Config Injection & Compatibility

- [ ] _(daily, automated)_ Injection markers paired and intact in
      `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.windsurfrules`,
      `.github/copilot-instructions.md`, `.codex/instructions.md`,
      `.cursor/rules/`, `.windsurf/` (whichever exist).
- [ ] _(weekly)_ Manual instructions outside the markers untouched after
      sync/inject.
- [ ] _(weekly)_ Injected-block size per target within context budget.
- [ ] _(daily, automated)_ No unclosed code fences; valid UTF-8, no BOM,
      consistent line endings.
- [ ] _(weekly)_ Upstream format drift: Claude Code / Cursor / Windsurf /
      Copilot / Codex instruction-file paths, frontmatter, size limits.

## 4. Backend, MCP Server & Tool Handlers

- [ ] _(weekly)_ MCP server boots, `initialize` handshake clean, no stderr
      warnings or hangs.
- [ ] _(weekly)_ `list_tools` / `list_resources` schemas accurate.
- [ ] _(weekly)_ Smoke: `sync_sessions`, `merge_rules`, `record_feedback`,
      read/query tools return expected structures.
- [ ] _(weekly)_ Malformed JSON-RPC, missing files, invalid IDs return
      structured MCP errors, never crash the server.
- [ ] _(weekly)_ Latency/memory: `sync`, `analyze`,
      `suggest_duplicate_rules` within 2× baseline; parsing/dedupe bounded
      (streaming, not unbounded JSONL in RAM).
- [ ] _(weekly)_ Atomic writes (temp file + rename) for critical files.
- [ ] _(weekly)_ Optional remote/LLM/HF calls respect backoff, timeouts,
      retry caps.

## 5. Security, Privacy & Local-First Guarantees

- [ ] _(daily, automated)_ No tracked `.env`, logs, databases, or build
      artifacts; no secret shapes (`hf_…`, `sk-…`, `ghp_…`) in shipped
      rule/skill/data content; Gitleaks clean over full history.
- [ ] _(daily, automated)_ Injection patterns absent from shipped
      rule/skill/data content (tests are excluded — they contain attack
      strings on purpose). Manual review still applies to newly ingested
      rule text before approval.
- [ ] _(weekly)_ `scrub_pii` on newly ingested sessions/rules: zero leaked
      keys, tokens, passwords, emails, sensitive local paths.
- [ ] _(weekly)_ CLI/MCP path arguments cannot traverse outside approved
      storage/target directories.
- [ ] _(weekly)_ Local data files owner-only (0600 files / 0700 dirs).
- [ ] _(daily, automated + manual)_ `ARL_CONTRIBUTE` / `consent.json`
      reflect explicit consent, default off; zero outbound traffic in
      strict local-first mode.
- [ ] _(weekly)_ `.gitignore` covers runtime state, logs, tokens, `.env`.

## 6. Optional Remote Sync & Hugging Face Integration

Mark N/A if running strictly local-first. The workflow job runs only when
dispatched with `run_optional_hf_checks` or repo variable
`ARL_HF_CHECK_ENABLED=true`.

- [ ] _(weekly)_ `HF_TOKEN` valid, least-privilege, not near expiry.
- [ ] _(weekly)_ `ARL_DATASET` push/pull succeeds, no schema mismatch or
      partial uploads.
- [ ] _(weekly)_ HF Space smoke endpoint returns HTTP 200, sane latency.
- [ ] _(weekly)_ Webhooks healthy; rollback target deployable.
- [ ] _(weekly)_ Every remotely pushed record passed `scrub_pii` +
      explicit consent.

## 7. Dependencies, Packaging & Supply Chain

- [ ] _(daily, automated)_ `mcp>=1.0.0,<2.0.0` satisfied; watch breaking
      1.x minors.
- [ ] _(daily, automated)_ Python 3.11 / 3.12 / 3.13 matrix green
      (`requires-python >=3.11`; 3.10 is not supported).
- [ ] _(daily, automated)_ `pip-audit` clean for shipped deps; triage
      Critical/High within 24 hours.
- [ ] _(weekly)_ Remove unused/bloated deps from `mcp/pyproject.toml` and
      `requirements.txt`.
- [ ] _(daily, automated)_ Editable install and clean wheel both expose
      the `ai-rule-learning` CLI.
- [ ] _(daily, automated)_ SBOM artifact generated from the installed
      package environment; check drift against `mcp/pyproject.toml`.

## 8. CI/CD, Testing & Code Quality

- [ ] _(daily)_ Review the `daily-ops.yml` run and any
      `daily-check-failure` issue; `ci.yml` / `security.yml` on push/PR.
- [ ] _(daily, automated)_ `ruff check .` and `ruff format --check .`
      pass (root Ruff config currently excludes `mcp/`, `space/`,
      `study/`).
- [ ] _(daily, automated)_ Gitleaks + actionlint pass.
- [ ] _(weekly)_ `pytest` non-flaky; regression test added for every bug
      fixed during ops triage.
- [ ] _(weekly)_ Actions on supported majors, no deprecation warnings
      (repo currently uses `actions/checkout@v6`,
      `actions/setup-python@v6`).

## 9. Repository Governance, Documentation & Release Readiness

- [ ] _(daily)_ Triage new issues/PRs/security mail; tag P0–P3, assign.
- [ ] _(weekly)_ CLI/README parity: documented flags (`sync`, `status`,
      `install-cron`, …) and MCP tool names match implementation.
- [ ] _(weekly)_ Semver bump, `CHANGELOG.md`, git tag aligned before any
      PyPI publish.
- [ ] _(weekly)_ Record new edge cases (OS quirks, agent path changes,
      encoding issues) in docs/runbook.
