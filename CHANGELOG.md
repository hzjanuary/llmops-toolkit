# Changelog

## Unreleased

- Normalize offline lexical input to NFC before tokenization so canonically
  equivalent Vietnamese text matches without stripping accents. The method is
  now lexical_subset_heuristic_nfc_v2; raw dataset hashes and live judging
  are unchanged.

## 0.1.1 — LLMOps Toolkit Source Preview

Published December 8, 2026 as a [source-only GitHub prerelease](https://github.com/hzjanuary/llmops-toolkit/releases/tag/v0.1.1), with GitHub-generated source ZIP and tar.gz only. See [project release notes](docs/releases/v0.1.1.md).

- Rename current product/package/CLI to LLMOps Toolkit / llmops-toolkit.
- Prefer LLMOPS_DB_PATH/PROXY_TOKEN/SCAN_TOKEN; preserve deprecated RAGOPS_*
  aliases, reject conflicting pairs before I/O and redact credential diagnostics.
- Intentionally keep ragops_harness.sqlite3 as the default filename; no automatic
  database rename/move or schema/data change.
- Retire generic workflow templates/docs/decisions and obsolete installer/task
  attachments; preserve their blob hashes/Git history and all product evidence.
- Document the actual independent Rust development and maintenance workflow;
  keep active verification scripts, MIT and dependency obligations unchanged.
- Update locked serde_json to 1.0.157, url to 2.5.9, and bundled SQLite via
  rusqlite 0.41.1 and libsqlite3-sys 0.39.1. Preserve nullable counters and
  reject invalid negative values when reading report rows.
- Update transitive pin-project-lite to 0.2.19; upstream yanked the former
  0.2.17 release due to a bug fixed in 0.2.19.
- Preserve the original v0.1.0 annotated tag, release notes and source identity.

## 0.1.0 — Initial RAGOps Harness Source Preview

Prepared for the owner-authorized source-only GitHub pre-release. The actual
release metadata records publication time, annotated tag and verified main SHA.

- Loopback/owner-auth/provider gates and text/resource budgets.
- Additive SQLite attempt receipts, preserved legacy data, nullable estimates
  with exact-model provenance, metadata privacy and non-overwriting backups.
- Offline heuristic RAG evaluation and scanner defaults; separately gated live
  judge and exact authorized targets; no streaming or certification claims.
- Supervised TTY/headless operation and graceful SIGINT/SIGTERM shutdown.
- Owner-confirmed MIT grant: Copyright (c) 2026 Hoang Nguyen; separate dependency
  obligations and file-level provenance records.
- Retired unused nested Hello World crate and root historical task; preserved
  exact task/installer/inventory snapshots, stories, decisions and test evidence.
- Pinned source CI, legal/dependency/history-secret/private-path gates,
  reproducible Git archives, ZIP/tar verifier and clean archive builds.

Breaking prototype changes: no automatic .env loading or no-argument serving;
strict text-only request fields and model policy; no SAFE/VULNERABLE claims;
unknown cost is null and legacy estimates are excluded from the new subtotal.
No executable/package/image/deployment publication is part of this release.
