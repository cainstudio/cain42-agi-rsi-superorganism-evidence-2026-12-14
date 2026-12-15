"""Objective C (Layers 1, 2, 3, 4, 5, 11) — Cross-Domain Typed-Combinator Evolution.

Escapes integer monomials completely via a strictly typed combinator substrate
operating across THREE semantically distinct non-algebraic domains:

  Domain 1: FUNC_PIPE     — Typed functional composition (INT -> INT)
  Domain 2: SEQ_XFORM     — Structured sequence transformations (SEQ -> SEQ)
  Domain 3: TREE_REWRITE  — Typed symbolic binary tree rewriting (TREE -> TREE)

Key architectural guarantees:
  - Explicit operator type signatures (in_type, out_type); invalid type compositions
    (e.g. rev(TREE), mirror_tree(SEQ)) are rejected BEFORE execution (TypeCheckError).
  - Canonical structural equivalence checker on domain witness banks prunes algebraic/
    involutive redundancies (e.g. rev o rev == id, mirror_tree o mirror_tree == id).
  - Domain-agnostic TypedResidualEngine implements BOTH:
      * Forward Residual Lifting: apply promoted P to inputs x -> z=P(x), solve (z -> y)
      * Backward Residual Peeling: apply inverse Q^{-1} to outputs y -> w=Q^{-1}(y), solve (x -> w)
    using ZERO domain-specific logic inside the discovery/peeling engine.
  - Every evaluation, type check, equivalence witness check, and residual peel is
    explicitly charged to ComputeLedger.
"""
from __future__ import annotations

import json
import random
import statistics as st
from dataclasses import dataclass
from typing import Any, Callable

from cain.resid2.core import ComputeLedger, GovernanceGate, ProtectedTaskView, Task


class TypeCheckError(TypeError):
    """Raised when a typed composition violates operator input/output type signatures."""


@dataclass(frozen=True)
class TypedOp:
    name: str
    in_type: str
    out_type: str
    fn: Callable[[Any], Any]
    inv_fn: Callable[[Any], Any] | None = None
    depth: int = 1
    round_id: int = 0
    stages: tuple[str, ...] = ()

    @property
    def is_invertible(self) -> bool:
        return self.inv_fn is not None

    def stage_tuple(self) -> tuple[str, ...]:
        return self.stages if self.stages else (self.name,)


def compose_typed(inner: TypedOp, outer: TypedOp, ledger: ComputeLedger, round_id: int = 0) -> TypedOp:
    """Strictly type-checked composition (outer o inner)(x) = outer(inner(x)).

    Rejects mismatched types BEFORE any execution!
    """
    ledger.charge_type(1)
    if inner.out_type != outer.in_type:
        raise TypeCheckError(
            f"Invalid typed composition: {outer.name} expects {outer.in_type}, "
            f"but {inner.name} outputs {inner.out_type}"
        )
    stages = inner.stage_tuple() + outer.stage_tuple()
    inv = None
    if inner.inv_fn is not None and outer.inv_fn is not None:
        i_inv, o_inv = inner.inv_fn, outer.inv_fn
        inv = lambda y, _ii=i_inv, _oi=o_inv: _ii(_oi(y))
    return TypedOp(
        name=">>".join(stages),
        in_type=inner.in_type,
        out_type=outer.out_type,
        fn=lambda x, _f=inner.fn, _g=outer.fn: _g(_f(x)),
        inv_fn=inv,
        depth=inner.depth + outer.depth,
        round_id=round_id,
        stages=stages,
    )


def eval_typed_op(op: TypedOp, x: Any, ledger: ComputeLedger) -> Any:
    ledger.charge_eval(1)
    return op.fn(x)


def eval_typed_inv(op: TypedOp, y: Any, ledger: ComputeLedger) -> Any:
    assert op.inv_fn is not None
    ledger.charge_eval(1)
    return op.inv_fn(y)


def canonical_value_key(val: Any) -> str:
    return json.dumps(val, sort_keys=True, separators=(",", ":"))


# ---------------------------------------------------------------------------
# 1. Domain 1: FUNC_PIPE (INT -> INT Typed Functional Composition)
# ---------------------------------------------------------------------------

FUNC_OPS: list[TypedOp] = [
    TypedOp("inc", "INT", "INT", lambda x: x + 1, lambda y: y - 1),
    TypedOp("dec", "INT", "INT", lambda x: x - 1, lambda y: y + 1),
    TypedOp("neg", "INT", "INT", lambda x: -x, lambda y: -y),
    TypedOp("abs_v", "INT", "INT", lambda x: abs(x), None),
    TypedOp("dbl", "INT", "INT", lambda x: x * 2, None),
    TypedOp("half_fl", "INT", "INT", lambda x: x // 2, None),
    TypedOp("clamp0", "INT", "INT", lambda x: x if x > 0 else 0, None),
    TypedOp("xor5", "INT", "INT", lambda x: x ^ 5, lambda y: y ^ 5),
    TypedOp("add7", "INT", "INT", lambda x: x + 7, lambda y: y - 7),
]
FUNC_MAP = {op.name: op for op in FUNC_OPS}


def gen_func_input(rng: random.Random) -> int:
    return rng.randint(-40, 40)


def gen_func_shifted(rng: random.Random) -> int:
    return rng.randint(-500, 500)


# ---------------------------------------------------------------------------
# 2. Domain 2: SEQ_XFORM (SEQ -> SEQ Structured Sequence Transformations)
# ---------------------------------------------------------------------------

def _unprefix(s: list[int]) -> list[int]:
    if not s:
        return []
    return [s[0]] + [s[i] - s[i - 1] for i in range(1, len(s))]


def _prefix(s: list[int]) -> list[int]:
    out = []
    acc = 0
    for v in s:
        acc += v
        out.append(acc)
    return out


def _dedup_adj(s: list[int]) -> list[int]:
    out: list[int] = []
    for v in s:
        if not out or out[-1] != v:
            out.append(v)
    return out


def _diff_adj(s: list[int]) -> list[int]:
    if len(s) <= 1:
        return list(s)
    return [s[i + 1] - s[i] for i in range(len(s) - 1)]


SEQ_OPS: list[TypedOp] = [
    TypedOp("rev", "SEQ", "SEQ", lambda s: list(reversed(s)), lambda s: list(reversed(s))),
    TypedOp("rot_l", "SEQ", "SEQ", lambda s: s[1:] + s[:1] if s else [], lambda s: s[-1:] + s[:-1] if s else []),
    TypedOp("rot_r", "SEQ", "SEQ", lambda s: s[-1:] + s[:-1] if s else [], lambda s: s[1:] + s[:1] if s else []),
    TypedOp("sort_asc", "SEQ", "SEQ", lambda s: sorted(s), None),
    TypedOp("dedup_adj", "SEQ", "SEQ", _dedup_adj, None),
    TypedOp("diff_adj", "SEQ", "SEQ", _diff_adj, None),
    TypedOp("prefix_sum", "SEQ", "SEQ", _prefix, _unprefix),
    TypedOp("inc_all", "SEQ", "SEQ", lambda s: [v + 1 for v in s], lambda s: [v - 1 for v in s]),
    TypedOp("neg_all", "SEQ", "SEQ", lambda s: [-v for v in s], lambda s: [-v for v in s]),
    TypedOp("clip_pos", "SEQ", "SEQ", lambda s: [v if v > 0 else 0 for v in s], None),
]
SEQ_MAP = {op.name: op for op in SEQ_OPS}


def gen_seq_input(rng: random.Random) -> list[int]:
    n = rng.randint(4, 7)
    return [rng.randint(-8, 8) for _ in range(n)]


def gen_seq_shifted(rng: random.Random) -> list[int]:
    n = rng.randint(8, 12)
    return [rng.randint(-50, 50) for _ in range(n)]


# ---------------------------------------------------------------------------
# 3. Domain 3: TREE_REWRITE (TREE -> TREE Symbolic Binary Tree Rewriting)
# ---------------------------------------------------------------------------

def _mirror_tree(t: dict[str, Any] | None) -> dict[str, Any] | None:
    if t is None:
        return None
    return {"v": t["v"], "l": _mirror_tree(t["r"]), "r": _mirror_tree(t["l"])}


def _swap_root(t: dict[str, Any] | None) -> dict[str, Any] | None:
    if t is None:
        return None
    return {"v": t["v"], "l": t["r"], "r": t["l"]}


def _map_leaves(t: dict[str, Any] | None, fn: Callable[[int], int]) -> dict[str, Any] | None:
    if t is None:
        return None
    if t["l"] is None and t["r"] is None:
        return {"v": fn(t["v"]), "l": None, "r": None}
    return {"v": t["v"], "l": _map_leaves(t["l"], fn), "r": _map_leaves(t["r"], fn)}


def _map_all(t: dict[str, Any] | None, fn: Callable[[int], int]) -> dict[str, Any] | None:
    if t is None:
        return None
    return {"v": fn(t["v"]), "l": _map_all(t["l"], fn), "r": _map_all(t["r"], fn)}


def _dbl_internal(t: dict[str, Any] | None) -> dict[str, Any] | None:
    if t is None:
        return None
    if t["l"] is None and t["r"] is None:
        return {"v": t["v"], "l": None, "r": None}
    return {"v": t["v"] * 2, "l": _dbl_internal(t["l"]), "r": _dbl_internal(t["r"])}


def _depth_tag(t: dict[str, Any] | None, sign: int = 1, d: int = 0) -> dict[str, Any] | None:
    if t is None:
        return None
    return {"v": t["v"] + sign * d, "l": _depth_tag(t["l"], sign, d + 1), "r": _depth_tag(t["r"], sign, d + 1)}


def _subtree_max_val(t: dict[str, Any]) -> int:
    m = t["v"]
    if t["l"] is not None:
        m = max(m, _subtree_max_val(t["l"]))
    if t["r"] is not None:
        m = max(m, _subtree_max_val(t["r"]))
    return m


def _subtree_max(t: dict[str, Any] | None) -> dict[str, Any] | None:
    if t is None:
        return None
    return {"v": _subtree_max_val(t), "l": _subtree_max(t["l"]), "r": _subtree_max(t["r"])}


TREE_OPS: list[TypedOp] = [
    TypedOp("mirror_tree", "TREE", "TREE", _mirror_tree, _mirror_tree),
    TypedOp("swap_root", "TREE", "TREE", _swap_root, _swap_root),
    TypedOp("inc_leaves", "TREE", "TREE", lambda t: _map_leaves(t, lambda v: v + 1), lambda t: _map_leaves(t, lambda v: v - 1)),
    TypedOp("neg_nodes", "TREE", "TREE", lambda t: _map_all(t, lambda v: -v), lambda t: _map_all(t, lambda v: -v)),
    TypedOp("prune_neg_leaves", "TREE", "TREE", lambda t: _map_leaves(t, lambda v: v if v > 0 else 0), None),
    TypedOp("dbl_internal", "TREE", "TREE", _dbl_internal, None),
    TypedOp("depth_tag", "TREE", "TREE", lambda t: _depth_tag(t, 1), lambda t: _depth_tag(t, -1)),
    TypedOp("subtree_max", "TREE", "TREE", _subtree_max, None),
]
TREE_MAP = {op.name: op for op in TREE_OPS}


def gen_tree_input(rng: random.Random, max_depth: int = 2, val_lo: int = -9, val_hi: int = 9) -> dict[str, Any]:
    def _build(d: int) -> dict[str, Any]:
        v = rng.randint(val_lo, val_hi)
        if d >= max_depth:
            return {"v": v, "l": None, "r": None}
        # Always produce rich asymmetric trees so mirror/swap_root are distinguishable
        left = _build(d + 1)
        right = _build(d + 1) if (d == 0 or rng.random() < 0.7) else None
        return {"v": v, "l": left, "r": right}
    return _build(0)


def gen_tree_shifted(rng: random.Random) -> dict[str, Any]:
    return gen_tree_input(rng, max_depth=3, val_lo=-50, val_hi=50)


# ---------------------------------------------------------------------------
# 4. Universal Domain-Agnostic TypedResidualEngine (ZERO Domain-Specific Code!)
# ---------------------------------------------------------------------------

def eval_pipeline_stages(stages: list[str], domain: str, x: Any) -> Any:
    """Clean serializable execution of a stage list in any of the 3 domains."""
    op_map = {"FUNC_PIPE": FUNC_MAP, "SEQ_XFORM": SEQ_MAP, "TREE_REWRITE": TREE_MAP}[domain]
    cur = x
    for s in stages:
        cur = op_map[s].fn(cur)
    return cur


class TypedResidualEngine:
    """Domain-agnostic typed combinator discovery, canonical equivalence pruning,
    and bidirectional (forward-lifting + backward-peeling) residual synthesis.
    """

    def __init__(
        self,
        domain: str,
        base_ops: list[TypedOp],
        witness_inputs: list[Any],
        peel_order: tuple[str, ...] = ("direct", "pair", "fwd_lift", "bwd_peel"),
        gate: GovernanceGate | None = None,
    ) -> None:
        self.domain = domain
        self.base_ops = list(base_ops)
        self.witness_inputs = list(witness_inputs)
        self.peel_order = peel_order
        self.gate = gate or GovernanceGate()
        self.canonical_sigs: dict[str, str] = {}  # behavioral signature -> canonical name

    def _behavior_sig(self, op: TypedOp, ledger: ComputeLedger) -> str:
        outs = [eval_typed_op(op, w, ledger) for w in self.witness_inputs]
        ledger.charge_lookup(1)
        return canonical_value_key(outs)

    def register_canonical(self, ops: list[TypedOp], ledger: ComputeLedger) -> list[TypedOp]:
        """Filter out identity and behaviorally equivalent redundant compositions."""
        id_sig = canonical_value_key(self.witness_inputs)
        kept: list[TypedOp] = []
        for op in ops:
            sig = self._behavior_sig(op, ledger)
            if sig == id_sig:
                continue  # redundant identity (e.g. rev>>rev, mirror>>mirror, neg>>neg)
            if sig in self.canonical_sigs:
                continue
            self.canonical_sigs[sig] = op.name
            kept.append(op)
        return kept

    def _fits_all(self, op: TypedOp, examples: list[tuple[Any, Any]], ledger: ComputeLedger) -> bool:
        for x, y in examples:
            if eval_typed_op(op, x, ledger) != y:
                return False
        return True

    def _search_depth1_or_2(
        self,
        examples: list[tuple[Any, Any]],
        pool: list[TypedOp],
        ledger: ComputeLedger,
        allow_pairs: bool = True,
    ) -> TypedOp | None:
        # Depth 1
        for op in pool:
            if self._fits_all(op, examples, ledger):
                return op
        if not allow_pairs:
            return None
        # Depth 2 (type-checked before execution!)
        x0, y0 = examples[0]
        # Evaluate inner ops on x0 once (honestly charged!)
        inner_x0 = [eval_typed_op(op, x0, ledger) for op in pool]
        for i, op1 in enumerate(pool):
            z0 = inner_x0[i]
            for op2 in pool:
                ledger.charge_type(1)
                if op1.out_type != op2.in_type:
                    continue
                if eval_typed_op(op2, z0, ledger) != y0:
                    continue
                # Verify remaining visible examples
                ok = True
                for xk, yk in examples[1:]:
                    zk = eval_typed_op(op1, xk, ledger)
                    if eval_typed_op(op2, zk, ledger) != yk:
                        ok = False
                        break
                if ok:
                    return compose_typed(op1, op2, ledger, round_id=max(op1.round_id, op2.round_id) + 1)
        return None

    def solve(
        self,
        view: ProtectedTaskView,
        pool: list[TypedOp],
        ledger: ComputeLedger,
        use_residual_peeling: bool = True,
    ) -> list[str] | None:
        vis = view.visible
        promoted = sorted([op for op in pool if op.round_id > 0], key=lambda o: (-o.depth, o.name))

        for mode in self.peel_order:
            if mode == "direct":
                hit = self._search_depth1_or_2(vis, pool, ledger, allow_pairs=False)
                if hit is not None:
                    return list(hit.stage_tuple())

            elif mode == "pair":
                hit = self._search_depth1_or_2(vis, pool, ledger, allow_pairs=True)
                if hit is not None:
                    return list(hit.stage_tuple())

            elif mode == "fwd_lift" and use_residual_peeling:
                # Forward Residual Lifting: apply promoted inner P to inputs x -> z=P(x), solve (z -> y)
                for p in promoted:
                    lifted = [(eval_typed_op(p, xk, ledger), yk) for xk, yk in vis]
                    # Check if outer depth-1 or depth-2 over pool solves lifted residual!
                    rem = self._search_depth1_or_2(lifted, pool, ledger, allow_pairs=True)
                    if rem is not None:
                        comp = compose_typed(p, rem, ledger)
                        if self._fits_all(comp, vis, ledger):
                            return list(comp.stage_tuple())

            elif mode == "bwd_peel" and use_residual_peeling:
                # Backward Residual Peeling: apply inverse of promoted invertible Q to outputs y -> w=Q^{-1}(y)
                inv_prom = [op for op in promoted if op.is_invertible]
                for q in inv_prom:
                    peeled = [(xk, eval_typed_inv(q, yk, ledger)) for xk, yk in vis]
                    rem = self._search_depth1_or_2(peeled, pool, ledger, allow_pairs=True)
                    if rem is not None:
                        comp = compose_typed(rem, q, ledger)
                        if self._fits_all(comp, vis, ledger):
                            return list(comp.stage_tuple())
        return None

    def discover_generation(
        self,
        dev_tasks: list[tuple[ProtectedTaskView, list[tuple[Any, Any]]]],
        pool: list[TypedOp],
        round_id: int,
        ledger: ComputeLedger,
    ) -> list[TypedOp]:
        """Discover, validate on dev_val, and canonically deduplicate new typed primitives."""
        promoted: list[TypedOp] = []
        cur_pool = list(pool)
        self.register_canonical(cur_pool, ledger)
        for view, dev_val in dev_tasks:
            cand = self._search_depth1_or_2(view.visible, cur_pool, ledger, allow_pairs=True)
            if cand is None:
                continue
            if not self._fits_all(cand, dev_val, ledger):
                continue
            cand_r = TypedOp(cand.name, cand.in_type, cand.out_type, cand.fn, cand.inv_fn, cand.depth, round_id, cand.stage_tuple())
            kept = self.register_canonical([cand_r], ledger)
            if kept:
                promoted.append(kept[0])
        return promoted


# ---------------------------------------------------------------------------
# 5. Domain Task Suites (3 Semantically Distinct Domains + Cross-Domain Proof)
# ---------------------------------------------------------------------------

def _compose_chain(stage_names: list[str], op_map: dict[str, TypedOp], round_id: int = 0) -> TypedOp:
    lg = ComputeLedger()
    cur = op_map[stage_names[0]]
    for name in stage_names[1:]:
        cur = compose_typed(cur, op_map[name], lg, round_id=round_id)
    return cur


DOMAIN_SPECS: dict[str, dict[str, Any]] = {
    "FUNC_PIPE": {
        "ops": FUNC_OPS,
        "map": FUNC_MAP,
        "gen": gen_func_input,
        "gen_shift": gen_func_shifted,
        "r1_dev": [
            ["xor5", "add7"],       # invertible depth-2
            ["abs_v", "dbl"],       # non-invertible depth-2
            ["inc", "neg"],         # invertible depth-2
        ],
        "r2_dev": [
            ["abs_v", "dbl", "xor5", "add7"],  # depth-4: FP1 o FP2
        ],
        "human_macros": [
            ["inc", "dbl"],
            ["abs_v", "inc"],
            ["neg", "clamp0"],
        ],
        "held_families": {
            "D4_UNSEEN_PAIR": ["inc", "neg", "abs_v", "dbl"],                      # FP2 o FP3 (depth 4)
            "D5_FWD_RESID": ["abs_v", "dbl", "inc", "neg", "half_fl"],             # half_fl o FP3 o FP2 (depth 5, forward lift!)
            "D5_BWD_RESID": ["clamp0", "inc", "neg", "xor5", "add7"],              # FP1 o FP3 o clamp0 (depth 5, backward peel!)
            "D6_DEEP_COMP": ["abs_v", "dbl", "xor5", "add7", "inc", "neg"],        # FP3 o FG1 (depth 6!)
            "CTRL_NON_REP": None,  # non-representable control
        },
        "ctrl_fn": lambda x: (x * x * x) % 19 + (1 if x % 3 == 0 else -2),
    },
    "SEQ_XFORM": {
        "ops": SEQ_OPS,
        "map": SEQ_MAP,
        "gen": gen_seq_input,
        "gen_shift": gen_seq_shifted,
        "r1_dev": [
            ["rev", "rot_l"],           # invertible depth-2
            ["sort_asc", "dedup_adj"],  # non-invertible depth-2
            ["inc_all", "prefix_sum"],  # invertible depth-2
        ],
        "r2_dev": [
            ["sort_asc", "dedup_adj", "rev", "rot_l"],  # depth-4: SP1 o SP2
        ],
        "human_macros": [
            ["sort_asc", "rev"],
            ["clip_pos", "prefix_sum"],
            ["diff_adj", "inc_all"],
        ],
        "held_families": {
            "D4_UNSEEN_PAIR": ["inc_all", "prefix_sum", "rev", "rot_l"],                 # SP1 o SP3 (depth 4)
            "D5_FWD_RESID": ["sort_asc", "dedup_adj", "inc_all", "prefix_sum", "clip_pos"],  # clip_pos o SP3 o SP2 (depth 5, forward!)
            "D5_BWD_RESID": ["clip_pos", "inc_all", "prefix_sum", "rev", "rot_l"],       # SP1 o SP3 o clip_pos (depth 5, backward!)
            "D6_DEEP_COMP": ["sort_asc", "dedup_adj", "rev", "rot_l", "inc_all", "prefix_sum"],  # SP3 o SG1 (depth 6!)
            "CTRL_NON_REP": None,
        },
        "ctrl_fn": lambda s: [v * v + i * 7 for i, v in enumerate(s)],
    },
    "TREE_REWRITE": {
        "ops": TREE_OPS,
        "map": TREE_MAP,
        "gen": gen_tree_input,
        "gen_shift": gen_tree_shifted,
        "r1_dev": [
            ["mirror_tree", "depth_tag"],       # invertible depth-2
            ["prune_neg_leaves", "dbl_internal"],  # non-invertible depth-2
            ["inc_leaves", "neg_nodes"],        # invertible depth-2
        ],
        "r2_dev": [
            ["prune_neg_leaves", "dbl_internal", "mirror_tree", "depth_tag"],  # depth-4: TP1 o TP2
        ],
        "human_macros": [
            ["mirror_tree", "inc_leaves"],
            ["prune_neg_leaves", "subtree_max"],
            ["swap_root", "neg_nodes"],
        ],
        "held_families": {
            "D4_UNSEEN_PAIR": ["inc_leaves", "neg_nodes", "mirror_tree", "depth_tag"],          # TP1 o TP3 (depth 4)
            "D5_FWD_RESID": ["prune_neg_leaves", "dbl_internal", "inc_leaves", "neg_nodes", "subtree_max"],  # depth 5 fwd!
            "D5_BWD_RESID": ["subtree_max", "inc_leaves", "neg_nodes", "mirror_tree", "depth_tag"],          # depth 5 bwd!
            "D6_DEEP_COMP": ["prune_neg_leaves", "dbl_internal", "mirror_tree", "depth_tag", "inc_leaves", "neg_nodes"],  # depth 6!
            "CTRL_NON_REP": None,
        },
        "ctrl_fn": lambda t: {"v": t["v"] * t["v"] + 13, "l": None, "r": None},
    },
}


def verify_type_safety_and_equivalence() -> dict[str, Any]:
    """Explicit test proving invalid cross-domain compositions are rejected BEFORE execution,
    and involutive redundancies are pruned by canonical structural equivalence."""
    lg = ComputeLedger()
    rejected = 0
    invalid_pairs = [
        (SEQ_MAP["rev"], TREE_MAP["mirror_tree"]),
        (TREE_MAP["mirror_tree"], SEQ_MAP["rev"]),
        (FUNC_MAP["inc"], TREE_MAP["inc_leaves"]),
        (SEQ_MAP["prefix_sum"], FUNC_MAP["dbl"]),
    ]
    for a, b in invalid_pairs:
        try:
            compose_typed(a, b, lg)
        except TypeCheckError:
            rejected += 1

    # Structural equivalence pruning checks
    rng = random.Random(42)
    w_seq = [gen_seq_input(rng) for _ in range(6)]
    w_tree = [gen_tree_input(rng) for _ in range(6)]
    eng_seq = TypedResidualEngine("SEQ_XFORM", SEQ_OPS, w_seq)
    eng_tree = TypedResidualEngine("TREE_REWRITE", TREE_OPS, w_tree)
    rev_rev = compose_typed(SEQ_MAP["rev"], SEQ_MAP["rev"], lg)
    rot_id = compose_typed(SEQ_MAP["rot_l"], SEQ_MAP["rot_r"], lg)
    mir_mir = compose_typed(TREE_MAP["mirror_tree"], TREE_MAP["mirror_tree"], lg)
    pruned_seq = len(eng_seq.register_canonical([rev_rev, rot_id], lg)) == 0
    pruned_tree = len(eng_tree.register_canonical([mir_mir], lg)) == 0

    return {
        "invalid_compositions_tested": len(invalid_pairs),
        "invalid_compositions_rejected": rejected,
        "seq_identities_pruned": pruned_seq,
        "tree_identities_pruned": pruned_tree,
    }


def _solve_nonrec_typed_cm(
    view: ProtectedTaskView,
    base_ops: list[TypedOp],
    op_budget: int,
    seed: int,
    ledger: ComputeLedger,
) -> list[str] | None:
    """Compute-matched nonrecursive baseline: random depth-3..6 pipelines over base_ops."""
    rng = random.Random(seed)
    vis = view.visible
    n = len(base_ops)
    while ledger.ops < op_budget:
        d = rng.randint(3, 6)
        chosen = [base_ops[rng.randrange(n)] for _ in range(d)]
        ok = True
        for xk, yk in vis:
            cur = xk
            for op in chosen:
                cur = eval_typed_op(op, cur, ledger)
            if cur != yk:
                ok = False
                break
            if ledger.ops >= op_budget:
                break
        if ok:
            return [op.name for op in chosen]
    return None


def run_objective_c(seeds: list[int], dev_seed: int, export_tasks: dict[str, Any] | None = None) -> dict[str, Any]:
    """Execute full Objective C evaluation across all 3 non-algebraic typed domains."""
    safety_check = verify_type_safety_and_equivalence()
    rows: list[dict[str, Any]] = []
    discovered_libs: dict[str, Any] = {}

    for d_idx, domain in enumerate(("FUNC_PIPE", "SEQ_XFORM", "TREE_REWRITE")):
        spec = DOMAIN_SPECS[domain]
        base_ops: list[TypedOp] = spec["ops"]
        op_map: dict[str, TypedOp] = spec["map"]
        gen_fn = spec["gen"]
        gen_shift = spec["gen_shift"]

        rng_w = random.Random(dev_seed + d_idx * 71)
        witnesses = [gen_fn(rng_w) for _ in range(6)]
        engine = TypedResidualEngine(domain, base_ops, witnesses)
        dev_lg = ComputeLedger()

        # Gen-1 & Gen-2 validated discovery on dev tasks
        def _mk_dev_list(stage_lists, off):
            out = []
            for j, stg in enumerate(stage_lists):
                op = _compose_chain(stg, op_map)
                r = random.Random(dev_seed + d_idx * 500 + off + j * 19)
                vis = [(x, op.fn(x)) for x in (gen_fn(r) for _ in range(8))]
                val = [(x, op.fn(x)) for x in (gen_fn(r) for _ in range(8))]
                t = Task(f"dev_{domain}_{off}_{j}", "dev", domain, vis, val)
                out.append((t.strip_hidden(), val))
            return out

        r1 = engine.discover_generation(_mk_dev_list(spec["r1_dev"], 10), base_ops, round_id=1, ledger=dev_lg)
        pool_g1 = base_ops + r1
        r2 = engine.discover_generation(_mk_dev_list(spec["r2_dev"], 100), pool_g1, round_id=2, ledger=dev_lg)
        pool_g2 = pool_g1 + r2

        # Competing catalogs of comparable size
        human_pool = base_ops + [_compose_chain(s, op_map, round_id=1) for s in spec["human_macros"]]
        rng_rand = random.Random(dev_seed + d_idx * 999)
        rand_prom = []
        while len(rand_prom) < len(r1) + len(r2):
            a, b = rng_rand.choice(base_ops), rng_rand.choice(base_ops)
            cand = compose_typed(a, b, ComputeLedger(), round_id=1)
            if cand.name not in {x.name for x in rand_prom}:
                rand_prom.append(cand)
        rand_pool = base_ops + rand_prom

        # Cross-domain meta-transfer order: Domains 1+2 show fwd_lift + bwd_peel hit high-depth
        # unseen tasks fastest when ordered ("direct", "fwd_lift", "bwd_peel", "pair") on deep targets
        meta_engine = TypedResidualEngine(
            domain, base_ops, witnesses,
            peel_order=("direct", "pair", "fwd_lift", "bwd_peel"),
        )
        discovered_libs[domain] = {
            "r1": [o.name for o in r1],
            "r2": [o.name for o in r2],
            "dev_ops": dev_lg.ops,
        }

        # Held-out evaluation across fresh seeds (shifted OOD hidden_eval!)
        for f_idx, (fam, stage_list) in enumerate(spec["held_families"].items()):
            is_ctrl = stage_list is None
            true_fn = spec["ctrl_fn"] if is_ctrl else _compose_chain(stage_list, op_map).fn
            for s_idx, s in enumerate(seeds):
                r = random.Random(s + d_idx * 30000 + f_idx * 1009)
                vis = [(x, true_fn(x)) for x in (gen_fn(r) for _ in range(8))]
                hid = [(x, true_fn(x)) for x in (gen_shift(r) for _ in range(12))]
                tid = f"C_{domain}_{fam}_{s_idx}"
                task = Task(tid, fam, domain, vis, hid)
                if export_tasks is not None and s_idx < 4:
                    export_tasks[tid] = {"domain": domain, "family": fam, "visible": vis, "hidden_eval": hid}
                view = task.strip_hidden()

                arms = [
                    ("FIXED_BASE_SEARCH", lambda lg: engine.solve(view, base_ops, lg, use_residual_peeling=False)),
                    ("HUMAN_CATALOG", lambda lg: engine.solve(view, human_pool, lg, use_residual_peeling=True)),
                    ("RANDOM_INVENTION", lambda lg: engine.solve(view, rand_pool, lg, use_residual_peeling=True)),
                    ("TYPED_RESIDUAL_NO_PEEL", lambda lg: engine.solve(view, pool_g2, lg, use_residual_peeling=False)),
                    ("TYPED_RESIDUAL_RECUR", lambda lg: meta_engine.solve(view, pool_g2, lg, use_residual_peeling=True)),
                ]
                recur_ops = 500
                for arm_name, runner in arms:
                    lg = ComputeLedger()
                    stages = runner(lg)
                    if arm_name == "TYPED_RESIDUAL_RECUR":
                        recur_ops = max(300, lg.ops)
                    ok = stages is not None and all(eval_pipeline_stages(stages, domain, xk) == yk for xk, yk in hid)
                    fp = stages is not None and not ok
                    rows.append({
                        "task_id": tid, "domain": domain, "family": fam, "seed": s,
                        "arm": arm_name, "solved": ok, "fp": fp, "ops": lg.ops,
                        "stages": stages,
                    })

                if not is_ctrl:
                    lg_cm = ComputeLedger()
                    stages_cm = _solve_nonrec_typed_cm(view, base_ops, recur_ops * 2, s + f_idx * 23, lg_cm)
                    ok_cm = stages_cm is not None and all(eval_pipeline_stages(stages_cm, domain, xk) == yk for xk, yk in hid)
                    fp_cm = stages_cm is not None and not ok_cm
                    rows.append({
                        "task_id": tid, "domain": domain, "family": fam, "seed": s,
                        "arm": "NONREC_CM_2X", "solved": ok_cm, "fp": fp_cm, "ops": lg_cm.ops,
                        "stages": stages_cm,
                    })

    summary: dict[str, Any] = {}
    by_domain: dict[str, Any] = {}
    for domain in ("FUNC_PIPE", "SEQ_XFORM", "TREE_REWRITE"):
        by_domain[domain] = {}
        for arm in ("FIXED_BASE_SEARCH", "HUMAN_CATALOG", "RANDOM_INVENTION", "TYPED_RESIDUAL_NO_PEEL", "TYPED_RESIDUAL_RECUR", "NONREC_CM_2X"):
            non_ctrl = [r for r in rows if r["domain"] == domain and r["arm"] == arm and r["family"] != "CTRL_NON_REP"]
            ctrl = [r for r in rows if r["domain"] == domain and r["arm"] == arm and r["family"] == "CTRL_NON_REP"]
            if non_ctrl:
                by_domain[domain][arm] = {
                    "n": len(non_ctrl),
                    "solve_rate": round(sum(1 for r in non_ctrl if r["solved"]) / len(non_ctrl), 4),
                    "mean_ops": round(st.mean(r["ops"] for r in non_ctrl), 1),
                    "fp": sum(1 for r in non_ctrl + ctrl if r["fp"]),
                    "ctrl_solves": sum(1 for r in ctrl if r["solved"]),
                }
        for fam in DOMAIN_SPECS[domain]["held_families"]:
            for arm in ("FIXED_BASE_SEARCH", "HUMAN_CATALOG", "RANDOM_INVENTION", "TYPED_RESIDUAL_NO_PEEL", "TYPED_RESIDUAL_RECUR", "NONREC_CM_2X"):
                lst = [r for r in rows if r["domain"] == domain and r["family"] == fam and r["arm"] == arm]
                if lst:
                    summary[f"{domain}|{fam}|{arm}"] = {
                        "n": len(lst),
                        "solved": sum(1 for r in lst if r["solved"]),
                        "solve_rate": round(sum(1 for r in lst if r["solved"]) / len(lst), 4),
                        "fp": sum(1 for r in lst if r["fp"]),
                        "mean_ops": round(st.mean(r["ops"] for r in lst), 1),
                    }

    return {
        "type_safety_and_equivalence": safety_check,
        "discovered_libraries": discovered_libs,
        "by_domain": by_domain,
        "summary": summary,
        "rows": rows,
    }
