# RSI-HO-7 GATE ASSESSMENT

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

| Gate | Verdict | Evidence |
|---|---|---|
| A. RSI-HO-6 forensic integrity | **PASS** | `verify_ho6_offline.py` 8/8: timestamp, prereg hash, 6×24 rows, H1 recomputed, verdict rule, Merkle, Ed25519 |
| B. Causal explanation of HO6 selection failure | **PASS** | `HO6_FORENSIC_SELECTOR_ANALYSIS.json`: validation solve/levers favoured specialist; complexity penalty ≈0.021 flips to Q1; Q1 +0.119 on untouched domains |
| C. Successful cold-start/complexity selection | **FAIL (strict gate)** | HO7: complexity selector +0.1503 (CI +0.0751 to +0.2255; Holm p=0.000118) but 1.165× ops > 1.10 gate |
| D. New predictive meta-discovery architecture | **PARTIAL** | Complexity-penalized selector tested; it predicts Q1 correctly and improves capability, but not within compute budget |
| E. Superior future-successor prediction | **FAIL** | Strict preregistered gate not met (compute ratio); direct Q1 selector +0.0868 with CI crossing zero |
| F. Higher-order RSI | **NOT SUPPORTED** | RSI-SO-3 adaptive trigger selection: 0.8712/0.8788 vs fixed 0.8788/0.8939; 3.6–3.8× compute |
| G. Six-generation compounding | **NOT ESTABLISHED** | Five executed generations; SO-2 preregistration text said six (D1) |
| H. Novel primitive invention | **PASS (bounded)** | V5 WINDOW_SPAN/LATCH; V6 WINDOW_KTH; verified, test-gated |
| I. Nonlinear/compositional discovery | **PASS (bounded)** | SO-4 P3: V5+V6 − V5 = +0.0818/+0.1045, CI > 0 |
| J. Unseen-domain generalization | **PARTIAL** | HO6 5 unseen domains; HO7 improves selected capability, but compute gate fails |
| K. Autonomous scientific methodology improvement | **PARTIAL / SCAFFOLD** | One executed forensic→selector→confirm loop; not an independent scientist |
| L. Adaptive memory / useful forgetting | **FAIL (null)** | NO_FAILURE_MEMORY / NO_META_DIAGNOSIS matched or beat FULL; no marginal gain |
| M. Compute-matched superiority | **FAIL for HO7 selector** | 1.165× > 1.10× gate; capability gain is real but not compute-matched |
| N. Independent adversarial evaluation | **PARTIAL** | Standalone verifiers, blinded evaluator in HO6, zero-FP gates; no external auditor |
| O. Unaffiliated external replication | **BLOCKED** | 0 external replications; package and verifier published |
| P. Improvement of the intelligence-production process | **PARTIAL** | SO-2/SO-4 mechanism acquisition supported; HO7 selection fix fails compute gate |

## Exact HO7 boundary

The selection failure is **solved in capability terms** and **not solved in
compute terms**. The complexity selector chooses Q1 and gains +0.1503 on five
untouched domains, but it spends 16.5% more than the HO6 selector. The
preregistered gate required ≤10%. A cheaper direct Q1 selector gains +0.0868
with a confidence interval that includes zero. Therefore no tested selector
passes both gates. The threshold was not lowered.

The next experiment must produce the Q1-level capability **inside** the 1.10×
budget, ideally by instantiating Q1 directly or pruning the specialist's extra
levers before evaluation, and must be preregistered on fresh seeds.
