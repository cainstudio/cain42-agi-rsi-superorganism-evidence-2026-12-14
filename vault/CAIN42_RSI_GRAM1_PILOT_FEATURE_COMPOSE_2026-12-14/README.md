# UNSEALED PILOT — MDL feature composition is unreliable (2026-12-14)

**Not a confirmatory result. Dev seeds, one host. Preserved because it failed and it fixes RSI-GRAM-2.**

## Question

Can a residual-driven composition over primitive features (`len`, `maxabs`, `sum`, `first`,
`range`, ... under `+`, `-`, `*`, `abs`) invent a held-out support axis, instead of selecting
from the four declared axes?

## Prototype

`pilot_feature_compose.py`: a 20-input contrast battery, ~500 depth-1 composed features,
threshold-interval inference, minimal-threshold prior, 3 random validation probes, MDL selection
over features. Truth families: `len+maxabs`, `sum-first`, `pos-neg`, `|sum|`, `range`, `maxabs`.

## Result (dev, 18 tasks per family)

| family | solve | false | abstain |
|---|---:|---:|---:|
| `len+maxabs` | 0.00 | 0.06 | 0.94 |
| `sum-first` | 0.17 | 0.83 | 0.00 |
| `pos-neg` | 0.44 | 0.50 | 0.06 |
| `|sum|` | 0.22 | 0.78 | 0.00 |
| `range` | 0.00 | 0.00 | 1.00 |
| `maxabs` (primitive control) | 0.00 | 0.00 | 1.00 |

The failure mode is specific: with ~500 features and only a few labels, MDL prefers a spurious
simple feature (e.g. `len` or `sum` instead of `len+maxabs`), which passes the validation probes
and then false-commits on hidden data. The primitive control also abstains, so the battery — not
just the composition — is inadequate in this prototype.

## What it teaches

- A bigger feature library is not a substitute for a designed identifiability argument.
- GRAM-2 must preregister the feature grammar, the contrast battery and a validation protocol
  with enough power to reject spurious features; it must report the multi-candidate rate.
- The GRAM-1 result (a declared ladder battery identifies the axis uniquely) is the standard the
  composition arm must meet; otherwise the honest conclusion is that the capability is the
  declared feature space.

Do not cite this pilot as evidence for or against feature composition; it is a design failure
record.
