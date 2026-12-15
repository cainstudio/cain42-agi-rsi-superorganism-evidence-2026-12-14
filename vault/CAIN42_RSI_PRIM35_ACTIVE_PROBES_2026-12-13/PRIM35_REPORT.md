# RSI-PRIM-35 — Active Identifiability Probes

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-35-ACTIVE-IDENTIFIABILITY-PROBES`
**Attempt:** 1 (single frozen confirmatory run; no retry)
**Parent:** PRIM-34 pilot (`b16a189d5`) · **Commit:** pending
**Prereg payload SHA-256:** `533034ceaab3b3241fbcadcd758be8887091f44532d768eccc2fca01d097591f`
**Prereg file SHA-256:** `caa6b170e69c702b34ecb53ca8540d2bce92e47aef7211945fe50cb90e96e89c`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**Confirmatory wall time:** `177.6 s` · **External replications:** `0` · **Model calls:** `0`

**Verdict:** **`ACTIVE_IDENTIFIABILITY_PROBES_SUPPORTED`**

All five preregistered hypotheses passed. This is a bounded, constructed-domain active-learning result; it does not establish AGI, general RSI, or Level E.

---

## 1. The problem this solves

PRIM-33 passed its adaptation hypotheses but had a measured soundness cost: roughly **9–10 hidden-wrong** accepts on the hold streams. PRIM-34 showed that post-hoc *selection* cannot fix them: blanket consensus destroyed solve (`0.864 → 0.740`), and targeted model preference did not reduce false accepts without raising false alarms.

The diagnosis was **identifiability**, not selection. Two visible-consistent programs can disagree outside the visible sample; choosing between them without new information is impossible. PRIM-35 therefore acquires **one active witness label** when two accepted programs disagree.

---

## 2. Mechanism

1. Run the PRIM-33 adaptive-window policy unchanged. Routing and false-alarm behavior are identical to the baseline.
2. When an accepted program `p1` has a second visible-consistent program `p2`, search for an input `x` where `p1(x) ≠ p2(x)`.
3. Query the environment once at `x`.
4. Keep the program that matches; if neither matches, leave the original decision and record a genuine miss.
5. If no witness exists in 300 random lists, keep the original program; record the pair as **not distinguished on the probe domain**.

The passive control uses the same one-query budget but a random input instead of a witness. All queries are charged.

---

## 3. Confirmatory result

12 new confirm seeds × S1/S2 (1,342 tasks) + 6 new S5 seeds.

| arm | solve | hidden-wrong | false alarms | queries | witnessed | resolved |
|---|---:|---:|---:|---:|---:|---:|
| PRIM-33 AW | 0.8677 | **7** | 0.2089 | 0 | 0 | 0 |
| **ACTIVE (witness)** | **0.8729** | **0** | **0.2089** | **108** | **108** | **108** |
| PASSIVE (random label) | 0.8677 | 7 | 0.2089 | 412 | 412 | 412 |

| H | Result |
|---|---|
| **H1** ≥80% false-accept reduction | **PASS** — `7 → 0` (100%) |
| **H2** solve and false alarms preserved | **PASS** — solve `+0.52` points; false alarms identical; ops `+1`/task |
| **H3** ≥80% witnessed resolution | **PASS** — `108/108` (100%) |
| **H4** beats random probe at equal budget | **PASS** — active `0` FP with `108` queries; passive `7` FP with `412` queries |
| **H5** S5 preserved | **PASS** — solve `0.8576` both; false alarms `0.3397` both; `18/18` witnessed resolved |

Paired hold: solve ACTIVE vs AW `5–0–19` (`p=0.0625`); false accepts `5–0–19`.

---

## 4. Why the result is causal

- **The routing is unchanged.** ACTIVE is a post-hoc validation of the accepted program; the first-tried strategy and false-alarm rate are byte-for-byte the PRIM-33 baseline. The false-alarm metric is identical (`0.2089`), so the improvement is not a routing artifact.
- **The witness choice matters.** Active used only `108` queries (`8.0%` of tasks) and removed all 7 false accepts. Passive used `412` queries (one per ambiguous pair) and removed none. Random labels do not reliably separate the two programs; a disagreement witness does.
- **No solve loss.** The active arm is slightly *better* (`+0.52` points) because it switches to the correct alternative on the false-accept tasks.
- **Not more computation.** Ops/task are `17,070 → 17,071`; the cost is label queries, reported separately.

---

## 5. Bounds and unresolved limitations

- **Active label access is assumed.** The environment can be queried at an arbitrary input. This is not available in every deployment; the query cost is `108` labels here.
- **Witness search is bounded.** 412 ambiguous pairs were found; only 108 had a witness within 300 random lists. The remaining 304 are **not distinguished on the probe domain**; they may be equivalent on the domain or require a better witness search. They are not counted as solved by the guard.
- **Constructed algebraic regime streams**, one host, one task grammar.
- **The passive control is intentionally weak**; it establishes that *witness choice* matters, not that all active-learning baselines are inferior.
- **External replication remains zero.** Internal verification and a fresh-seed run are not external replication.

---

## 6. Exact next objective — RSI-PRIM-36

**Query-efficient identifiability under a label budget, and cross-domain transfer.**

1. **Witness search efficiency.** Replace random witness search with a targeted search over program structure (e.g., inputs that make guarded ratios or residual terms active); measure witnesses found per query and total labels.
2. **Only query when it matters.** Estimate hidden-wrong risk from program disagreement and accept without a query when the pair is likely equivalent; test a precision/recall tradeoff at `25%`, `50%`, and `100%` of the current query budget.
3. **String-domain active probes.** Apply the same witness/query mechanism to the string feature basis; test whether active identifiability transfers across domains.
4. **Non-identifying register.** Preserve the 304 pairs with no witness as a named set; determine whether they are semantically equivalent on the domain or need a stronger search.
5. **Cost-aware comparison.** Compare active witnesses against passive random labels, structural probes, and a human-designed probe set at matched label budget.

A new preregistration and new held-out seeds are required. The PRIM-35 result must not be promoted beyond its constructed-domain, active-label-access scope.

---

## 7. Evidence

| artifact | contents |
|---|---|
| `PRIM35_PREREGISTRATION.json` + `.tsq/.tsr` | frozen hypotheses, seeds, code hashes, RFC-3161 |
| `PRIM35_RESULTS.json` | aggregates, paired tests, gates, verdict |
| `PRIM35_ROWS.json` | per-stream metrics for AW/ACTIVE/PASSIVE |
| `PRIM35_GATE_TABLE.json` | machine-readable gate decisions |
| `verify_prim35_offline.py` | independent aggregate, paired, gate and query-count replay |
| `PUBLIC_DISCLOSURE.md` | public status and bounded claim |

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
