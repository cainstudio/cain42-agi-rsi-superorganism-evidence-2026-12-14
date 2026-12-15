# COMP-2 reproduction kit (internal/offline)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Independent unaffiliated replications:** 0

This kit allows an independent machine to **verify the frozen artifacts** and perform an
**internal frozen-salt rerun** of COMP-2. It is not an unaffiliated replication and does not
count as one.

## Contents

* `../COMP2_PREREGISTRATION.json` — frozen hypotheses, manifest, salt, code hashes.
* `../COMP2_DEV.json` — dev LODO/forward trace.
* `../COMP2_RESULTS.json` — 432 raw arm-task rows.
* `../COMP2_FORENSIC.md/.json` — Phase A reconstruction.
* `../verify_comp2_offline.py` — zero-CAIN-import verifier.
* `repro_frozen.py` — reloads salt 31911, regenerates the exact task family, reruns the
  core arms with the frozen RNG keys and compares against the frozen means.

## Commands

```bash
cd /root/cain-studio-platform
python3 CAIN42_RSI_COMP2_DEPTH3_2026-12-13/verify_comp2_offline.py
python3 CAIN42_RSI_COMP2_DEPTH3_2026-12-13/REPRO_KIT/repro_frozen.py
```

Expected:
* `COMP2 VERIFIED`
* `REPRO PASS: ALL10, NO_3STAGE, 3STAGE_ONLY, FWD match the frozen means within 1e-9`

## Dependencies

Python 3.11+ and the repository's `requirements.txt` (numpy and stdlib). No network access,
no model calls, no private CAIN state beyond the repository itself. The engine is imported
from `cain/meta_evo_v4/empty_lib_engine_v4.py` at the commit recorded in the preregistration.

## What this does not establish

* It does not establish scientific truth; it reproduces recorded computations.
* It does not reproduce on a fresh salt; the frozen salt is deliberately reused.
* It is not an external review or an unaffiliated replication.
* The family is constructed; the depth-3 targets are hardcoded engine recipes.

## Known limitations

* The reproduction requires the private repository; it is not a standalone public package.
* `COMP1`/`Gate K` evidence is cited, not reproduced here.
* The confirm's fresh-salt generation depends on the drand beacon; the frozen salt is used
  instead for exact reproduction.
