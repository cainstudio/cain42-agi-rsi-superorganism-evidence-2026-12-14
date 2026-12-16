# Why some checksum lists here do not pass in full

Added 16 December 2026. Nothing inside the packages was changed.

We checked every `SHA256SUMS.txt` at the top of a package in this folder: 226 lists covering 2,481 files. **2,300 files match.** The other 181, in 94 packages, are explained here.

| Files | What happened | Can you still check them? |
|---|---|---|
| 106 data files | Too large for the repository, so they are in the [release download](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/releases/tag/v1.0.0) | Yes. All 106 are in it and match their listed hashes |
| 61 public signing keys | Listed, but not stored in that package | Yes. The identical key is elsewhere in this folder (see below) |
| 4 public signing keys | Listed, but not in this repository | Yes. Each is in another public CAIN-42 repository and matches its listed hash (see below) |
| 8 compiled Python files (`.pyc`) | Build by-products of `CAIN42_RSI_RESID3_2026-12-13` | No, and they are not evidence |
| 2 publication records | Present, but **do not match** their listed hashes | One yes, from its earlier version; **one no** (see below) |

## The large data files
Download `cain42-vault-large-raw-rows-2026-12-14.tar.gz` from the release, then unpack it from the top of this repository:

```bash
tar -xzf cain42-vault-large-raw-rows-2026-12-14.tar.gz -C vault/
```

[LARGE_FILES.tsv](LARGE_FILES.tsv) lists all 115 files in the download. We checked each one against it: 115 of 115 match.

## The two files that do not match
Both are in `CAIN42_RSI_2026-12-12`. They are records about publishing, not result files.

| File | Listed hash | Hash of the file here |
|---|---|---|
| `EVIDENCE_COMMIT.json` | `9515ea486b444a0fc945450eb9c2698d958c7f664e063f0501af864afbc58db4` | `4d7d5cb036f16a63dc6de629b8b0ed20d64e326c3e868bebb4b46878dbb8416d` |
| `PUBLICATION_MANIFEST.json` | `da3c5e9f33d268ac8117dd6cf315eaf6d8ef8ffbf703d476f8354155bd172260` | `58e9385914075457111e76b5667aed08fa80f73a9845c39e873417122c2b3ded` |

The same two files differ in the [original repository](https://github.com/cainstudio/cain-42-rsi-mission-2026-12-12). There, `PUBLICATION_MANIFEST.json` matched at first (commit [`ad6bbeb`](https://github.com/cainstudio/cain-42-rsi-mission-2026-12-12/commit/ad6bbeb)) and was updated on 11 December 2026, after the list was made. `EVIDENCE_COMMIT.json` has not matched since it was first published there, and we do not know why.

## Keys published in other repositories
These four keys are not in this repository. Each was found in another public CAIN-42 repository on 16 December 2026, and its hash matches the list. They are published by the same project, so a valid signature shows a file is unchanged, not that an outside party checked it.

| Package | Where the key is | Listed hash |
|---|---|---|
| `CAIN42_RSI_HO10_V9_2026-12-12` | [`V9_SIGNING_PUBLIC_KEY.pem`](https://github.com/cainstudio/cain42-rsi-ho10-v9-continuous-ood-rsi/blob/HEAD/CAIN42_RSI_HO10_V9_2026-12-12/V9_SIGNING_PUBLIC_KEY.pem) | `033c00dba98195e94b5b8389043137eebf59cccc7ec3c78d951207904df2456e` |
| `CAIN42_RSI_HO7_2026-12-12` | [`SIGNING_PUBLIC_KEY.pem`](https://github.com/cainstudio/cain-42-meta-evolution-2026-12-12/blob/HEAD/CAIN42_RSI_HO7_2026-12-12/SIGNING_PUBLIC_KEY.pem) | `e01ba4ad8a6c6b00ed3fdb791f4567d743a6164de1b1705cd546398133fe64d7` |
| `CAIN42_RSI_HO8_V7_2026-12-12` | [`V7_SIGNING_PUBLIC_KEY.pem`](https://github.com/cainstudio/cain42-rsi-ho8-v7-multimodal-rsi/blob/HEAD/CAIN42_RSI_HO8_V7_2026-12-12/V7_SIGNING_PUBLIC_KEY.pem) | `d0b8141afbbfc0c9767c673a382336c546b8b8011c86b397832a82a7fff727cd` |
| `CAIN42_RSI_HO9_V8_2026-12-12` | [`V8_SIGNING_PUBLIC_KEY.pem`](https://github.com/cainstudio/cain42-rsi-ho9-v8-compositional-rsi/blob/HEAD/CAIN42_RSI_HO9_V8_2026-12-12/V8_SIGNING_PUBLIC_KEY.pem) | `26618dd83f862a2a36221ac9e6e45ea7ff44d23704ba2ceb9d8dfdc136d86c8a` |

## Keys stored in another package

Hash `c29739a43f2112b9641b5d88c5e5f4ef72644aa429aa2ace59e441ecb80567d3`, available at [`CAIN42_RSI_LINEAGE1_BENCH_2026-12-14/SIGNING_PUBLIC_KEY.pem`](CAIN42_RSI_LINEAGE1_BENCH_2026-12-14/SIGNING_PUBLIC_KEY.pem), for these 56 packages:

- `CAIN42_RSI_ADEQ1_SINGLETON_CRITICISM_2026-12-13`
- `CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14`
- `CAIN42_RSI_AUDIT2_BAND_SYNTHESIS_2026-12-14`
- `CAIN42_RSI_AUDIT2_TWO_REGIONS_2026-12-14`
- `CAIN42_RSI_AUDIT3_MULTI_AXIS_2026-12-14`
- `CAIN42_RSI_AUDIT4_SCALED_SEARCH_2026-12-14`
- `CAIN42_RSI_BENCH_2026-12-14`
- `CAIN42_RSI_BOUND1_LABEL_BOUND_2026-12-14`
- `CAIN42_RSI_BOUND2_STOP_COVER_2026-12-14`
- `CAIN42_RSI_BOUND3_NOERROR_BOUND_2026-12-14`
- `CAIN42_RSI_BOUND4_TIERED_COVER_2026-12-14`
- `CAIN42_RSI_BOUND5_DETECT_SYNTH_2026-12-14`
- `CAIN42_RSI_BOUND6_LADDER_EDGE_2026-12-14`
- `CAIN42_RSI_BOUND7_HYBRID_2026-12-14`
- `CAIN42_RSI_CERT1_CONFOUND_CONTROL_2026-12-13`
- `CAIN42_RSI_CERT1_SEPARATING_CERTIFICATE_2026-12-13`
- `CAIN42_RSI_CERT2_AMBIGUITY_CERTIFICATE_2026-12-13`
- `CAIN42_RSI_COMPOSE1_2026-12-14`
- `CAIN42_RSI_CRITIC1_ADEQUACY_2026-12-13`
- `CAIN42_RSI_EXT1_FALSIFICATION_CONTROL_2026-12-14`
- `CAIN42_RSI_GATE1_TWO_LAYER_2026-12-14`
- `CAIN42_RSI_GATE2_KEYAGNOSTIC_2026-12-14`
- `CAIN42_RSI_GATE3_STRUCTURAL_2026-12-14`
- `CAIN42_RSI_GRAM1_AXIS_SELECTION_2026-12-14`
- `CAIN42_RSI_GRAM2_FEATURE_COMPOSITION_2026-12-14`
- `CAIN42_RSI_LATTICE1_COVERAGE_2026-12-14`
- `CAIN42_RSI_LATTICE2_GAP_CENSUS_2026-12-14`
- `CAIN42_RSI_LATTICE3_WIDTH_COVERAGE_2026-12-14`
- `CAIN42_RSI_LATTICE4_CERTIFIED_ESCALATION_2026-12-14`
- `CAIN42_RSI_LATTICE5_FALLTHROUGH_2026-12-14`
- `CAIN42_RSI_LATTICE6_DECLARATION_ORDER_2026-12-14`
- `CAIN42_RSI_LINEAGE1_2026-12-14`
- `CAIN42_RSI_LINEAGE1_STAGE2B_2026-12-14`
- `CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14`
- `CAIN42_RSI_PACKAGE1_AUDIT_2026-12-14`
- `CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14`
- `CAIN42_RSI_PREFLIGHT1_GATE_2026-12-14`
- `CAIN42_RSI_PRIM30_OPEN_INVENTION_2026-12-13`
- `CAIN42_RSI_PRIM31_COVERAGE_2026-12-13`
- `CAIN42_RSI_PRIM32_COVERAGE_HARD_BUDGET_2026-12-13`
- `CAIN42_RSI_PRIM33_ADAPTIVE_WINDOW_2026-12-13`
- `CAIN42_RSI_PRIM35_ACTIVE_PROBES_2026-12-13`
- `CAIN42_RSI_REL1_2026-12-14`
- `CAIN42_RSI_REL2_2026-12-14`
- `CAIN42_RSI_REL3_2026-12-14`
- `CAIN42_RSI_REL4_2026-12-14`
- `CAIN42_RSI_RESID3_2026-12-13`
- `CAIN42_RSI_RESID6_DEPTH3_2026-12-14`
- `CAIN42_RSI_RESID7_BUDGET3_2026-12-14`
- `CAIN42_RSI_SCHEMA1_PARAMETER_INVENTION_2026-12-14`
- `CAIN42_RSI_SCHEMA2_VALIDATION_2026-12-14`
- `CAIN42_RSI_TIER1_SCALED_TIER_2026-12-14`
- `CAIN42_RSI_TIER2_AUDIT_ORDER_2026-12-14`
- `CAIN42_RSI_VALID1_FALSIFICATION_GATE_2026-12-14`
- `CAIN42_RSI_XFER1_STRING_TRANSFER_2026-12-14`
- `CAIN42_RSI_XFER2_GRAPH_TRANSFER_2026-12-14`

Hash `773b57aa407db7a56d12368fa0ef19ea49f777ca5784416c5fb16bbf5fbbdeef`, available at [`CAIN42_RSI_PAIRING_AUDIT_2026-12-12/SIGNING_PUBLIC_KEY.pem`](CAIN42_RSI_PAIRING_AUDIT_2026-12-12/SIGNING_PUBLIC_KEY.pem), for these 5 packages:

- `CAIN42_RSI_OW1_OPENWORLD_2026-12-12`
- `CAIN42_RSI_OW2_NEARMISS_2026-12-12`
- `CAIN42_RSI_OW3_PREDICT_2026-12-12`
- `CAIN42_RSI_OW4_OBSERVABILITY_2026-12-12`
- `CAIN42_RSI_OW5_UCB_2026-12-12`

## JSON manifests in this repository

A second check on 16 December 2026 also covered the JSON manifests (files such as `MERKLE_MANIFEST.json`). No file here differs from a JSON manifest, but 150 entries name files that are not in this repository:

| Entries | Where the file is |
|---:|---|
| 92 | In the [release download](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/releases/tag/v1.0.0) |
| 50 | In another public CAIN-42 repository |
| 8 | No public copy found: seven from `data/traces/e124/MANIFEST.json`, and `cain/rsi_bench_v1/bench.py` from `vault/CAIN42_RSI_BENCH1_2026-12-14/G0_MANIFEST.json` |

Every entry is in [CHECKSUM_GAPS_MANIFESTS.csv](CHECKSUM_GAPS_MANIFESTS.csv).

## The same check across all public CAIN-42 repositories

We checked 9,044 checksum lists with 188,256 entries in 935 public repositories. These totals count every copy of a list, so the same gap can appear several times. They leave out `cain42-onjob-1-learning-study`, which was still running when it was checked.

| Finding | Entries |
|---|---:|
| File present, but different from its listed checksum | 172 |
| of these, the listed version was not found anywhere (unresolved) | 58 |
| File not in that repository, but public in another one | 2,560 |
| File not in that repository, but in the release download | 162 |
| No public copy found | 2,172 |

98 other repositories now have a `CHECKSUM_NOTES.md` with their own gaps. Three more have gaps, but their verifiers reject added files, so they are recorded here instead:

- [`cain42-ksr81r-engine-replay`](https://github.com/cainstudio/cain42-ksr81r-engine-replay): `README.md` no longer matches `MANIFEST.sha256`. It matched at commit `c99a68f` and was corrected later (latest change `48dc42a`, 15 December 2026). `verify_ksr84r_offline.py` therefore reports a failure for that file.
- [`cain43-rsi-kit4`](https://github.com/cainstudio/cain43-rsi-kit4): 18 listed files are not in the repository.
- [`cain42-superorganism-v6-v7-audit-2026-12-15`](https://github.com/cainstudio/cain42-superorganism-v6-v7-audit-2026-12-15): `Darla_Brown_DIGEST.sha256` lists 50 files from Darla Brown's own KSR-81R run. That output is not public yet. This is not a fault in the signed reproduction.

This was an internal check. It compares checksums and does not test whether any result is correct.

A matching hash shows that a file has not changed since it was listed. It does not show that a scientific claim is true.
