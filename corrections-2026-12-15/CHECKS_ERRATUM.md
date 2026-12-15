# Why 22 of 771 sealed-bundle checks did not pass

The [11 December 2026 census](https://github.com/cainstudio/cain-42-rsi-evidence-2026-12-09/tree/main/rsi-census-2026-12-11) recorded 749 passes, 17 failures, 2 timeouts and 3 missing bundles. **That record stands.** This page adds a cause for each of the 22.

We re-ran the 19 bundles that are public, from their public copies, without network access. This was an internal check.

| Cause | Count | Bundles |
|---|---:|---|
| Passes when run correctly | 6 | KSR-5b, SYNTH-2, E464, FRJ, E295, omega-seal |
| Needs private code or data | 7 | CLR, CMP, ICE-2, ICE-3, META-META, RSP, SIA-12M |
| Source withdrawn from the public copy | 3 | E148, E165, KSR-26 |
| Needs the whole evidence tree, not one bundle | 2 | RSI-KIT-2, RSI reviewer kit |
| Integrity gap | 1 | KSR-76 |
| Bundle not published | 3 | E287, E369, RSI sixth rung |

**Passing a verifier is not scientific support.** It shows that files and arithmetic are consistent.

## Passes when run correctly

| Bundle | Result | What it needs |
|---|---|---|
| KSR-5b | 18 of 18 | Nothing extra |
| E464 | 130 of 130 | More than 15 minutes on a 2-vCPU server |
| SYNTH-2 | Exit 0; study verdict `PARTIAL`, 4 of 5 gates | numpy, and about 9 minutes |
| FRJ | 32 of 32 | Set aside `FRJ_OMEGA_SEAL.json` and `PUBLICATION.json`, added after sealing |
| E295 | 13 of 13 | Set aside `WITHDRAWN.md`, added after sealing |
| omega-seal | 20 of 20 live seals valid; forged seal rejected | A seal file and `--keys pinned-keys.json` |

E295 remains **withdrawn**. The study was unsound and E296 replaced it.

## KSR-76

Its verifier passes 27 of 30 checks when the bundle is at `artifacts/ksr76`. The three failures are real. Six results files are covered by neither the signed manifest nor `SHA256SUMS`, so a change to them would not be detected:

`controls/results.json`, `first_order/results.json`, `generalization/results.json`, `inventions/results.json`, `multilineage/results.json`, `third_order/results.json`

We found no sign that they were altered, and we cannot rule it out from the bundle alone. The seal was already `DENIED`.

## What this does not do

It does not turn 749 into 755. The seven bundles that need private material cannot be checked by the public.
