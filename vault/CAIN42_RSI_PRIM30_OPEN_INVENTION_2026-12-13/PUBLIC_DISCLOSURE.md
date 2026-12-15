# RSI-PRIM-30 — Public Scientific Disclosure

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-30-OPEN-INVENTION-AND-THIRD-ORDER-SELF-EVOLUTION`
**Starting commit:** `86ae358ac` · **HEAD at freeze:** `745852a36`
**Prereg payload SHA-256:** `1d91ee43ea83fe05db6600cd5d7a34d2ff1671c6f4e7649f50688227d7e520d5`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**External replications:** **0** (no unaffiliated researcher has completed the package)

**Verdict:** `BOUNDED_RESIDUAL_AND_RECURSIVE_COMPOSITION_SUPPORTED · THIRD-ORDER_RSI_NOT_GENERALIZED`

No successor is promoted. PRIM-29's verdict, its seven hypotheses, and its limitations are preserved. PRIM-30 does not retroactively reinterpret PRIM-29 as established third-order RSI.

---

## What was demonstrated

1. **Bounded-residual algebraic invention (Gate A, PASS).** A new bounded-residual quotient (`BRQ`) solves `48/48` dense-constant, `48/48` dense-linear, and `48/48` sparse-corruption tasks where exact divisibility solves `0/48`. A permissive residual threshold accepts `48/48` wrong programs; `BRQ` accepts `0/48` on a dense residual outside its grammar. Held-out parameterizations are also `48/48`. Paired `48–0`, Holm `p=4.26e-14`.
2. **Structural discovery beyond the two PRIM-29 templates (Gate B, PARTIAL).** A relation miner discovers seven new schema families (`AFFINE_SQ`, `SQ_PLUS_U2`, `SQUARE_OF_SUM`, `SQ_PLUS_C`, `AFFINE_SQ_LIN`, `SQ_MINUS_U2`, `PROD_PLUS_LIN`) and one new term family (`NESTED`), all at `1.000` held-out transfer, while the two-template control, exact quotient, and brute force are `0.000`. **Boundary:** the relation grammar is declared; open-ended grammar invention is not demonstrated.
3. **Recursive operator composition (Gate E, PASS).** Generation-recursive operator composition solves depth-4 and depth-5 same-family tasks, mixed `AFF∘SQ`, and stateful `AFF(prefix_max_sum)` at `1.000`; depth-limited and nonrecursive controls are `0.000`; `0` semantic counterexamples. **Boundary:** the inherited library does not cold-start new factor pairs; flat adaptive search does.
4. **Cross-lineage transfer (Gate G, PASS).** Matching-lineage transfer solves depth-3 targets at `1.000` with `207–217` ops versus `781–784` for same-compute rediscovery (`3.6–3.8×`), and negative transfer on an unrelated target is `+3.2%` ops (`≤5%`). **Boundary:** partial lineage overlap; two constructed targets.
5. **Compute-efficient residual search (Gate H, PASS).** `BRQ` uses `0.53×` the ops of a naive all-pairs residual scan at equal solve on exact and dense-constant tasks, with `0` correctness loss and `0` missed solutions on `480` adversarial pruning pairs. On exact tasks an anchor-pruned brute is still cheaper (`244` vs `293` ops); pruning itself did not help.
6. **Second-domain method transfer (Gate I, PARTIAL).** The same bounded-residual method, with a string feature basis, solves `4/4` string families, including additive and residual; brute force solves `0` on those two. One additional constructed domain only.
7. **Soundness.** `2,780` accepted programs from proposed arms, `0` hidden-wrong accepts, Clopper-Pearson 95% upper bound `0.001077 ≤ 0.01`.

## What was not demonstrated

1. **Third-order RSI (Gate D, PARTIAL).** The third-order controller improves held-out S1/S2 solve `0.853 → 0.868` (paired `14–0–10`, `p=1.22e-4`), reduces ops `3.75%`, cuts false regime alarms `0.416 → 0.000`, and is stable for three generations. But on an independent `S3` regime order it drops `0.858 → 0.755` because it disabled the primitive strategy needed for an unseen `STATEFUL` regime. The meta-controller overfits the development regime distribution. **This is not established third-order RSI.**
2. **Compute-efficient adaptation (Gate C, PARTIAL).** Adaptation gains `+0.428` solve over the best frozen controller but uses `78.6×` its ops. The gain is real; the efficiency claim is not.
3. **Open-ended schema or primitive invention (Gates B and F, PARTIAL).** Both mechanisms select and validate within human-declared grammars. They discover new members and families, not new operator spaces.
4. **Unaffiliated external reproduction (Gate J, BLOCKED).** A zero-CAIN-import kit and verifier are published; external replications remain `0`.

## PRIM-29 forensic finding

The independent audit replays all `827` accepted PRIM-29 programs with zero mismatches and reproduces every aggregate and paired test. It narrows one claim: depth-3 is **not absolutely unreachable** by nonrecursive controls. A random nonrecursive triple search solves `1–4/72` at ~202 ops and `6–10/72` at ~971 ops (mean `8.4/72` over five fresh audit seeds), consistent with PRIM-29's reported `1/72` and `6/72`. The defensible statement is "unreachable at the tested 1× budget", not "unreachable in principle".

## Evidence and reproduction

- Frozen preregistration: `PRIM30_PREREGISTRATION.json`
- Results and gate table: `PRIM30_RESULTS.json`, `PRIM30_GATE_TABLE.json`
- Raw rows: `PRIM30_ROWS.json`, `PRIM30_REGIME_OUTCOMES.json`
- Forensic audit: `FORENSIC_PRIM29_AUDIT.json`
- Zero-CAIN-import verifier: `verify_prim30_offline.py` (6/6 tamper tests caught)
- Reproduction kit: `reproduce_prim30/` (stdlib only; `python3 -I reproduce_prim30.py --frozen`)

**Unaffiliated researchers are invited to run the kit and report positive or negative results.** Internal runs, same-organization machine execution, and fresh-seed runs are not counted as external replication.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
