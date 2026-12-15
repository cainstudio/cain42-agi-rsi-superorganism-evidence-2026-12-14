# Changelog

Corrections are added as new entries and releases. Published history is never rewritten.

## v1.0.0 — 2026-12-15

First release. Evidence cutoff: 2026-12-14.

- 249 RSI vault packages from private monorepo commit `f9acba37`. 222 of them are published for the first time. The 115 raw-row files of 2 MB or more are attached as the release asset `cain42-vault-large-raw-rows-2026-12-14.tar.gz`.
- Registry: 264 rows (261 at the cutoff), in CSV and JSON. Statuses use a 10-state vocabulary; 66 were assigned by hand and are listed in `data/status_overrides.json`.
- Frontier audit of E124, E153, E154 and E155 against their own records.
- Architecture with source references; invention registry graded A/B/C; RSI ladder and causality matrix; generational comparisons.
- Figures generated from raw results; a GitHub Pages dashboard under `docs/`.
- Standalone verifier, tamper test and `MANIFEST.sha256`. Every package's own verifier was re-run by the audit.
- LIB-2 preregistration, frozen and RFC-3161 timestamped, not run.
