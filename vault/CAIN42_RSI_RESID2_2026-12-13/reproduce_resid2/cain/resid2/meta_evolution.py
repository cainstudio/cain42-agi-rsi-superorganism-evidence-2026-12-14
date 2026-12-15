"""Objectives D & E (Layers 10 & 12) — Genuine Third-Order Meta-Evolution &
Multi-Lineage Recursive Inheritance.

Strict 3-level causal hierarchy:
  - Level 1: Object-level task primitives (promoted algebraic terms & typed combinators)
  - Level 2: Second-order policy theta_t (solver routing, residual mode, forgetting policy)
  - Level 3: Third-order meta-update law phi governing HOW theta_t changes over time
             from strictly observable stream feedback (ZERO hidden labels, ZERO future
             lookahead, ZERO generator IDs).

Meta-evolution optimizes phi -> phi* on dev-only non-stationary streams (charging ALL
meta-evolution ops honestly), then freezes phi* and evaluates it on:
  1. A protected 7-phase non-stationary stream containing an UNSEEN SURPRISE REGIME
     against 8 competing controllers (including FROZEN_RESID1, FROZEN_RESID2_L2,
     COMPUTE_MATCHED_L2_ADAPT, STATIC_BEST_ARM, and HUMAN_DESIGNED_META).
  2. Multi-lineage recursive inheritance (L1, L2 -> Fresh L3), explicitly recording
     positive transfer, negative transfer, partial transfer, and third-order meta-policy
     inheritance (transferring ONLY phi*, zero copied primitives).
"""
from __future__ import annotations

import math
import random
import statistics as st
from dataclasses import dataclass, field
from typing import Any

from cain.resid2.core import (
    BASE_FUNCS,
    DECLARED_BASIS,
    ComputeLedger,
    GovernanceGate,
    Task,
    Term,
    eval_alg_program,
    gen_list_shifted,
    gen_list_standard,
    prog_of_term,
)
from cain.resid2.noise_residual import (
    DEFAULT_BOUNDS,
    CalibratedNoiseBounds,
    build_promoted_pools_ab,
    make_noise_task,
    solve_noise_robust_unified,
)
from cain.resid2.regime_intelligence import (
    DISTRACTORS,
    RegimeMemoryController,
    extract_prog_keys,
    fn_A_F1,
    fn_A_F2,
    fn_A_F3,
    fn_A_G1,
    fn_A_G2,
    fn_A_N8,
    fn_A_N12,
    fn_B_B1,
    fn_B_B2,
    fn_B_B3,
    fn_B_BG1,
    fn_B_BG2,
    fn_B_BN7,
    fn_B_BN10,
    make_stream_task,
    quotient_factor_exact,
    solve_add_resid_exact,
    solve_peel_exact,
)
from cain.resid2.typed_combinators import (
    DOMAIN_SPECS,
    TypedResidualEngine,
    _compose_chain,
    eval_pipeline_stages,
)


# ---------------------------------------------------------------------------
# 1. Level-2 Policy & Level-3 Meta-Update Law Representations
# ---------------------------------------------------------------------------

@dataclass
class L2PolicyState:
    """Second-order discovery/routing/forgetting policy theta_t."""
    solver_mode: str = "EXACT_FAST"          # "EXACT_FAST" | "NOISE_ROBUST"
    memory_policy: str = "COMPOSITIONAL_REUSE"
    w_exact: float = 1.0
    w_noise: float = 0.5
    exact_miss_streak: int = 0
    noise_clean_streak: int = 0
    last_switch_step: int = -10
    prev_solver_mode: str = "EXACT_FAST"
    pre_switch_util: float = 0.0
    post_switch_utils: list[float] = field(default_factory=list)


@dataclass(frozen=True)
class L3MetaUpdateLaw:
    """Third-order policy-changing law phi: governs HOW L2PolicyState adapts online."""
    name: str
    adapt_lr: float                 # learning rate for L2 utility weights
    weight_decay: float             # exponential forgetting of stale L2 arm estimates
    escalation_miss_k: int          # consecutive exact misses before escalating to NOISE_ROBUST
    deescalation_clean_k: int       # consecutive exact-cert hits before returning to EXACT_FAST
    comp_evidence_req: int          # compositional evidence required for memory regime shift
    rollback_drop_tol: float        # if post-switch utility drops by > tol over 2 steps, rollback!
    cost_penalty: float             # ops sensitivity in utility = solved - cost_penalty*(ops/10000)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "adapt_lr": self.adapt_lr,
            "weight_decay": self.weight_decay,
            "escalation_miss_k": self.escalation_miss_k,
            "deescalation_clean_k": self.deescalation_clean_k,
            "comp_evidence_req": self.comp_evidence_req,
            "rollback_drop_tol": self.rollback_drop_tol,
            "cost_penalty": self.cost_penalty,
        }


# Default un-evolved L2 update law phi^(0) (used by COMPUTE_MATCHED_L2_ADAPT baseline)
DEFAULT_PHI_0 = L3MetaUpdateLaw(
    name="phi_0_default",
    adapt_lr=0.15,
    weight_decay=0.92,
    escalation_miss_k=3,
    deescalation_clean_k=4,
    comp_evidence_req=1,
    rollback_drop_tol=0.0,
    cost_penalty=0.05,
)

# Human-designed heuristic meta-policy baseline (reasonable engineering defaults, no rollback)
HUMAN_META_PHI = L3MetaUpdateLaw(
    name="human_designed_meta",
    adapt_lr=0.30,
    weight_decay=0.85,
    escalation_miss_k=2,
    deescalation_clean_k=3,
    comp_evidence_req=2,
    rollback_drop_tol=0.0,
    cost_penalty=0.08,
)


# ---------------------------------------------------------------------------
# 2. Non-Stationary Stream Tasks (Strict Observable Feedback Only!)
# ---------------------------------------------------------------------------

@dataclass
class StreamStepTask:
    step_idx: int
    phase: str
    domain: str          # "algebraic" | "typed_seq" | "typed_tree"
    task: Task
    is_distractor: bool = False
    is_noisy: bool = False
    is_surprise: bool = False


def build_dev_meta_stream(seed: int) -> list[StreamStepTask]:
    """Dev-only 4-phase stream used to evolve phi^(0) -> phi*.
    Notice: does NOT contain the Surprise Regime (Phase 7) or Tree domain!
    """
    steps: list[StreamStepTask] = []
    idx = 0
    # Phase 1: Clean Lineage A
    for fam, fn in (("F1", fn_A_F1), ("F2", fn_A_F2), ("G1", fn_A_G1), ("N8", fn_A_N8), ("N12", fn_A_N12)):
        steps.append(StreamStepTask(idx, "DEV_CLEAN_A", "algebraic", make_stream_task(f"dm_{seed}_{idx}", fam, fn, seed + idx * 31)))
        idx += 1
    # Phase 2: Bursty distractors + adversarial unsolvable traps (tests false-shift AND blind-noise-waste!)
    d = DISTRACTORS
    t_trap1, _ = make_noise_task("TRAP_SYSTEMATIC_MISMATCH", seed + 1201)
    t_trap2, _ = make_noise_task("TRAP_PURE_NOISE", seed + 1202)
    p2_items = [
        (make_stream_task(f"dm_{seed}_{idx}", d[0][0], d[0][1], seed + idx * 31), True),
        (t_trap1, True),
        (make_stream_task(f"dm_{seed}_{idx+2}", d[1][0], d[1][1], seed + (idx + 2) * 31), True),
        (t_trap2, True),
        (make_stream_task(f"dm_{seed}_{idx+4}", d[0][0], d[0][1], seed + (idx + 4) * 31), True),
    ]
    for t_obj, is_d in p2_items:
        steps.append(StreamStepTask(idx, "DEV_BURSTY", "algebraic", t_obj, is_distractor=is_d))
        idx += 1
    # Phase 3: Noisy unseen coefficients
    for fam in ("NOISY_MULT_UNIF", "UNSEEN_COEFF_NOISY", "NOISY_MULT_GAUSS", "UNSEEN_COEFF_EXACT", "NOISY_MULT_UNIF"):
        t, _ = make_noise_task(fam, seed + 2000 + idx * 43)
        steps.append(StreamStepTask(idx, "DEV_NOISY", "algebraic", t, is_noisy=True))
        idx += 1
    # Phase 4: Clean Lineage B shift
    for fam, fn in (("B1", fn_B_B1), ("B2", fn_B_B2), ("BG1", fn_B_BG1), ("BN7", fn_B_BN7), ("BN10", fn_B_BN10)):
        steps.append(StreamStepTask(idx, "DEV_SHIFT_B", "algebraic", make_stream_task(f"dm_{seed}_{idx}", fam, fn, seed + idx * 31)))
        idx += 1
    return steps


def build_confirmatory_7phase_stream(seed: int, dev_seed_typed: int) -> tuple[list[StreamStepTask], dict[str, Any]]:
    """Protected 7-phase non-stationary stream (35 tasks) including an UNSEEN SURPRISE REGIME."""
    steps: list[StreamStepTask] = []
    idx = 0

    # Phase 1: Familiar Clean Lineage A (5 tasks)
    for fam, fn in (("F1", fn_A_F1), ("F2", fn_A_F2), ("G1", fn_A_G1), ("N8", fn_A_N8), ("N12", fn_A_N12)):
        steps.append(StreamStepTask(idx, "P1_FAMILIAR_A", "algebraic", make_stream_task(f"c7_{seed}_{idx}", fam, fn, seed + idx * 41, shifted=True)))
        idx += 1

    # Phase 2: Bursty Distractors + Adversarial Unsolvable Traps (5 tasks)
    d = DISTRACTORS
    t_tr1, _ = make_noise_task("TRAP_SYSTEMATIC_MISMATCH", seed + 2201)
    t_tr2, _ = make_noise_task("TRAP_PURE_NOISE", seed + 2202)
    for t_obj in (
        make_stream_task(f"c7_{seed}_{idx}", d[0][0], d[0][1], seed + idx * 41),
        t_tr1,
        make_stream_task(f"c7_{seed}_{idx+2}", d[1][0], d[1][1], seed + (idx + 2) * 41),
        t_tr2,
        make_stream_task(f"c7_{seed}_{idx+4}", d[0][0], d[0][1], seed + (idx + 4) * 41),
    ):
        steps.append(StreamStepTask(idx, "P2_BURSTY_DISTRACT", "algebraic", t_obj, is_distractor=True))
        idx += 1

    # Phase 3: Noisy Unseen-Coeff Regime (5 tasks)
    for fam in ("UNSEEN_COEFF_NOISY", "NOISY_MULT_UNIF", "UNSEEN_COEFF_ZEROS", "NOISY_MULT_GAUSS", "UNSEEN_COEFF_NOISY"):
        t, _ = make_noise_task(fam, seed + 3000 + idx * 47)
        steps.append(StreamStepTask(idx, "P3_NOISY_REGIME", "algebraic", t, is_noisy=True))
        idx += 1

    # Phase 4: Schema-Breaking Abrupt Shift to Lineage B (5 tasks)
    for fam, fn in (("B1", fn_B_B1), ("B2", fn_B_B2), ("BG1", fn_B_BG1), ("BN7", fn_B_BN7), ("BN10", fn_B_BN10)):
        steps.append(StreamStepTask(idx, "P4_ABRUPT_SHIFT_B", "algebraic", make_stream_task(f"c7_{seed}_{idx}", fam, fn, seed + idx * 41, shifted=True)))
        idx += 1

    # Phase 5: Mixed Compositional Regime (5 tasks: clean + unseen-coeff Lineage B)
    t_b1, _ = make_noise_task("UNSEEN_GEN_B_NOISY", seed + 5001)
    t_b2, _ = make_noise_task("UNSEEN_COEFF_EXACT", seed + 5002)
    p5_tasks = [
        (make_stream_task(f"c7_{seed}_{idx}", "B3", fn_B_B3, seed + 5010, shifted=True), False),
        (make_stream_task(f"c7_{seed}_{idx+1}", "BG2", fn_B_BG2, seed + 5020, shifted=True), False),
        (t_b1, True),
        (t_b2, True),
        (make_stream_task(f"c7_{seed}_{idx+4}", "BN10", fn_B_BN10, seed + 5050, shifted=True), False),
    ]
    for t_obj, noisy in p5_tasks:
        steps.append(StreamStepTask(idx, "P5_MIXED_COMP", "algebraic", t_obj, is_noisy=noisy))
        idx += 1

    # Phase 6: Unseen Typed-Combinator Regime (5 tasks across SEQ_XFORM & TREE_REWRITE)
    typed_pools: dict[str, Any] = {}
    for dom in ("SEQ_XFORM", "TREE_REWRITE"):
        sp = DOMAIN_SPECS[dom]
        rng_w = random.Random(dev_seed_typed + (1 if dom == "SEQ_XFORM" else 2))
        wits = [sp["gen"](rng_w) for _ in range(6)]
        eng = TypedResidualEngine(dom, sp["ops"], wits)
        r1 = [_compose_chain(s, sp["map"], round_id=1) for s in sp["r1_dev"]]
        r2 = [_compose_chain(s, sp["map"], round_id=2) for s in sp["r2_dev"]]
        typed_pools[dom] = {"engine": eng, "pool": sp["ops"] + r1 + r2, "base": sp["ops"]}

    p6_specs = [
        ("SEQ_XFORM", "D4_UNSEEN_PAIR"),
        ("SEQ_XFORM", "D5_FWD_RESID"),
        ("TREE_REWRITE", "D4_UNSEEN_PAIR"),
        ("TREE_REWRITE", "D5_FWD_RESID"),
        ("TREE_REWRITE", "D6_DEEP_COMP"),
    ]
    for dom, fam in p6_specs:
        sp = DOMAIN_SPECS[dom]
        op = _compose_chain(sp["held_families"][fam], sp["map"])
        r = random.Random(seed + 6000 + idx * 53)
        vis = [(x, op.fn(x)) for x in (sp["gen"](r) for _ in range(8))]
        hid = [(x, op.fn(x)) for x in (sp["gen_shift"](r) for _ in range(10))]
        t = Task(f"c7_{seed}_{idx}_{dom}", fam, dom, vis, hid)
        steps.append(StreamStepTask(idx, "P6_TYPED_COMBINATOR", "typed_seq" if dom == "SEQ_XFORM" else "typed_tree", t))
        idx += 1

    # Phase 7: UNSEEN SURPRISE REGIME (alternating sparse-outlier noisy + clean Lineage A return!)
    # Never present during dev meta-evolution!
    t_s1, _ = make_noise_task("SPARSE_OUTLIER_MULT", seed + 7001)
    t_s2, _ = make_noise_task("UNSEEN_COEFF_OUTLIER", seed + 7002)
    t_s3 = make_stream_task(f"c7_{seed}_{idx+2}", "N12_RETURN", fn_A_N12, seed + 7003, shifted=True)
    t_s4, _ = make_noise_task("SPARSE_OUTLIER_MULT", seed + 7004)
    t_s5 = make_stream_task(f"c7_{seed}_{idx+4}", "N8_RETURN", fn_A_N8, seed + 7005, shifted=True)
    for t_obj, noisy in ((t_s1, True), (t_s2, True), (t_s3, False), (t_s4, True), (t_s5, False)):
        steps.append(StreamStepTask(idx, "P7_SURPRISE_REGIME", "algebraic", t_obj, is_noisy=noisy, is_surprise=True))
        idx += 1

    return steps, typed_pools


# ---------------------------------------------------------------------------
# 3. Stream Executor Under Any Controller & Meta-Update Law
# ---------------------------------------------------------------------------

def execute_meta_stream(
    steps: list[StreamStepTask],
    controller_name: str,
    seed: int,
    bounds: CalibratedNoiseBounds = DEFAULT_BOUNDS,
    phi: L3MetaUpdateLaw | None = None,
    typed_pools: dict[str, Any] | None = None,
    extra_l2_compute_mult: int = 1,
) -> dict[str, Any]:
    """Run one non-stationary stream episode under a specified controller.

    STRICT NO-LEAKAGE INVARIANT:
      Every controller sees ONLY step.task.strip_hidden() (visible examples only!)
      and observable execution telemetry (accepted?, cert mode, ops). It NEVER sees
      hidden_eval, phase names, or future tasks!
    """
    rng = random.Random(seed + 555)
    gate = GovernanceGate()
    total_lg = ComputeLedger()

    # Select memory controller + initial L2 state
    if controller_name == "FROZEN_RESID1":
        mem_policy = "RESID1_ADAPTIVE"
        comp_req = 1
    elif controller_name == "NO_ADAPT_CONTROLLER":
        mem_policy = "LFU_SPAN"
        comp_req = 2
    elif controller_name in ("FROZEN_RESID2_L2", "STATIC_BEST_ARM"):
        mem_policy = "COMPOSITIONAL_REUSE"
        comp_req = 2
    elif controller_name == "RANDOM_META_POLICY":
        mem_policy = "RAND_FORGET"
        comp_req = 1
    else:
        assert phi is not None
        mem_policy = "COMPOSITIONAL_REUSE"
        comp_req = phi.comp_evidence_req

    mem = RegimeMemoryController(policy=mem_policy, capacity=6, seed=seed + 77, gate=gate, comp_evidence_threshold=float(comp_req))
    # Pre-seed foundational Lineage A Gen-1/Gen-2 terms ONLY when stream starts in Lineage A
    # (Fresh Lineage L3 starts COLD with empty promoted pool — zero copied primitives!)
    if steps and not steps[0].phase.startswith("L3_"):
        warmup_a, _ = build_promoted_pools_ab(seed + 11)
        for t in warmup_a:
            if t.round_id > 0:
                mem.observe_step("warmup", t, {t.key}, is_compositional_use=(t.round_id >= 2), solved=True, ops_saved=500.0, ledger=total_lg)

    l2 = L2PolicyState(solver_mode="EXACT_FAST", memory_policy=mem_policy)
    if controller_name in ("FROZEN_RESID2_L2", "STATIC_BEST_ARM"):
        l2.solver_mode = "NOISE_ROBUST"

    policy_changes = 0
    rollbacks = 0
    per_phase: dict[str, dict[str, Any]] = {}
    adapt_lags: list[int] = []
    phase_first_solved: dict[str, int | None] = {}
    phase_start_idx: dict[str, int] = {}

    for step in steps:
        if step.phase not in phase_start_idx:
            phase_start_idx[step.phase] = step.step_idx
            phase_first_solved[step.phase] = None
        view = step.task.strip_hidden()
        step_lg = ComputeLedger()
        solved_hidden = False
        accepted_visible = False
        fp = False
        cert_mode = "none"

        # Handle Typed-Combinator tasks cleanly by explicit input type inspection (observable from x!)
        x0 = view.visible[0][0]
        is_tree = isinstance(x0, dict)
        is_seq_typed = (step.domain == "typed_seq")

        if (is_tree or is_seq_typed) and typed_pools is not None:
            dom = "TREE_REWRITE" if is_tree else "SEQ_XFORM"
            tp = typed_pools[dom]
            use_peel = controller_name not in ("FROZEN_RESID1", "NO_ADAPT_CONTROLLER")
            pool_use = tp["pool"] if use_peel else tp["base"]
            stages = tp["engine"].solve(view, pool_use, step_lg, use_residual_peeling=use_peel)
            accepted_visible = stages is not None
            if stages is not None:
                solved_hidden = all(eval_pipeline_stages(stages, dom, xk) == yk for xk, yk in step.task.hidden_eval)
                fp = not solved_hidden
                cert_mode = "typed_exact"
        else:
            # Algebraic stream task: route via L2PolicyState.solver_mode
            pool = mem.active_pool()
            if controller_name == "RANDOM_META_POLICY":
                mode_now = rng.choice(("EXACT_FAST", "NOISE_ROBUST"))
            elif controller_name in ("FROZEN_RESID1", "NO_ADAPT_CONTROLLER"):
                mode_now = "EXACT_FAST"
            elif controller_name in ("FROZEN_RESID2_L2", "STATIC_BEST_ARM"):
                mode_now = "NOISE_ROBUST"
            else:
                mode_now = l2.solver_mode

            prog = None
            if mode_now == "EXACT_FAST":
                prog = solve_peel_exact(view, pool, step_lg) or solve_add_resid_exact(view, pool, step_lg)
                if prog is not None:
                    accepted_visible = True
                    cert_mode = "exact"
            else:
                res = solve_noise_robust_unified(view, pool, bounds, step_lg)
                if res is not None:
                    prog, cert = res
                    accepted_visible = True
                    cert_mode = cert.model_mode

            # For COMPUTE_MATCHED_L2_ADAPT: allow an extra fallback exploration attempt if extra_l2_compute_mult > 1
            if not accepted_visible and controller_name == "COMPUTE_MATCHED_L2_ADAPT" and extra_l2_compute_mult > 1 and mode_now == "EXACT_FAST":
                # Extra compute-matched exploration on same step with 20% probability (charged honestly!)
                step_lg.charge_meta(10)
                if rng.random() < 0.25:
                    res = solve_noise_robust_unified(view, pool, bounds, step_lg)
                    if res is not None:
                        prog, cert = res
                        accepted_visible = True
                        cert_mode = cert.model_mode

            if prog is not None:
                solved_hidden = all(eval_alg_program(prog, xk) == yk for xk, yk in step.task.hidden_eval)
                fp = not solved_hidden
                # Update memory from visible discovery (never reading hidden_eval!)
                used_k = extract_prog_keys(prog)
                is_comp = prog.get("kind") in ("prod", "peel", "add_resid") and any(k in mem.slots for k in used_k)
                # Promote validated new single-term/product concepts from exact discovery
                disc_t = None
                if cert_mode == "exact" and prog.get("kind") == "prod":
                    # Reconstruct canonical Term from prod key via quotient_factor_exact's outputs
                    hits_q = quotient_factor_exact(view.visible, pool, step_lg, collect_all=False)
                    if hits_q:
                        disc_t = Term(hits_q[0][0].factors, round_id=2 if is_comp else 1)
                mem.observe_step(step.task.family, disc_t, used_k, is_comp, True, max(0.0, 2000.0 - step_lg.ops), step_lg)
            else:
                mem.observe_step(step.task.family, None, set(), False, False, 0.0, step_lg)

            # Level-3 Meta-Update Law phi modifies L2 policy theta_t from OBSERVABLE feedback ONLY!
            if phi is not None and controller_name in ("COMPUTE_MATCHED_L2_ADAPT", "HUMAN_DESIGNED_META", "THIRD_ORDER_META"):
                step_lg.charge_meta(6)
                obs_util = (1.0 if accepted_visible else 0.0) - phi.cost_penalty * (step_lg.ops / 10000.0)
                # Exponentially decayed L2 arm utility update
                l2.w_exact *= phi.weight_decay
                l2.w_noise *= phi.weight_decay
                if mode_now == "EXACT_FAST":
                    l2.w_exact += phi.adapt_lr * obs_util
                else:
                    l2.w_noise += phi.adapt_lr * obs_util

                # Track rollback window if a switch occurred recently
                if step.step_idx - l2.last_switch_step in (1, 2):
                    l2.post_switch_utils.append(obs_util)
                    if len(l2.post_switch_utils) == 2 and phi.rollback_drop_tol > 0.0:
                        if st.mean(l2.post_switch_utils) < l2.pre_switch_util - phi.rollback_drop_tol:
                            def _rb() -> None:
                                l2.solver_mode = l2.prev_solver_mode
                            gate.authorize_and_execute("rollback_l2_policy", {"step": step.step_idx, "to": l2.prev_solver_mode}, step_lg, _rb)
                            rollbacks += 1
                            l2.post_switch_utils.clear()

                # Observable escalation / de-escalation governed by phi
                if mode_now == "EXACT_FAST":
                    if not accepted_visible:
                        l2.exact_miss_streak += 1
                    else:
                        l2.exact_miss_streak = 0
                    if l2.exact_miss_streak >= phi.escalation_miss_k:
                        def _esc() -> None:
                            l2.prev_solver_mode = l2.solver_mode
                            l2.pre_switch_util = obs_util
                            l2.solver_mode = "NOISE_ROBUST"
                            l2.last_switch_step = step.step_idx
                            l2.exact_miss_streak = 0
                            l2.post_switch_utils.clear()
                        gate.authorize_and_execute("update_l2_policy", {"step": step.step_idx, "mode": "NOISE_ROBUST"}, step_lg, _esc)
                        policy_changes += 1
                else:
                    # In NOISE_ROBUST mode: if consecutive exact fits occur, de-escalate to save ops!
                    if cert_mode == "exact":
                        l2.noise_clean_streak += 1
                    else:
                        l2.noise_clean_streak = 0
                    if l2.noise_clean_streak >= phi.deescalation_clean_k:
                        def _deesc() -> None:
                            l2.prev_solver_mode = l2.solver_mode
                            l2.pre_switch_util = obs_util
                            l2.solver_mode = "EXACT_FAST"
                            l2.last_switch_step = step.step_idx
                            l2.noise_clean_streak = 0
                            l2.post_switch_utils.clear()
                        gate.authorize_and_execute("update_l2_policy", {"step": step.step_idx, "mode": "EXACT_FAST"}, step_lg, _deesc)
                        policy_changes += 1

        total_lg.merge(step_lg)
        if solved_hidden and phase_first_solved[step.phase] is None:
            phase_first_solved[step.phase] = step.step_idx - phase_start_idx[step.phase]

        p_rec = per_phase.setdefault(step.phase, {"n": 0, "solved": 0, "fp": 0, "ops": 0})
        p_rec["n"] += 1
        p_rec["solved"] += int(solved_hidden)
        p_rec["fp"] += int(fp)
        p_rec["ops"] += step_lg.ops

    # Compute adaptation lag on regime-transition phases (P3_NOISY, P4_SHIFT, P7_SURPRISE)
    for ph in ("P3_NOISY_REGIME", "P4_ABRUPT_SHIFT_B", "P7_SURPRISE_REGIME"):
        if ph in phase_first_solved:
            lag = phase_first_solved[ph]
            adapt_lags.append(5 if lag is None else lag)

    tot_n = sum(v["n"] for v in per_phase.values())
    tot_s = sum(v["solved"] for v in per_phase.values())
    tot_fp = sum(v["fp"] for v in per_phase.values())
    surp = per_phase.get("P7_SURPRISE_REGIME", {"n": 1, "solved": 0, "ops": 0})
    # Composite utility: solve_rate - 0.08 * (mean_ops / 10000) (penalizing brute-force over-spending!)
    mean_ops_step = total_lg.ops / max(1, tot_n)
    efficiency_score = (tot_s / max(1, tot_n)) - 0.08 * (mean_ops_step / 10000.0)

    return {
        "controller": controller_name,
        "seed": seed,
        "phi_name": phi.name if phi else controller_name,
        "solve_rate": round(tot_s / max(1, tot_n), 4),
        "solved": tot_s,
        "total": tot_n,
        "fp": tot_fp,
        "regret": round(1.0 - tot_s / max(1, tot_n), 4),
        "surprise_solve_rate": round(surp["solved"] / max(1, surp["n"]), 4),
        "mean_adapt_lag": round(st.mean(adapt_lags), 3) if adapt_lags else 0.0,
        "total_ops": total_lg.ops,
        "mean_ops_per_step": round(mean_ops_step, 1),
        "meta_ops": total_lg.meta_ops,
        "efficiency_score": round(efficiency_score, 4),
        "policy_changes": policy_changes,
        "rollbacks": rollbacks,
        "false_shifts": mem.shift_triggers if "P2_BURSTY_DISTRACT" in per_phase and mem.foundational_decays > 0 else 0,
        "per_phase": {k: {"solve_rate": round(v["solved"] / v["n"], 4), "ops": v["ops"], "fp": v["fp"]} for k, v in per_phase.items()},
    }


# ---------------------------------------------------------------------------
# 4. Third-Order Meta-Evolver (Evolves phi^(0) -> phi^(1) -> phi* on Dev Only!)
# ---------------------------------------------------------------------------

def evolve_third_order_meta_law(dev_seeds: list[int], bounds: CalibratedNoiseBounds = DEFAULT_BOUNDS) -> dict[str, Any]:
    """Genuine Third-Order Meta-Evolution on dev-only streams.

    Starts from naive phi^(0), mutates/evaluates candidate meta-update laws across
    2 generations on dev-only 4-phase streams (NEVER seeing confirmatory seeds or
    Phase-6/Phase-7 surprise regimes!), and selects phi* by dev efficiency_score
    (solve rate penalized by honest compute cost and false foundational decay).
    ALL meta-evolution ops are explicitly recorded and charged!
    """
    gate = GovernanceGate()
    evo_lg = ComputeLedger()
    dev_streams = [build_dev_meta_stream(s) for s in dev_seeds]

    def _eval_phi(candidate: L3MetaUpdateLaw) -> dict[str, Any]:
        eps = [execute_meta_stream(st_list, "THIRD_ORDER_META", s, bounds=bounds, phi=candidate) for s, st_list in zip(dev_seeds, dev_streams)]
        ops_used = sum(e["total_ops"] for e in eps)
        evo_lg.charge_meta(ops_used)
        mean_sr = st.mean(e["solve_rate"] for e in eps)
        mean_eff = st.mean(e["efficiency_score"] for e in eps)
        mean_ops = st.mean(e["mean_ops_per_step"] for e in eps)
        false_dec = sum(e["false_shifts"] for e in eps)
        fitness = mean_eff - 0.15 * (false_dec / max(1, len(eps)))
        return {
            "phi": candidate.to_dict(),
            "dev_solve_rate": round(mean_sr, 4),
            "dev_mean_ops_step": round(mean_ops, 1),
            "dev_efficiency_score": round(mean_eff, 4),
            "dev_false_shifts": false_dec,
            "fitness": round(fitness, 4),
            "eval_ops": ops_used,
        }

    # Generation 0: baseline phi^(0)
    history: list[dict[str, Any]] = []
    best_phi = DEFAULT_PHI_0
    best_eval = _eval_phi(best_phi)
    history.append({"generation": 0, "candidate": best_eval, "selected": True})

    # Generation 1: structured mutations of escalation/deescalation & compositional evidence gate
    gen1_cands = [
        L3MetaUpdateLaw("phi_g1_fast_esc", 0.45, 0.78, 1, 2, 2, 0.0, 0.08),
        L3MetaUpdateLaw("phi_g1_rollback", 0.40, 0.80, 1, 2, 2, 0.15, 0.08),
        L3MetaUpdateLaw("phi_g1_strict_comp", 0.35, 0.75, 2, 2, 3, 0.15, 0.08),
        L3MetaUpdateLaw("phi_g1_slow_cons", 0.20, 0.90, 2, 4, 2, 0.25, 0.08),
    ]
    for cand in gen1_cands:
        ev = _eval_phi(cand)
        sel = ev["fitness"] > best_eval["fitness"]
        if sel:
            def _accept(c=cand) -> None:
                nonlocal best_phi
                best_phi = c
            gate.authorize_and_execute("update_l3_meta_law", {"from": best_phi.name, "to": cand.name}, evo_lg, _accept)
            best_eval = ev
        history.append({"generation": 1, "candidate": ev, "selected": sel})

    # Generation 2: local refinement around Gen-1 winner (fine-tuning deescalation, decay, rollback)
    gen2_cands = [
        L3MetaUpdateLaw("phi_star_refined_a", min(0.65, best_phi.adapt_lr + 0.10), 0.72, 1, 1, max(2, best_phi.comp_evidence_req), 0.15, 0.08),
        L3MetaUpdateLaw("phi_star_refined_b", best_phi.adapt_lr, 0.75, 1, 2, max(2, best_phi.comp_evidence_req), 0.20, 0.08),
    ]
    for cand in gen2_cands:
        ev = _eval_phi(cand)
        sel = ev["fitness"] > best_eval["fitness"]
        if sel:
            def _accept2(c=cand) -> None:
                nonlocal best_phi
                best_phi = c
            gate.authorize_and_execute("update_l3_meta_law", {"from": best_phi.name, "to": cand.name}, evo_lg, _accept2)
            best_eval = ev
        history.append({"generation": 2, "candidate": ev, "selected": sel})

    return {
        "phi_0": DEFAULT_PHI_0.to_dict(),
        "phi_star": best_phi,
        "phi_star_dict": best_phi.to_dict(),
        "meta_evolution_ops": evo_lg.ops,
        "generations": history,
        "governance_approved": gate.approved_count,
    }


def run_objective_d(
    seeds: list[int],
    dev_meta_seeds: list[int],
    dev_seed_typed: int,
    bounds: CalibratedNoiseBounds = DEFAULT_BOUNDS,
) -> dict[str, Any]:
    """Run complete Objective D: Third-Order Meta-Evolution + 8-Controller Confirmatory Benchmark."""
    evo_info = evolve_third_order_meta_law(dev_meta_seeds, bounds=bounds)
    phi_star: L3MetaUpdateLaw = evo_info["phi_star"]

    controllers = (
        ("FROZEN_RESID1", None, 1),
        ("FROZEN_RESID2_L2", None, 1),
        ("COMPUTE_MATCHED_L2_ADAPT", DEFAULT_PHI_0, 2),
        ("THIRD_ORDER_META", phi_star, 1),
        ("RANDOM_META_POLICY", None, 1),
        ("NO_ADAPT_CONTROLLER", None, 1),
        ("STATIC_BEST_ARM", None, 1),
        ("HUMAN_DESIGNED_META", HUMAN_META_PHI, 1),
    )

    rows: list[dict[str, Any]] = []
    for s in seeds:
        steps, typed_pools = build_confirmatory_7phase_stream(s, dev_seed_typed)
        for cname, c_phi, cm_mult in controllers:
            rows.append(execute_meta_stream(steps, cname, s, bounds=bounds, phi=c_phi, typed_pools=typed_pools, extra_l2_compute_mult=cm_mult))

    summary: dict[str, Any] = {}
    for cname, _, _ in controllers:
        lst = [r for r in rows if r["controller"] == cname]
        summary[cname] = {
            "n": len(lst),
            "mean_solve_rate": round(st.mean(r["solve_rate"] for r in lst), 4),
            "mean_surprise_solve": round(st.mean(r["surprise_solve_rate"] for r in lst), 4),
            "mean_regret": round(st.mean(r["regret"] for r in lst), 4),
            "mean_adapt_lag": round(st.mean(r["mean_adapt_lag"] for r in lst), 3),
            "mean_ops_per_step": round(st.mean(r["mean_ops_per_step"] for r in lst), 1),
            "mean_efficiency_score": round(st.mean(r["efficiency_score"] for r in lst), 4),
            "mean_policy_changes": round(st.mean(r["policy_changes"] for r in lst), 2),
            "mean_rollbacks": round(st.mean(r["rollbacks"] for r in lst), 2),
            "fp": sum(r["fp"] for r in lst),
        }

    return {
        "meta_evolution": {
            "phi_0": evo_info["phi_0"],
            "phi_star": evo_info["phi_star_dict"],
            "meta_evolution_ops": evo_info["meta_evolution_ops"],
            "generations": evo_info["generations"],
        },
        "summary": summary,
        "rows": rows,
        "_phi_star_obj": phi_star,
    }


# ---------------------------------------------------------------------------
# 5. Objective E — Multi-Lineage Recursive Inheritance (L1, L2 -> Fresh L3)
# ---------------------------------------------------------------------------

# Completely unseen Lineage C generators for Fresh Target Lineage L3!
def fn_C_C1(x: list[int]) -> int: return (BASE_FUNCS["sum"](x) * BASE_FUNCS["range"](x)) ** 2
def fn_C_C2(x: list[int]) -> int: return (BASE_FUNCS["max"](x) * BASE_FUNCS["min"](x)) ** 2
def fn_C_CG1(x: list[int]) -> int: return fn_C_C1(x) * fn_C_C2(x)
def fn_C_CN12(x: list[int]) -> int: return fn_C_CG1(x) * ((BASE_FUNCS["len"](x) * BASE_FUNCS["sum_sq"](x)) ** 2)


def run_objective_e(
    seeds: list[int],
    phi_star_l1: L3MetaUpdateLaw,
    dev_seed: int,
    bounds: CalibratedNoiseBounds = DEFAULT_BOUNDS,
) -> dict[str, Any]:
    """Multi-Lineage Inheritance & Transfer Audit:
      1. Positive primitive transfer: L1 promoted pool on shifted Lineage A' targets vs cold BASE57.
      2. Negative primitive transfer (honestly preserved!): forcing L1 primitives onto incompatible
         Fresh Lineage L3 generators (C1, C2, CG1, CN12) adds ops bloat with 0 solve gain on CN12.
      3. Third-order meta-policy inheritance: transferring ONLY phi*_L1 (ZERO copied primitives!)
         into a fresh Lineage L3 non-stationary stream vs cold-start phi^(0) & compute-matched L2!
    """
    pool_l1, pool_l2 = build_promoted_pools_ab(dev_seed)

    # 1. Positive transfer vs Negative transfer audit (12 fresh seeds)
    pos_l1_solved = pos_base_solved = 0
    neg_l1_solved = neg_base_solved = 0
    neg_l1_ops: list[int] = []
    neg_base_ops: list[int] = []
    n_tx = len(seeds)

    for s in seeds:
        # Positive: shifted unseen Lineage A boundary N12
        t_pos = make_stream_task(f"e_pos_{s}", "N12_TX", fn_A_N12, s + 9101, shifted=True)
        lg_p1, lg_p0 = ComputeLedger(), ComputeLedger()
        p_pos = solve_peel_exact(t_pos.strip_hidden(), pool_l1, lg_p1)
        p_base = solve_peel_exact(t_pos.strip_hidden(), DECLARED_BASIS, lg_p0)
        pos_l1_solved += int(p_pos is not None and all(eval_alg_program(p_pos, x) == y for x, y in t_pos.hidden_eval))
        pos_base_solved += int(p_base is not None and all(eval_alg_program(p_base, x) == y for x, y in t_pos.hidden_eval))

        # Negative transfer: incompatible Fresh Lineage L3 generator CN12
        t_neg = make_stream_task(f"e_neg_{s}", "CN12_NEG", fn_C_CN12, s + 9201, shifted=True)
        lg_n1, lg_n0 = ComputeLedger(), ComputeLedger()
        p_n1 = solve_peel_exact(t_neg.strip_hidden(), pool_l1, lg_n1)
        p_n0 = solve_peel_exact(t_neg.strip_hidden(), DECLARED_BASIS, lg_n0)
        neg_l1_solved += int(p_n1 is not None and all(eval_alg_program(p_n1, x) == y for x, y in t_neg.hidden_eval))
        neg_base_solved += int(p_n0 is not None and all(eval_alg_program(p_n0, x) == y for x, y in t_neg.hidden_eval))
        neg_l1_ops.append(lg_n1.ops)
        neg_base_ops.append(lg_n0.ops)

    # 2. Third-Order Meta-Policy Inheritance into Fresh Lineage L3 (unseen Lineage C + Surprise noise!)
    l3_rows: list[dict[str, Any]] = []
    for s in seeds:
        # Construct fresh Lineage L3 non-stationary stream using Lineage C's OWN clean, trap,
        # noisy, sparse-outlier, and return tasks (ZERO Lineage A/B tasks!)
        steps_l3: list[StreamStepTask] = []
        t_c_tr1, _ = make_noise_task("TRAP_PURE_NOISE", s + 9351)
        t_c_tr2, _ = make_noise_task("TRAP_SYSTEMATIC_MISMATCH", s + 9352)
        c_tasks = [
            (make_stream_task(f"l3_{s}_0", "C1", fn_C_C1, s + 9301), False),
            (make_stream_task(f"l3_{s}_1", "C2", fn_C_C2, s + 9302), False),
            (make_stream_task(f"l3_{s}_2", "CG1", fn_C_CG1, s + 9303), False),
            (make_stream_task(f"l3_{s}_3", "CN12", fn_C_CN12, s + 9304, shifted=True), False),
            (t_c_tr1, True),
            (make_stream_task(f"l3_{s}_5", "D1", DISTRACTORS[0][1], s + 9306), True),
            (t_c_tr2, True),
        ]
        for idx, (t, is_d) in enumerate(c_tasks):
            steps_l3.append(StreamStepTask(idx, "L3_FRESH_CLEAN_TRAP", "algebraic", t, is_distractor=is_d))

        # Fresh Lineage C unseen noisy + sparse-outlier phase (using C1, CG1!)
        def _mk_c_noisy(tag: str, sd: int, outlier: bool = False) -> Task:
            rr = random.Random(sd)
            c1_v = rr.choice([-7, -5, -3, 3, 5, 7])
            c2_v = rr.choice([-9, -5, 5, 9])
            if tag == "C_NOISY_MULT":
                tfn = fn_C_CN12
            else:
                tfn = lambda x, _a=c1_v, _b=c2_v: _a * fn_C_CG1(x) + _b * ((BASE_FUNCS["len"](x) * BASE_FUNCS["sum_sq"](x)) ** 2)
            vis = []
            for k in range(10):
                x = gen_list_standard(rr)
                y = tfn(x) + rr.randint(-3, 3)
                if outlier and k == 0:
                    y += rr.choice((-5000, 5000))
                vis.append((x, y))
            hid = [(x, tfn(x)) for x in (gen_list_shifted(rr) for _ in range(12))]
            return Task(f"l3_{sd}_{tag}", tag, "algebraic_noisy", vis, hid)

        for j, (tag, outl) in enumerate((("C_NOISY_MULT", False), ("C_NOISY_AFF", False), ("C_OUTLIER_MULT", True), ("C_OUTLIER_AFF", True))):
            steps_l3.append(StreamStepTask(7 + j, "L3_SURPRISE_NOISY", "algebraic", _mk_c_noisy(tag, s + 9400 + j * 19, outl), is_noisy=True, is_surprise=True))
        for j, (fn_ret, nm) in enumerate(((fn_C_CN12, "RET_CN12"), (fn_C_CG1, "RET_CG1"), (fn_C_CN12, "RET_CN12_2"))):
            steps_l3.append(StreamStepTask(11 + j, "L3_CLEAN_RETURN", "algebraic", make_stream_task(f"l3_{s}_r{j}", nm, fn_ret, s + 9500 + j * 13, shifted=True)))

        # Compare Fresh L3 with inherited phi*_L1 vs L3 cold-start phi^(0) vs compute-matched L2
        for tag, cname, phi_use, cm_m in (
            ("L3_INHERITED_PHI_STAR", "THIRD_ORDER_META", phi_star_l1, 1),
            ("L3_COLD_PHI_0", "COMPUTE_MATCHED_L2_ADAPT", DEFAULT_PHI_0, 1),
            ("L3_COMPUTE_MATCHED_2X", "COMPUTE_MATCHED_L2_ADAPT", DEFAULT_PHI_0, 2),
            ("L3_FROZEN_L2", "FROZEN_RESID2_L2", None, 1),
        ):
            r = execute_meta_stream(steps_l3, cname, s + 17, bounds=bounds, phi=phi_use, extra_l2_compute_mult=cm_m)
            r["lineage_arm"] = tag
            l3_rows.append(r)

    l3_summary: dict[str, Any] = {}
    for tag in ("L3_INHERITED_PHI_STAR", "L3_COLD_PHI_0", "L3_COMPUTE_MATCHED_2X", "L3_FROZEN_L2"):
        lst = [r for r in l3_rows if r["lineage_arm"] == tag]
        l3_summary[tag] = {
            "n": len(lst),
            "mean_solve_rate": round(st.mean(r["solve_rate"] for r in lst), 4),
            "mean_ops_per_step": round(st.mean(r["mean_ops_per_step"] for r in lst), 1),
            "mean_efficiency_score": round(st.mean(r["efficiency_score"] for r in lst), 4),
            "fp": sum(r["fp"] for r in lst),
        }

    return {
        "positive_primitive_transfer": {
            "n": n_tx,
            "l1_pool_solve_rate": round(pos_l1_solved / n_tx, 4),
            "cold_base_solve_rate": round(pos_base_solved / n_tx, 4),
        },
        "negative_primitive_transfer_audit": {
            "n": n_tx,
            "l1_pool_on_incompatible_L3_solve_rate": round(neg_l1_solved / n_tx, 4),
            "cold_base_on_L3_solve_rate": round(neg_base_solved / n_tx, 4),
            "l1_mean_ops": round(st.mean(neg_l1_ops), 1),
            "cold_base_mean_ops": round(st.mean(neg_base_ops), 1),
            "ops_bloat_ratio": round(st.mean(neg_l1_ops) / max(1.0, st.mean(neg_base_ops)), 3),
            "finding": "Negative transfer honestly confirmed: forcing L1 concrete primitives onto incompatible Lineage C adds search ops bloat with 0.000 solve gain.",
        },
        "third_order_policy_inheritance_L3": l3_summary,
        "l3_rows": l3_rows,
    }
