# Public evidence index: the CAIN-42 ecosystem

## GitHub: github.com/cainstudio (user account)

There are **910 public repositories**. All were created between 2026-12-03 and 2026-12-15, as a bulk publication of earlier sealed work. The audit fetched every README; the per-repository table is [data/public_repositories.csv](data/public_repositories.csv).

| Check across all 910 READMEs | Result |
|---|---:|
| Carry the status line "AGI: NOT ESTABLISHED" | 905 |
| State a non-zero number of external replications | **0** |
| Phrases flagged as overclaims (AGI achieved, Level E reached, superintelligence, "world's first") | **0** |
| Created after the cutoff | 4 (`cain42-rsi-lineage1-2026-12-14`, `…lineage2-2026-12-15`, `…lineage3-2026-12-15`, `…post-lineage3-forensics-2026-12-15`) |
| Pushed after the cutoff | 5 (the 4 above + `cain-42-agi-rsi-portal`) |

The keyword scan is a screen, not a proof: it found no matches for the listed phrases.

### Key repositories

| Repository | What it holds | Audit verifier run |
|---|---|---|
| [CAIN-42-Superorganism](https://github.com/cainstudio/CAIN-42-Superorganism) | Main project page, discussions | — |
| [cain-42-master-evidence](https://github.com/cainstudio/cain-42-master-evidence) | Index of 54 Dec 13–14 RSI studies (HEAD `c05c19e`, 2026-12-14T03:28Z) | — |
| [cain42-hda1-stream-v2-rsi-evidence](https://github.com/cainstudio/cain42-hda1-stream-v2-rsi-evidence) | HDA-1, Stream V2, primitive inventor, RSI-SO-1 | 15/16 (one check needs the private source tree) |
| [cain42-meta-evolution-rsi-so2-so3](https://github.com/cainstudio/cain42-meta-evolution-rsi-so2-so3) | RSI-SO-2, RSI-SO-3, five-domain transfer | **PASS 17/17** |
| [cain-42-study-e155-superorganism-test](https://github.com/cainstudio/cain-42-study-e155-superorganism-test) | E155 sealed bundle | **PASS** |
| [cain-42-study-e154-claude-research-phase1](https://github.com/cainstudio/cain-42-study-e154-claude-research-phase1) | E154 sealed bundle | **PASS** |
| [cain-42-long-horizon-missions](https://github.com/cainstudio/cain-42-long-horizon-missions) | 3 unsealed long-horizon records | PARTIAL ×3 |
| [cain42-rsi-bench-lineage1-2026-12-14](https://github.com/cainstudio/cain42-rsi-bench-lineage1-2026-12-14), [cain42-rsi-lineage1-stage2b-2026-12-14](https://github.com/cainstudio/cain42-rsi-lineage1-stage2b-2026-12-14) | LINEAGE-1 bench and Stage 2b | — |
| [cain-42-rsi-negatives](https://github.com/cainstudio/cain-42-rsi-negatives) | Earlier negative-results archive | — |
| [cain42-external-replication-kit-2026-12-14](https://github.com/cainstudio/cain42-external-replication-kit-2026-12-14) | Replication kit (no outside run recorded) | — |
| [cain-42-ksr-open-ended-rsi](https://github.com/cainstudio/cain-42-ksr-open-ended-rsi) | KSR line, including KSR-25L and KSR-28 sealed long-horizon memory RSI | — |

## Hugging Face: huggingface.co/vicentenoriega

| Dataset | Last modified |
|---|---|
| [cain-42-evidence](https://huggingface.co/datasets/vicentenoriega/cain-42-evidence) | 2026-12-09 |
| [cain43-ksr96](https://huggingface.co/datasets/vicentenoriega/cain43-ksr96), [cain43-ksr107](https://huggingface.co/datasets/vicentenoriega/cain43-ksr107), [cain43-ksr109](https://huggingface.co/datasets/vicentenoriega/cain43-ksr109) | 2026-12-08 |
| [cain42-rsi-2026-12-12](https://huggingface.co/datasets/vicentenoriega/cain42-rsi-2026-12-12) | 2026-12-11 |
| [cain42-meta-evolution-2026-12-12](https://huggingface.co/datasets/vicentenoriega/cain42-meta-evolution-2026-12-12) (includes vault packages HO-6, HO-7) | 2026-12-12 |
| [cain42-rsi-line-evidence-2026-12-13](https://huggingface.co/datasets/vicentenoriega/cain42-rsi-line-evidence-2026-12-13) (includes 17 vault packages: HO-57 … HO-63, LFS-1/2/3, PGI-1/2/3/4R, SEQ-2/3) | 2026-12-13 |
| [cain42-v8-repro-prim2-xcomp1](https://huggingface.co/datasets/vicentenoriega/cain42-v8-repro-prim2-xcomp1), [cain42-v8-repro-reliability](https://huggingface.co/datasets/vicentenoriega/cain42-v8-repro-reliability) | 2026-12-13 |
| [cain42-master-evidence](https://huggingface.co/datasets/vicentenoriega/cain42-master-evidence) | 2026-12-14 |

Spaces: [CAIN-42](https://huggingface.co/spaces/vicentenoriega/CAIN-42), [cain42-rsi-papers](https://huggingface.co/spaces/vicentenoriega/cain42-rsi-papers), [cain42-rsi](https://huggingface.co/spaces/vicentenoriega/cain42-rsi), [cain42-meta-evolution](https://huggingface.co/spaces/vicentenoriega/cain42-meta-evolution).

## Websites

| Site | Role | Audit observation (2026-12-15) |
|---|---|---|
| [cainstudio.online](https://cainstudio.online) | CAIN Studio lab / platform | HTTP 200. `/e124/api/mission` serves the E124 summary (copy in [data/sources/](data/sources/)) |
| [mcpgate.online](https://mcpgate.online) | MCPGate product | Not exercised by the audit |
| [clawx.click](https://clawx.click) / [agi-evidence-index.html](https://clawx.click/agi-evidence-index.html) | ClawX and the public evidence index | Page hash in [data/sources/](data/sources/). E124 live bundle `VERIFY.py` **FAIL** |

## This release

- **Registry:** [EXPERIMENT_REGISTRY.csv](EXPERIMENT_REGISTRY.csv) / [.json](EXPERIMENT_REGISTRY.json), 264 rows.
- **E/KSR bundle index:** [data/public_eline_ksr_bundles.tsv](data/public_eline_ksr_bundles.tsv), 449 dated ids. These are indexed only; this audit did not re-grade them one by one.
- **Vault:** [vault/](vault/), 249 packages.
