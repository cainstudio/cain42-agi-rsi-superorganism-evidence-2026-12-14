# CAIN-42 `RSI-RESID-2` — Modular Architecture Specification

**Organization:** FIRME AI CORPORATION  
**Standing Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**Package Root:** `cain/resid2/` (6 zero-dependency stdlib modules + orchestrator)

---

## 1. Layer Mapping Against the 14-Layer Architecture Requirement

| Layer | Module | Sharing / Isolation Boundary | Causal Responsibility |
|---|---|---|---|
| **1. Typed Knowledge Representation** | `core.py`, `typed_combinators.py` | **Shared contract, domain-specialized atoms** | Canonical algebraic `Term` multisets + strictly typed `TypedOp(in_type, out_type)` for `INT`, `SEQ`, `TREE`. |
| **2. Primitive Invention** | `noise_residual.py`, `typed_combinators.py` | **Specialized per substrate** | $O(|\mathcal{P}|)$ exact/robust quotienting + depth-2 typed combinator synthesis with dev-only validation. |
| **3. Residual Decomposition** | `noise_residual.py`, `typed_combinators.py` | **Shared principle, domain-specialized operator** | Multiplicative peeling (`y/u`), Jacobian-normalized 3×3 determinant annihilation (`det([u,a·b,y])`), bidirectional forward-lifting & backward-peeling on typed pipelines. |
| **4. Compositional Reasoning** | `typed_combinators.py`, `regime_intelligence.py` | **Shared** | Multi-generation Gen-1/Gen-2 composition + compositional-participation tracking (`is_compositional_use`). |
| **5. Structural Equivalence** | `core.py`, `typed_combinators.py` | **Shared witness/canonical interface** | Canonical factor-multiset deduplication (algebraic) + behavioral witness-bank pruning (`rev>>rev == id`, `mirror>>mirror == id`). |
| **6. Uncertainty Estimation** | `core.py`, `noise_residual.py` | **Shared `ResidualCertificate`** | Explicit `model_mode`, inlier fraction, max/median residual, relative L1, confidence, and anti-systematic-bias check. |
| **7. Diagnostic Probing** | `noise_residual.py`, `typed_combinators.py` | **Shared interface** | 2-anchor outlier-immune probing + witness separation + OOD shifted hidden evaluation. |
| **8. Regime Intelligence** | `regime_intelligence.py` | **Shared across streams** | `COMPOSITIONAL_REUSE_SHIFT_DETECTOR` with dual independent beliefs (`old_regime_conf`, `new_regime_comp_conf`) and `born_in_probation` cohort separation. |
| **9. Strategic Memory & Forgetting** | `regime_intelligence.py` | **Shared bounded-capacity engine (`K=6`)** | Binary-composition working-memory invariant (`p_min=2` probationary slots via redundant-composite parking), reversible cold-archive rollback, and non-compositional distractor cooldown. |
| **10. Meta-Policy Adaptation** | `meta_evolution.py` | **Isolated Level-3 controller** | Strict 3-level hierarchy: `L1` primitives, `L2PolicyState` ($\theta_t$), `L3MetaUpdateLaw` ($\phi$) evolved on dev-only streams with reversible rollback hooks. |
| **11. Cross-Domain Transfer** | `typed_combinators.py` | **Shared domain-agnostic engine** | Zero domain-specific branches in `TypedResidualEngine` across `FUNC_PIPE`, `SEQ_XFORM`, and `TREE_REWRITE`. |
| **12. Recursive Inheritance** | `meta_evolution.py` | **Isolated inheritance ledger** | Separates concrete primitive transfer (audited for positive & negative transfer) from third-order meta-policy inheritance ($\phi^*$ transferred with 0 copied primitives). |
| **13. Independent Verification** | `verify_resid2_offline.py` | **Physically isolated (0 CAIN imports)** | Re-implements all evaluators, static type checker, certificate checks, statistics, Merkle/Ed25519 checks, and 10/10 tamper tests. |
| **14. Governance & Authorization** | `core.py` (`GovernanceGate`) | **Mandatory wrapping layer** | `AGENT PROPOSES -> CAIN DECIDES -> MCPGATE ENFORCES -> SYSTEM EXECUTES -> EVIDENCE REMEMBERS`; enforces action allowlist and `200M` compute cap fail-closed. |

---

## 2. Failure Containment & Modularity Findings

1. **Pre-execution type isolation (`TypeCheckError`):** Invalid cross-domain compositions (`rev(TREE)`, `mirror_tree(SEQ)`, `inc(TREE)`, `prefix_sum(INT)`) are rejected at composition time (`4/4`) before any execution or pool contamination occurs.
2. **Leakage isolation (`ProtectedTaskView`):** AST inspection in `verify_resid2_offline.py` verifies `ProtectedTaskView` physically declares no `hidden_eval` field, ensuring solvers and L2/L3 controllers observe ONLY visible data and execution telemetry.
3. **Failure containment across memory vs solver layers:** Separating `RegimeMemoryController` (Layer 8–9) from `NOISE_ROBUST_UNIFIED` (Layer 3–6) allowed `H1` (`PASS`) and `H2–H5` (`PASS`) to succeed cleanly even while revealing `H7` (`PARTIAL`) — namely, that when Layer 3 already includes an exact fast-path Stage 1, static `FROZEN_RESID2_L2` avoids the 1-task escalation cost of dynamic routing on trap-light phases while paying `18%` more ops.
