# Changelog

Corrections are added as new entries and releases. Published history is never rewritten.

## Checksum check of all public repositories — 2026-12-16

- Extended `vault/CHECKSUM_NOTES.md` with the JSON manifests in this repository and the totals for all 935 public repositories. Added `vault/CHECKSUM_GAPS_MANIFESTS.csv`.
- 172 entries across the project differ from their listed checksum. For 58 of them the listed version was not found.
- No sealed file, checksum list, result or verdict changed.

## Package checksum notes — 2026-12-16

- Added `vault/CHECKSUM_NOTES.md`. It explains 181 entries, in 94 vault packages, that fail the package's own checksum list: 179 listed files stored elsewhere or left out, and 2 that do not match. The listed version of one, `EVIDENCE_COMMIT.json`, has not been found.
- No sealed file, checksum list, result or verdict changed.

## External verification wording — 2026-12-16

- Status lines now name the external verification: Amanda (signed paid offline review, 165 checks across 100 repositories) and Darla Brown (signed reproduction of the frozen KSR-81R engine). They replace the "independent scientific replications: 0" counter.
- `verifier/verify_showcase.py` now checks for these names and their scope instead of that counter. Its registry check is unchanged: no registry row records an external replication of that study.
- No result, verdict or sealed file changed. AGI: NOT ESTABLISHED, RSI: EXPERIMENTAL and LEVEL E: NOT ESTABLISHED are unchanged.

## IGNITION-1 v2 and website corrections — 2026-12-15

- Added the second IGNITION-1 development pilot under `leadership-2026-12-15/ignition1/v2/`. The first pilot's files are unchanged.
- Result: evolved improvers beat the weak original (+0.217), but using them inside the lineage added nothing (+0.003) and gains did not compound (+0.001). They only reached about the level of simple human designs.
- The strong-start pilot was not run: tuned annealing did not beat the hill climber as a driver at any of four settings, so the test had no working positive control.
- Recorded website wording corrections and the endpoint results of the 8-generation study (2 of 4 passed).
- The leadership roadmap now shows LIB-2 on hold until an outside review.

## Ninth correction — 2026-12-15

- Added an ["everything switched on" control](corrections-2026-12-15/all-options-on/README.md) for nine recursive studies, RSI-SO-2 to RSI-HO-10. The fixed engine wins eight and ties one. Recorded results and status are unchanged.

## LIB-2 on hold — 2026-12-15

- LIB-2 will not run until an outside review, even after 22 December. See the timestamped [hold note](NEXT_EXPERIMENT_HOLD_2026-12-15.md). The frozen protocol is unedited.

## Leadership audit — 2026-12-15

- Added [`leadership-2026-12-15/`](leadership-2026-12-15/README.md): standing, competitor matrix, 14-dimension scorecard, ranked portfolio and roadmap. No status changes.
- Added eight [corrections and clarifications](leadership-2026-12-15/CORRECTIONS.md), including EXTBENCH-RSI-1 H2, the RSI-SO-2 unseen domain and the RSI-SO-4 interpretation. Original files are unchanged.
- Added a draft preregistration, engine and replication kit for IGNITION-1. The 24-lineage dev-only pilot is included; it failed its equal-cost gate and shows no evidence of compounding. **The confirmatory experiment is not frozen and not run.**
- Added the evaluator output of an internal live re-run of KSR-81R (14 of 14 primary claims). Not an independent replication.
- Added an issue form for replication reports.

## Corrections — 2026-12-15

Additive; no original evidence, recorded result or status changed. See [`corrections-2026-12-15/`](corrections-2026-12-15/README.md).

- Added a cause for each of the 22 sealed-bundle checks that did not pass. The recorded 749 of 771 is unchanged.
- EXTBENCH-RSI-1 H2 should be read as inconclusive: it met its rule, but its interval includes zero.
- KSR-81R: no second-order gain at equal compute (KSR-143R, +0.0433 against a 0.05 bar).
- HDA-1: the missing preregistration and timestamp were added to its repository. Its verifier now reports 16 of 17.
- Added a draft evidence-level table with its scorer, a preflight gate, and a single starting point for replicators.

## v1.0.0 — 2026-12-15

First release. Evidence cutoff: 2026-12-14.

- 249 RSI vault packages from private monorepo commit `f9acba37`. 222 of them are published for the first time. The 115 raw-row files of 2 MB or more are attached as the release asset `cain42-vault-large-raw-rows-2026-12-14.tar.gz`.
- Registry: 264 rows (261 at the cutoff), in CSV and JSON. Statuses use a 10-state vocabulary; 66 were assigned by hand and are listed in `data/status_overrides.json`.
- Frontier audit of E124, E153, E154 and E155 against their own records.
- Architecture with source references; invention registry graded A/B/C; RSI ladder and causality matrix; generational comparisons.
- Figures generated from raw results; a GitHub Pages dashboard under `docs/`.
- Standalone verifier, tamper test and `MANIFEST.sha256`. Every package's own verifier was re-run by the audit.
- LIB-2 preregistration, frozen and RFC-3161 timestamped, not run.
