# RSI-PRIM-33 — Public Scientific Disclosure

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-33-ADAPTIVE-WINDOW-CHANGE-DETECTION`
**Parent:** PRIM-32 (`a64284c6d`)
**Prereg payload SHA-256:** `554217b163fc11745addcd720290c30d0794b21b605cf3c57629b268a0cc86f5`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**External replications:** `0`

**Verdict:** **`ADAPTIVE_WINDOW_CHANGE_DETECTION_SUPPORTED`**

PRIM-33 tested whether a two-timescale adaptive window with a CUSUM change detector could retain the PRIM-32 false-alarm gain and recover the short-regime capability that a global window lost. All five preregistered hypotheses passed.

## Results

- **S1/S2:** solve `0.864` vs `0.847`; false alarms `0.234` vs `0.433`; paired `15–1–8`, `p=0.000519`.
- **Independent S3:** solve `0.884` vs `0.878`; false alarms `0.415` vs `0.580`; ops `21,084` vs `22,555`.
- **New S5 order:** solve `0.847` vs `0.831`; false alarms `0.388` vs `0.518`; `STATEFUL` `1.00`, `ADD` `0.97`; paired `5–0–1`.
- **Vs the global-128 policy on S5:** solve `0.847` vs `0.838`; false alarms `0.388` vs `0.496`; the named `STATEFUL`/`ADD` loss is gone.
- **Known failure probes:** both `NOISE/LINEAR` false positives are solved by `BRQ`, 0 FP.
- **Compute:** adaptive ops are within `±7%` of the default and sometimes lower. The gain is not a larger search budget.

## What the mechanism does

A CUSUM detector watches the chosen-strategy success stream. On a detected drop it shortens the memory to 4 tasks for 12 tasks, then returns to 64. During recovery the score is `0.7 × short-window + 0.3 × long-window`, so it adapts without forgetting a capability such as `PRIMITIVE` for `STATEFUL`. The portfolio tries all 10 strategies.

## Bounds

Constructed algebraic regime streams, one host, one task grammar. The detector shortens memory but does not identify which regime changed. Hard budgets remain unsolved. External replication remains zero. This is not AGI, general RSI, or Level E.

## Next

RSI-PRIM-34: transfer the adaptive controller to the string domain; attack 2× compute-matched selection with a two-stage classifier; test cross-lineage inheritance; ablate CUSUM against fixed short, fixed long, and random detectors at matched compute. A new preregistration and new held-out seeds are required.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
