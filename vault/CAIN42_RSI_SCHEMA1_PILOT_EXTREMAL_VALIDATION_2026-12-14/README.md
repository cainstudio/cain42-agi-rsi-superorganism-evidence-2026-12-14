# UNSEALED PILOT — extremal validation fixes the H4 misspecification failure (2026-12-14)

**Not a confirmatory result. Dev seeds only (99741–99744), one host, n = 96 per cell.**

## Question

RSI-SCHEMA-1's H4 failed because, with the wrong schema declared, the critic committed
`guard:3` on `count>c` tasks. The diagnosis was specific: the fixed validation probes
`[-40],[-5]` agree with `count>c` for every input with `max|x| <= c`; the discriminating region
is `max|x| > c`, which the fixed list reaches only at `[80]`, the third probe, outside the
two-probe budget.

## Result

Same frozen mechanism, only the validation list changed at runtime
(`FIXED = [-40,-5,5,40,80]`, `EXTREMAL = [64,-64,40,-40,5]`):

| truth | FIXED wrong-schema false | EXTREMAL wrong-schema false | matched-schema solve (both) |
|---|---:|---:|---:|
| `count>17` | 0.0208 | **0.0000** | 1.000 |
| `count>41` | 0.2708 | **0.0000** | 1.000 |
| `count>60` | 0.3542 | **0.0000** | 1.000 |

Raw data: `PILOT_RESULTS.json`. The module on disk was not modified; the global was overridden
in-process. The frozen RSI-SCHEMA-1 result and its sealed hashes are untouched.

## What this does and does not show

- It supports the causal diagnosis for this family: **where** the validation probe is drawn, not
  how many probes are spent, determines whether an *aligned-tail* misspecification is detected.
  Concurrent RSI-OBS-1 shows the boundary: an interior band defeats the extremal probe
  (detection 0.000), so `[64]` is not a universal repair. See
  `../CAIN42_RSI_SCHEMA1_PARAMETER_INVENTION_2026-12-14/ADDENDUM_CONCURRENT_OBS1.md`.
- It does not establish the effect on fresh seeds, on the guard schema, or on the negative
  `parity:5` family. Those are the preregistered endpoints of RSI-SCHEMA-2.
- `[64]` is also a valid probe for the matched schemas, so the pilot predicts no matched-schema
  regression; that must be confirmed, not assumed.
- Extremal validation could over-reject a schema that is correct only inside the support but
  differs at the boundary. The coincident boundary control must remain in the next study.

## Next

RSI-SCHEMA-2: `FIXED_VALIDATION` vs `EXTREMAL_VALIDATION` vs `DISCRIMINATING_VALIDATION` vs
`NO_INVENTION`, on fresh seeds, schema-misspecified and matched families, with a preregistered
cost/safety endpoint and the coincident control.
