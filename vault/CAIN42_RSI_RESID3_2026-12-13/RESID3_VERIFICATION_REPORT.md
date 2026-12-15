# RSI-RESID-3 Verification Report

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## Frozen artifacts

- Prereg payload SHA-256: `21fb6d3adf76d61403dc301c9f7b9aec9ea647c0aaa4164e2ee2dcbca28dd007`
- Prereg file SHA-256: `502fe517183aee7a28504a9c8df544ab02cb3515df333d10988d0623dd15af4f`
- The file was written before the confirmatory run. The RFC-3161 timestamp was obtained **after** execution; it proves the file content/timing of the timestamp request, not that the prereg preceded the run by an external clock. This is disclosed.

## Internal reproduction

- `reproduce_resid3/reproduce_resid3.py` under `python3 -I`, stdlib + bundled local `cain` subset.
- Reproduced exactly in **22.34 s**:
  - H1 static noise `0.852941`, `11,262.48` ops, eff `0.762841`; exact `0.647059`, `3,377.61`, `0.620038`; V3 `0.852941`, `12,845.80`, `0.750175`.
  - H2 `36/40` detection (`0.90`), certificate `20/40`, clean false rejection `51/499` (`0.102204`).

## Independent verifier

`verify_resid3_offline.py` (zero CAIN imports) checks:
- prereg payload hash;
- H1 per-arm aggregates and the `0–16–0` paired efficiency result;
- H2 detection and false-rejection counts;
- recomputed H1/H2 gates;
- `external_replications == 0`.

Result: **verified, 0 errors**. Tamper tests: **4/4 caught** (prereg edit, H1 forgery, H2 forgery, forged replication).

## Limitations

- H2 audit cost is an estimate (`200 ops/candidate`), not separately instrumented.
- H1 is a component-level test without compositional memory; it is not a full RESID-2 controller re-run.
- H3–H5 were not tested; H6/H7 are predecessor-partial only.
- External replication remains `0`.
