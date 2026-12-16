# Independent replication

**External reproductions to date: 1 signed and published** (Darla Brown, frozen KSR-81R engine, 15 December 2026, [Zenodo 25246277](https://zenodo.org/records/25246277)).

**External verification: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine; run output not public yet). An independent scientific replication, meaning a new implementation on fresh data, is still open.**

On its face, Darla Brown's report describes what the list below asks for: they declare that they are unaffiliated, ran the engine on their own device, and disclosed the differences they saw. It cannot be fully confirmed until the logs and raw output are public.

Everything else in this repository was verified by CAIN-42 or by this audit, which ran on CAIN-42's own infrastructure. A replication counts as **independent** only when all of the following hold:
1. It is run by a person or organization unaffiliated with FIRME AI CORPORATION.
2. It runs on their own hardware, from a fresh download of a tagged release.
3. It re-executes the experiment, not just its verifier, under the package's preregistered decision rule.
4. It reports the outcome whether it agrees or not.

## How to replicate a vault study

```bash
# 1. get the release and the large raw rows
git clone --depth 1 --branch v1.0.0 https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14
cd cain42-agi-rsi-superorganism-evidence-2026-12-14
gh release download v1.0.0 -p 'cain42-vault-large-raw-rows-2026-12-14.tar.gz'   # or download it from the Releases page
python3 verifier/verify_showcase.py --large cain42-vault-large-raw-rows-2026-12-14.tar.gz
tar -xzf cain42-vault-large-raw-rows-2026-12-14.tar.gz -C vault/
# 2. pick a package, read its *_PREREGISTRATION.json (decision rule, seeds, thresholds)
cd vault/CAIN42_RSI_RESID7_BUDGET3_2026-12-14
# 3. run its offline verifier (recomputes statistics from the raw rows; ~half need private CAIN source, see RESEARCH_REGISTRY)
python3 verify_*offline*.py
# 4. re-run the experiment from the package's own engine code on NEW seeds you choose,
#    apply the frozen decision rule, and publish the result as a GitHub issue here.
```

Good first targets, because they make strong claims and their packages are complete:
- **RESID-7** (`ALL_GATES_PASS`, +3 tasks at 1.057× ops)
- **QUERY-2** (one-step identification)
- **RSI-SO-2** (in [cain42-meta-evolution-rsi-so2-so3](https://github.com/cainstudio/cain42-meta-evolution-rsi-so2-so3))
- **XFER-2** (prospective transfer)

A replication that *fails* is just as valuable, and it will be listed here.

| Study | Replicator / Reproducer | Date | Class & Outcome |
|---|---|---|---|
| **KSR-81R** (frozen engine kit: [`cain-43-independent-reproduction`](https://github.com/cainstudio/cain-43-independent-reproduction)) | **Darla Brown** (Independent, unaffiliated — self-declared) | 2026-12-15 | **Class D (signed live frozen-engine reproduction attestation):** `REPRODUCED` (`14/14` primary, `2/2` structural, `0` determinism mismatches over 40 seeds, `6` disclosed secondary null-control deviations; Android/Termux `aarch64`, Python 3.14.10, `775.1 s`). Ed25519 attestation (`dIj50sldHD+gXRtz8M6NHG3/z/Fo2ZamemELJPeYX7c=`) passes `11/11` in `attestation/verify_attestation.py` and matches `Darla_Brown_DIGEST.sha256` ([Zenodo `10.5281/zenodo.25246277`](https://zenodo.org/records/25246277) · [verification record](https://github.com/cainstudio/cain-43-independent-reproduction/tree/main/external_reproductions/2026-12-15-darla-brown)). **Archival gap:** Zenodo `25246277` currently hosts `ATTESTATION.json` and `Darla_Brown_DIGEST.sha256` only; the zip bundle (`sha256 101c43f0…`), 40 raw seed files, `EVALUATION.json`, logs, and `termux_patch.diff` are pending upload to Zenodo. Covers frozen KSR-81R only (including the 2026-12-15 KSR-143R equal-compute control correction); **not** a Class-E independent scientific replication. |
| **KSR-81R** (frozen engine kit) | Unidentified reviewer (terminal log reported via FIRME AI CORPORATION) | 2026-12-11 | **Unsigned reported re-run (not counted as verified independent):** `REPRODUCED` (`40/40` seeds, `14/14` primary, `2/2` structural, `15/15` deterministic arms bit-identical, `6` secondary null-control deviations; Android/Termux). Unsigned log only; raw files & identity pending ([record](https://github.com/cainstudio/cain-43-independent-reproduction/tree/main/reported_runs/2026-12-11)). |
| **External-review ledger & KSR-84R replay** | Amanda (`1amanda-ctrl`) | 2026-12-07 | **Class A/B/C scoped offline review attestation (independence unverified):** Ed25519, 47 deterministic offline checks (no live engine execution). |
| **Class E independent scientific replications (all studies)** | — | — | **0 to date** (no independent re-implementation generating new evidence on fresh holdout seeds). |
