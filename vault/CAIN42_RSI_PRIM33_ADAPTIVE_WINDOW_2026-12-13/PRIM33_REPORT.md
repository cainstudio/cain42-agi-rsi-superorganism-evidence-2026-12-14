# RSI-PRIM-33 — Adaptive-Window Third-Order Control with CUSUM Change Detection

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-33-ADAPTIVE-WINDOW-CHANGE-DETECTION`
**Attempt:** 1 (single frozen confirmatory run; no retry)
**Parent:** PRIM-32 (`a64284c6d`)
**Prereg payload SHA-256:** `554217b163fc11745addcd720290c30d0794b21b605cf3c57629b268a0cc86f5`
**Prereg file SHA-256:** `59d188a89fe79aac1f5d4dd3a1078ce8747cb3eb0dadbf7f43898be03321bbe4`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**Confirmatory wall time:** `366.2 s` · **External replications:** `0` · **Model calls:** `0`

**Preregistered verdict:** **`ADAPTIVE_WINDOW_CHANGE_DETECTION_SUPPORTED`**

All five preregistered hypotheses passed. This is a bounded, constructed-domain result; it does not establish AGI, general RSI, or Level E.

**Post-hoc soundness cost (reported, not preregistered):** the adaptive controller accepts more hidden-wrong programs on the hold streams than either comparator (`0.375` per stream vs `0.208` for the default and `0.083` for global-128). The targeted regime-reliability gain is therefore **partially offset by a correctness cost**. See §3.5.

---

## 1. Why this study existed

PRIM-32 showed that a global `window=128` preserved the S1/S2/S3 false-alarm gain but lost the short `ADD` regime on the new S4 order (`0.43` vs `0.92`), dropping S4 solve from `0.853` to `0.782`. The failure was not a lack of information; it was **stale strategy weights**.

PRIM-33 tested a third-order process change:

1. **CUSUM change detector** on the per-task success stream. Baseline = long-window mean; drift `0.05–0.10`; threshold `1.5–3.0`.
2. **Two-timescale score** during recovery: `0.7 × short-window estimate + 0.3 × long-window estimate`. The short window adapts; the long window retains a capability (e.g. `PRIMITIVE` for `STATEFUL`) that would otherwise be forgotten.
3. **Full portfolio** (`max_tries=10`) so a capability is not dropped from the candidate order.
4. **Development includes an S4-like reordered order (`D4`); confirmation uses a new S5 order** not used in development.

---

## 2. Confirmatory result

Selected: `w_short=4`, `w_long=64`, `drift=0.05`, `threshold=3.0`, `recovery_len=12`.

| H | Prediction | Result |
|---|---|---|
| **H1** preserve S1/S2 | solve ≥ S2 − 0.01; FA ≤ S2 − 0.05 | **PASS** — solve `0.864` vs `0.847`; FA `0.234` vs `0.433`; paired `15–1–8`, `p=0.000519` |
| **H2** independent S3 | solve ≥ S2 − 0.02; FA ≤ S2 − 0.05 | **PASS** — solve `0.884` vs `0.878`; FA `0.415` vs `0.580`; ops `21,084` vs `22,555` |
| **H3** new S5 order | solve ≥ S2 − 0.02; FA ≤ S2 − 0.05 | **PASS** — solve `0.847` vs `0.831`; FA `0.388` vs `0.518`; paired `5–0–1`, `p=0.0625` |
| **H4** recover vs global-128 | solve ≥ global + 0.05 or (within 0.01 and FA ≤ global − 0.05) | **PASS** — solve `0.847` vs `0.838`; FA `0.388` vs `0.496`; `STATEFUL` `1.00`, `ADD` `0.97` |
| **H5** failure probes | 0 false positives on the two known tasks | **PASS** — both solved by `BRQ`, 0 FP |

---

## 3. Causal reading

### 3.1 The detector fixes the named failure

On S5, the global-128 policy preserved `STATEFUL` but lost `UNSEEN`/`ADD` adaptation (`UNSEEN 0.00`, ADD `0.97`); the adaptive policy restores `UNSEEN 0.05`, `ADD 0.97`, `STATEFUL 1.00`, and raises overall solve from `0.838` to `0.847` while cutting false alarms from `0.496` to `0.388`. The CUSUM fired `2.3` times per stream on average.

### 3.2 It is not explained by more computation

| family | AW ops/task | S2 ops/task | global-128 ops/task |
|---|---:|---:|---:|
| S1/S2 | 17,632 | 16,478 | 14,751 |
| S3 | 21,084 | 22,555 | 16,420 |
| S5 | 24,707 | 24,122 | 26,875 |

AW is within `±7%` of the default and sometimes cheaper; the gain is not a larger search budget.

### 3.3 The two-timescale term matters

The first prototype used a pure short window during recovery and lost `STATEFUL` (`0.14` on S5) because `PRIMITIVE` was forgotten. Blending 30% of the long-window estimate and raising `max_tries` to 10 preserved `STATEFUL` at `1.00`. This is a causal ablation in the development record, not a post-hoc claim.

### 3.4 The failure probes remain fixed

Both PRIM-31/32 `NOISE/LINEAR` false positives are solved by `BRQ`, with 0 false accepts. The adaptive controller does not reintroduce the overfitting linear program.

### 3.5 Post-hoc soundness cost

The narrow H5 probe passed, but a post-hoc audit of the hold streams shows a correctness cost:

| arm | hold FP / stream | S3 FP / stream | S5 FP / stream |
|---|---:|---:|---:|
| S2 default | 0.208 | 0.000 | 0.000 |
| global-128 | 0.083 | 0.000 | 0.000 |
| **AW** | **0.375** | **0.167** | 0.000 |

Across 36 streams this is roughly `10` hidden-wrong accepts for AW versus `5` for the default and `2` for global-128. The adaptive controller tries all 10 strategies after a detection and explores more aggressively; it therefore accepts more speculative programs. H5 was deliberately narrow (the two known probes) and does not certify global soundness.

**Consequence:** the result is a bounded regime-reliability improvement with a measured correctness cost. It should not be promoted as a general reliability win. The next cycle must add a **post-detection validation guard** (e.g. require a second independent probe before accepting a newly favoured strategy) and treat the extra false accepts as a named failure set.

---

## 4. Bounds and unresolved limitations

- **Constructed algebraic regime streams**, one host, one task grammar. This is not a general non-stationary intelligence result.
- **Parameter selection** used an S4-like development order; S5 is a new order, but it is still drawn from the same regime vocabulary.
- **Detector semantics**: CUSUM fires on a drop in the chosen-strategy success stream. It does not identify *which* regime changed; it only shortens memory.
- **Hard budgets remain unsolved.** PRIM-32's valid 2× test did not beat the frozen controller. PRIM-33 does not address that.
- **External replication remains zero.** Internal verification, fresh seeds and sealing are not external replication.

---

## 5. Exact next objective — RSI-PRIM-34

**Transfer the adaptive controller to a second domain and attack compute-matched selection.**

1. **String-domain regime stream.** Apply the same CUSUM + two-timescale portfolio to the string feature basis; test whether the adaptation mechanism transfers, not just the algebraic solver.
2. **Two-stage cheap classifier for hard budgets.** At 2× the best frozen cost, classify the task coarsely then run one strategy; test whether this beats the frozen baseline where the generic portfolio cannot.
3. **Cross-lineage inheritance.** Transfer a triggered program to a different lineage with the same factor pair, not just a fresh task in the same lineage.
4. **Detector ablations on S5-like orders.** Compare CUSUM against a fixed short window, a fixed long window, and a random detector at matched compute.
5. Keep the two `NOISE/LINEAR` failures, the S4 `ADD` loss, and the S5 `STATEFUL` near-loss as permanent adversarial cases.

A new preregistration and new held-out seeds are required. The PRIM-33 result must not be overwritten or promoted beyond its constructed-domain scope.

---

## 6. Evidence

| artifact | contents |
|---|---|
| `PRIM33_PREREGISTRATION.json` + `.tsq/.tsr` | frozen hypotheses, seeds, code hashes, RFC-3161 |
| `PRIM33_RESULTS.json` | selection, aggregates, paired tests, gates, verdict |
| `PRIM33_ROWS.json` | per-stream metrics and failure-probe rows |
| `PRIM33_GATE_TABLE.json` | machine-readable gate decisions |
| `verify_prim33_offline.py` | independent aggregate, paired, gate and failure-case replay |
| `PUBLIC_DISCLOSURE.md` | public status and bounded claim |

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
