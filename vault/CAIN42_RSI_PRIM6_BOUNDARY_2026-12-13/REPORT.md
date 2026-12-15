# PRIM-6 boundary test — the mix-invariant policy has a cost boundary, and mix-conditioning has real signal

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Label:** `ADVERSARIAL_MIX_BOUNDARY_TEST` · **External replications: 0**

## Why
The previous audit found one policy, `P* = (G3→G2→G1, 0.7)`, learned on every mix tested
(G3-heavy, G1-heavy, G2-heavy, balanced), and called it `MIX_INVARIANT_SINGLE_POLICY`. The
unanswered question is its **boundary**: mixes where its order is maximally aligned or
misaligned, and whether a mix-specific policy would differ.

## Design
Same PRIM-5 grammar table and 24-policy space; fresh dev seeds 10041–10048 and test seeds
10051–10058; three mixes of 10 tasks/seed:

| mix | composition | expected alignment of P* |
|---|---|---|
| M5 G1-only | `{G1:10}` | maximally misaligned (P* is G3-first) |
| M6 G3-only | `{G3:10}` | maximally aligned |
| M7 adversarial | `{G1:5, G3:5}` | split, no G2 |

Arms: `P*`, frozen `(G1,G2,G3,1.0)`, human `(G3,G2,G1,0.9)`, the mix's own dev-learned
policy, random-policy mean.

## Result (test solve / ops)

| mix | P* | FROZEN | HUMAN | mix's own policy | random |
|---|---|---|---|---|---|
| M5 G1-only | **0.9625 / 69,740** | 0.925 / 67,706 | 0.925 / 69,716 | 0.9625 / **67,649** | 0.944 / 68,703 |
| M6 G3-only | 1.000 / **3,504** | 1.000 / 12,328 | 1.000 / 3,504 | 1.000 / 3,504 | 1.000 / 7,916 |
| M7 G1/G3 | 0.975 / 38,565 | 0.950 / 41,969 | 0.950 / 38,549 | 0.975 / **37,647** | 0.963 / 40,254 |

- **H1 ✅** on M6 (aligned), P* matches frozen solve at **0.284×** ops.
- **H2 ✅** on M5 (misaligned), P* costs **+3.0% ops** (69,740 vs 67,706) — a real boundary.
- **H3 ✅** on M7 (adversarial), P* does not lose solve (0.975 vs 0.950) and saves 8.1% ops.
- **H4 ✅** the M5 dev-learned policy is **different**: `(G1→G2→G3, 0.7)`, and it exactly
  matches P*'s solve at lower ops (67,649).
- **Verdict: `INVARIANT_POLICY_HAS_A_BOUNDARY`.**

## Interpretation

1. **The invariant policy is not universally optimal on cost.** It is the best policy on
   G3-heavy and adversarial splits, but on G1-only it buys +3.75 pp solve for +3.0% ops; a
   G1-first policy reaches the same solve more cheaply. The single policy is *solve-safe* but
   not *cost-optimal* across mixes.
2. **Mix-conditioning has real signal.** The M5 dev-learned policy differs from P* and is
   strictly better on M5 (same solve, 2,091 fewer ops). PRIM-7's "mix-conditioning collapses
   to one cheap-first policy" is therefore a property of **its specific meta-level**, not an
   absence of learnable mix structure. The signal exists; the selector must read it.
3. **The cost penalty is small but systematic.** 3.0% on a maximally hostile mix, against
   65–72% savings on aligned mixes, means the invariant policy is a good default, not an
   optimum. A mix-aware selector could improve on it; whether it can be built reliably is the
   open question.

## Honest limits

Simulated policy selection over the PRIM-5 grammar table; 8 dev and 8 test seeds per mix; the
three mixes are constructed, not discovered; one host, one team; **0 external replications**.
This audit does not re-run the engine, does not establish a general third-order capability, and
does not show that a practical mix classifier can be built from observable data (the mix is
known here, not inferred).

## Next objective (exact)

**A mix-conditioned selector that infers the mix from observable task statistics, not from
labels.** It must choose between P* and the G1-first policy from a development sample, then be
scored on a held-out *mixture* of mixes (e.g., 50% G1-only, 50% G3-only tasks interleaved).
Primary endpoint: total ops at no solve loss versus P* and versus an oracle that knows the mix.
If the inferred selector captures ≥80% of the oracle's op saving on the mixture, third-order
conditioning is demonstrated; if it collapses to one policy, PRIM-7's result is confirmed with
a cleaner design.

## Evidence

`boundary.py` (imports the frozen PRIM-5/6 modules; no new task definitions) ·
`PRIM6_BOUNDARY.json` (learned policies, per-mix arms, flags, verdict). Seal: RFC-6962 Merkle +
internal Ed25519.
