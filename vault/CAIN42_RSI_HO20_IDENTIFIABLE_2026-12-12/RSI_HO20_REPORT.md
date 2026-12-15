# RSI-HO-20 — IDENTIFIABILITY-FIRST VOCABULARY DISCOVERY

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`IDENTIFIABILITY_FIRST_SUPPORTED`**
**Prereg SHA-256:** `629fea5c92278d9cac7312ef9657a6c4e7941ff0043227418ada4b1dbaac83aa`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** Separability is constructed (long inputs + uniqueness
> filter); U is selected from the given catalog and held targets are
> compositions of U by design. This is a boundary characterization: discovery
> works when the data identify the primitives, and fails when they do not
> (HO-19).

## 1. Design

Every dev task is constructed so exactly one Gen-1 atom fits its visible
splits (long inputs, uniqueness check). Held targets are compositions of
two discovered atoms with new reducers.

## 2. Results

| operator | held solve | ops/task |
|---|---:|---:|
| `SINGLE` | 0.0000 | 6654 |
| `UNIQUE` | 1.0000 | 1693 |
| `FREQ` | 1.0000 | 1754 |
| `RANDOM` | 0.0234 | 3394 |
| `FULL` | 0.1016 | 18067 |

- UNIQUE recovery: **6.0/6**; FREQ recovery: **6.0/6**.

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| UNIQUE_minus_RANDOM | +0.9766 | [0.940342, 1.012783] | 16/0/0 |
| UNIQUE_minus_SINGLE | +1.0000 | [1.0, 1.0] | 16/0/0 |

## 3. Gates

| gate | outcome |
|---|---|
| H1_separability | PASS |
| H2_recovery | PASS |
| H3_transfer | PASS |
| H4_capability | PASS |
| H5_frequency | PASS |

## 4. Compute

- 16 seeds; **621,983** actual ops; 8 rejected false-positive candidates.

## 5. Interpretation and limits

Together with HO-19, this isolates identifiability as the binding
constraint: aliased dev tasks defeat discovery; separable dev tasks make
both unique identification and simple frequency work. The result is a
boundary characterization on a constructed substrate, not open-ended
invention. No external replication (0).

## 6. Exact next experiment

**Active identifiability.** Let the system choose probe inputs to separate
candidate atoms (a query budget), and compare active probing against passive
random dev examples at equal query cost. Falsifier: active probing does not
reduce the number of examples needed to identify the vocabulary.
