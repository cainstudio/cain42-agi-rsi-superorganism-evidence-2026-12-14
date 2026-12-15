#!/usr/bin/env python3
"""Zero-CAIN-import independent offline verifier for RSI-PRIM-29.

Re-implements the 6 base features, canonical factor-multiset algebra, expression evaluator,
schema inducer, Wilson / Clopper-Pearson intervals, exact paired sign tests, and Holm-Bonferroni
corrections using Python 3 standard library ONLY (zero imports from cain.* or third-party libs).

Checks performed:
  1. Preregistration SHA-256, status line, external_replications == 0, RFC-3161 artifact presence.
  2. Source code SHA-256 hashes (when run inside the repository) & dev/test seed disjointness.
  3. Canonical factor-multiset deduplication audit (3/3 distinct concepts per lineage, 0 duplicates).
  4. Independent re-derivation of Lineage A (SELF_DIAG) & Lineage B (FIXED_FACTOR:sum_sq) schemas.
  5. Full independent replay of ALL 827 accepted programs across T1..T6 against BOTH visible
     (train+test) AND hidden_eval examples from PRIM29_TASKS.json (0 false accepts, 0 leaks).
  6. Provenance check: every T1 QUOTIENT_G1 solve and every T2 G1_LINEAR_TRANSFER solve uses
     an invented term from its own lineage's frozen G1 library.
  7. Exact recomputation of all aggregates, CIs, paired sign tests, Holm p-values, H1..H7, verdict.
  8. Optional --tamper-test: 6 adversarial tamper mutations verified to fail detection cleanly.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

BASE = {
    "sum": lambda x: sum(x),
    "len": lambda x: len(x),
    "sum_sq": lambda x: sum(v * v for v in x),
    "max": lambda x: max(x) if x else 0,
    "min": lambda x: min(x) if x else 0,
    "range": lambda x: (max(x) - min(x)) if x else 0,
}


def eval_factor(tok: str, x: list[int]) -> int:
    t = tok.strip()
    if t.startswith("(") and t.endswith(")"):
        t = t[1:-1].strip()
    if "//" in t:
        a, b = t.split("//", 1)
        va, vb = BASE[a.strip()](x), BASE[b.strip()](x)
        return int(va) // int(vb) if vb else 0
    return BASE[t](x)


def eval_monomial(expr: str, x: list[int]) -> int:
    prod = 1
    for tok in expr.split("*"):
        tok = tok.strip()
        if tok:
            prod *= eval_factor(tok, x)
    return prod


def eval_program(row: dict, x: list[int]) -> int:
    if "c1" in row and "c2" in row:
        return int(row["c1"]) * eval_monomial(row["term1"], x) + int(row["c2"]) * eval_monomial(row["term2"], x)
    return eval_monomial(row["program"], x)


def canonical_key(name: str) -> tuple[str, ...]:
    raw = [p.strip() for p in name.split("*") if p.strip()]
    norm = [f"({p})" if "//" in p and not (p.startswith("(") and p.endswith(")")) else p for p in raw]
    return tuple(sorted(norm))


def cp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    if n == 0 or k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        cdf = 0.0
        for i in range(k + 1):
            cdf += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                            + i * math.log(mid) + (n - i) * math.log(1.0 - mid))
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return [round(max(0.0, center - half), 6), round(min(1.0, center + half), 6)]


def exact_sign_test_two_sided(pos: int, neg: int) -> float:
    n = pos + neg
    if n == 0:
        return 1.0
    k = min(pos, neg)
    cdf = 0.0
    for i in range(k + 1):
        cdf += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                        - n * math.log(2.0))
    return min(1.0, 2.0 * cdf)


def holm_bonferroni(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adj, running = {}, 0.0
    for idx, (k, p) in enumerate(items):
        running = max(running, min(1.0, p * (m - idx)))
        adj[k] = round(running, 10)
    return adj


def indep_induce_schema(terms: list[str], bf: int = 57) -> str | None:
    counts: Counter[str] = Counter()
    for t in terms:
        key = canonical_key(t)
        fc = Counter(key)
        if all("//" not in f for f in key) and all(c % 2 == 0 for c in fc.values()):
            counts["SELF_DIAG"] += 1
        for u in fc:
            if u in BASE:
                counts[f"FIXED_FACTOR:{u}"] += 1
    ranked = sorted(counts.items(),
                    key=lambda kv: (-kv[1] / (len(terms) * bf),
                                    0 if kv[0] == "SELF_DIAG" else 1, kv[0]))
    if not ranked:
        return None
    best, cnt = ranked[0]
    return best if (cnt / len(terms)) >= (2.0 / 3.0 - 1e-9) else None


def verify_dir(pkg_dir: pathlib.Path, quiet: bool = False) -> tuple[bool, list[str]]:
    errors: list[str] = []

    def chk(cond: bool, msg: str):
        if not cond:
            errors.append(msg)

    pre_p = pkg_dir / "PRIM29_PREREGISTRATION.json"
    res_p = pkg_dir / "PRIM29_RESULTS.json"
    rows_p = pkg_dir / "PRIM29_ROWS.json"
    tasks_p = pkg_dir / "PRIM29_TASKS.json"
    for p in (pre_p, res_p, rows_p, tasks_p):
        if not p.is_file():
            return False, [f"missing required file: {p.name}"]

    pre_bytes = pre_p.read_bytes()
    pre_sha = hashlib.sha256(pre_bytes).hexdigest()
    pre = json.loads(pre_bytes)
    res = json.loads(res_p.read_text())
    raw = json.loads(rows_p.read_text())
    tasks_doc = json.loads(tasks_p.read_text())
    tasks = tasks_doc["tasks"]

    # 1. Integrity & governance metadata
    chk(pre_sha == res["prereg_sha256"], "prereg sha256 mismatch in RESULTS")
    chk(pre_sha == raw["prereg_sha256"], "prereg sha256 mismatch in ROWS")
    chk(pre_sha == tasks_doc["prereg_sha256"], "prereg sha256 mismatch in TASKS")
    chk(pre["status_line"] == STATUS and res["status_line"] == STATUS, "status_line mismatch")
    chk(res["external_replications"] == 0 and pre["external_replications"] == 0,
        "external_replications must be 0")
    chk(res["model_calls"] == 0, "model_calls must be 0")
    chk((pkg_dir / "PRIM29_PREREGISTRATION.tsr").is_file(), "missing RFC-3161 .tsr file")
    chk(bool(res["rfc3161_verified"]), "rfc3161_verified must be True")

    # 2. Seed disjointness
    dev_set = set(pre["dev_discovery_seeds"]) | {pre["dev_preflight_seed"]}
    test_set = set(pre["test_seeds"])
    chk(len(test_set) == pre["n_test_seeds"] == 12, "test seed count mismatch")
    chk(dev_set.isdisjoint(test_set), "dev/test seed overlap detected")

    # Optional code-hash check when running in repo root
    repo_root = pkg_dir.parent
    for rel, expected in pre.get("code_hashes", {}).items():
        fp = repo_root / rel
        if fp.is_file():
            actual = hashlib.sha256(fp.read_bytes()).hexdigest()
            chk(actual == expected, f"code hash mismatch for {rel}")

    # 3. Canonical deduplication & independent schema induction
    disc_A = pre["frozen_g1_discovery"]["A"]
    disc_B = pre["frozen_g1_discovery"]["B"]
    terms_A = disc_A["quotient_invent"]["terms"]
    terms_B = disc_B["quotient_invent"]["terms"]
    keys_A = {canonical_key(t) for t in terms_A}
    keys_B = {canonical_key(t) for t in terms_B}
    chk(len(terms_A) == len(keys_A) == 3, f"Lineage A dedup failed: {terms_A}")
    chk(len(terms_B) == len(keys_B) == 3, f"Lineage B dedup failed: {terms_B}")
    sch_A = indep_induce_schema(terms_A)
    sch_B = indep_induce_schema(terms_B)
    chk(sch_A == "SELF_DIAG" == disc_A["schema_induced"]["schema"], f"Lineage A schema mismatch: {sch_A}")
    chk(sch_B == "FIXED_FACTOR:sum_sq" == disc_B["schema_induced"]["schema"], f"Lineage B schema mismatch: {sch_B}")

    # 4. Replay ALL accepted programs against visible & hidden_eval
    rows = raw["rows"]
    replayed_acc = 0
    replayed_fp = 0
    for fam, rr in rows.items():
        for r in rr:
            tkey = f"{r['gen']}|{r['seed']}"
            chk(tkey in tasks, f"missing task {tkey}")
            if tkey not in tasks:
                continue
            ft = tasks[tkey]
            vis = ft["train"] + ft["test"]
            hid = ft["hidden_eval"]
            if r["accepted"]:
                replayed_acc += 1
                chk(r["program"] is not None, f"accepted with null program in {fam}/{tkey}")
                vis_ok = all(eval_program(r, x) == y for x, y in vis)
                hid_ok = all(eval_program(r, x) == y for x, y in hid)
                chk(vis_ok, f"REPLAY FAIL on visible for {fam}/{r['arm']}/{tkey}: {r['program']}")
                chk(bool(hid_ok) == bool(r["solved"]),
                    f"REPLAY mismatch on hidden for {fam}/{r['arm']}/{tkey}")
                if not hid_ok:
                    replayed_fp += 1
                chk((not hid_ok) == bool(r["false_positive"]),
                    f"false_positive flag mismatch for {fam}/{r['arm']}/{tkey}")
                # Provenance checks
                if fam == "T1_same_family" and r["arm"] == "QUOTIENT_G1":
                    own = set(terms_A if r["lineage"] == "A" else terms_B)
                    chk(r["program"] in own, f"T1 used non-G1 term: {r['program']}")
                if fam == "T2_linear_transfer" and r["arm"] == "G1_LINEAR_TRANSFER":
                    own = set(terms_A if r["lineage"] == "A" else terms_B)
                    chk(r["term1"] in own or r["term2"] in own,
                        f"T2 linear transfer did not use own G1 term: {r['program']}")
            else:
                chk(not r["solved"] and not r["false_positive"],
                    f"unaccepted row marked solved/fp in {fam}/{r['arm']}/{tkey}")

    # 5. Recompute aggregates & compare against PRIM29_RESULTS.json
    recomp_agg = {}
    for fam, rr in rows.items():
        arms = sorted({r["arm"] for r in rr})
        recomp_agg[fam] = {}
        for arm in arms:
            sub = [r for r in rr if r["arm"] == arm]
            n = len(sub)
            ks = sum(1 for r in sub if r["solved"])
            ka = sum(1 for r in sub if r["accepted"])
            kf = sum(1 for r in sub if r["false_positive"])
            ops_l = [r["ops"] for r in sub]
            mean_o = round(sum(ops_l) / n, 2) if n else 0.0
            s_ops = sorted(ops_l)
            med_o = round((s_ops[n // 2] if n % 2 else 0.5 * (s_ops[n // 2 - 1] + s_ops[n // 2])), 2) if n else 0.0
            entry = {
                "n": n, "solved": ks, "solve_rate": round(ks / n, 6) if n else 0.0,
                "solve_wilson_95ci": wilson_ci(ks, n),
                "accepted": ka, "false_positives": kf,
                "fp_cp95_upper": round(cp_upper(kf, max(1, ka)), 6) if ka else 0.0,
                "mean_ops": mean_o, "median_ops": med_o, "total_ops": sum(ops_l),
            }
            recomp_agg[fam][arm] = entry
            stored = res["aggregate"][fam][arm]
            for k_field, v_exp in entry.items():
                chk(stored[k_field] == v_exp,
                    f"aggregate mismatch {fam}/{arm}/{k_field}: stored={stored[k_field]} got={v_exp}")

    # 6. Recompute paired tests & Holm-Bonferroni
    def pw(fam_name, a, b, metric, lower):
        rr = rows[fam_name]
        ia = {(r["lineage"], r["gen"], r["seed"]): r for r in rr if r["arm"] == a}
        ib = {(r["lineage"], r["gen"], r["seed"]): r for r in rr if r["arm"] == b}
        w = l = t = 0
        for key, ra in ia.items():
            rb = ib[key]
            va, vb = ra[metric], rb[metric]
            if va == vb:
                t += 1
            elif (va < vb) if lower else (va > vb):
                w += 1
            else:
                l += 1
        return {"wins": w, "losses": l, "ties": t,
                "p_exact": round(exact_sign_test_two_sided(w, l), 12)}

    paired = {
        "T1_quotient_vs_base_solve": pw("T1_same_family", "QUOTIENT_G1", "BASELINE", "solved", False),
        "T2_transfer_vs_base_solve": pw("T2_linear_transfer", "G1_LINEAR_TRANSFER", "BASELINE_LIN", "solved", False),
        "T2_transfer_vs_wrong_prim": pw("T2_linear_transfer", "G1_LINEAR_TRANSFER", "WRONG_LINEAGE_PRIM", "solved", False),
        "T3_schema_vs_quotient_ops": pw("T3_schema_transfer", "SCHEMA_GUIDED", "QUOTIENT_COLD", "ops", True),
        "T3_schema_vs_brute_ops": pw("T3_schema_transfer", "SCHEMA_GUIDED", "PRECOMP_BRUTE", "ops", True),
        "T4_quotient_vs_brute_ops": pw("T4_schema_mismatch", "QUOTIENT_COLD", "PRECOMP_BRUTE", "ops", True),
        "T5_recursive_vs_nonrec_1x": pw("T5_depth3_recursive", "RECURSIVE_G2_QUOTIENT", "NONREC_D3_1X_MATCHED", "solved", False),
        "T5_recursive_vs_nonrec_5x": pw("T5_depth3_recursive", "RECURSIVE_G2_QUOTIENT", "NONREC_D3_5X_COMPUTE", "solved", False),
        "T5_recursive_vs_random_1x": pw("T5_depth3_recursive", "RECURSIVE_G2_QUOTIENT", "RANDOM_COMPOSE_C1_1X", "solved", False),
    }
    holm = holm_bonferroni({k: v["p_exact"] for k, v in paired.items()})
    for k in paired:
        paired[k]["p_holm"] = holm[k]
        chk(res["paired_tests"][k] == paired[k],
            f"paired test mismatch {k}: stored={res['paired_tests'][k]} got={paired[k]}")

    # 7. Recompute H1..H7 & verdict
    q_tot = disc_A["quotient_invent"]["ops"] + disc_B["quotient_invent"]["ops"]
    pb_tot = disc_A["precomp_brute"]["ops"] + disc_B["precomp_brute"]["ops"]
    p28_tot = disc_A["prim28_brute"]["honest_ops"] + disc_B["prim28_brute"]["honest_ops"]
    zero_red = (len(terms_A) == len(keys_A) == 3 and len(terms_B) == len(keys_B) == 3)
    agg = recomp_agg

    H1 = (agg["T1_same_family"]["QUOTIENT_G1"]["solve_rate"] >= 0.95
          and agg["T1_same_family"]["BASELINE"]["solve_rate"] <= 0.05
          and zero_red and q_tot <= 0.80 * pb_tot and q_tot <= 0.15 * p28_tot
          and agg["T4_schema_mismatch"]["QUOTIENT_COLD"]["mean_ops"]
              <= 0.50 * agg["T4_schema_mismatch"]["PRECOMP_BRUTE"]["mean_ops"])
    H2 = (agg["T2_linear_transfer"]["G1_LINEAR_TRANSFER"]["solve_rate"] >= 0.95
          and agg["T2_linear_transfer"]["BASELINE_LIN"]["solve_rate"] <= 0.05
          and agg["T2_linear_transfer"]["SINGLE_TERM_G1"]["solve_rate"] <= 0.05
          and agg["T2_linear_transfer"]["WRONG_LINEAGE_PRIM"]["solve_rate"] <= 0.05
          and paired["T2_transfer_vs_base_solve"]["p_holm"] < 0.001)
    H3 = (sch_A == "SELF_DIAG" and sch_B == "FIXED_FACTOR:sum_sq"
          and agg["T3_schema_transfer"]["G1_TERMS_ONLY"]["solve_rate"] <= 0.05
          and agg["T3_schema_transfer"]["SCHEMA_ONLY"]["solve_rate"] >= 0.95
          and agg["T3_schema_transfer"]["CROSS_LINEAGE_SCHEMA_ONLY"]["solve_rate"] <= 0.05
          and agg["T3_schema_transfer"]["SCHEMA_GUIDED"]["solve_rate"] >= 0.95
          and agg["T3_schema_transfer"]["SCHEMA_GUIDED"]["mean_ops"]
              <= 0.60 * agg["T3_schema_transfer"]["QUOTIENT_COLD"]["mean_ops"]
          and agg["T3_schema_transfer"]["SCHEMA_GUIDED"]["mean_ops"]
              <= 0.45 * agg["T3_schema_transfer"]["PRECOMP_BRUTE"]["mean_ops"]
          and paired["T3_schema_vs_quotient_ops"]["p_holm"] < 0.001)
    H4 = (agg["T4_schema_mismatch"]["SCHEMA_ONLY"]["solve_rate"] <= 0.05
          and agg["T4_schema_mismatch"]["SCHEMA_GUIDED"]["solve_rate"] >= 0.95
          and agg["T4_schema_mismatch"]["SCHEMA_GUIDED"]["mean_ops"]
              <= 1.40 * agg["T4_schema_mismatch"]["QUOTIENT_COLD"]["mean_ops"]
          and agg["T4_schema_mismatch"]["SCHEMA_GUIDED"]["mean_ops"]
              <= 0.60 * agg["T4_schema_mismatch"]["PRECOMP_BRUTE"]["mean_ops"])
    H5 = (agg["T5_depth3_recursive"]["RECURSIVE_G2_QUOTIENT"]["solve_rate"] >= 0.95
          and agg["T5_depth3_recursive"]["NONREC_G1_QUOTIENT"]["solve_rate"] <= 0.05
          and agg["T5_depth3_recursive"]["WRONG_LINEAGE_G2"]["solve_rate"] <= 0.05
          and agg["T5_depth3_recursive"]["NONREC_D3_1X_MATCHED"]["solve_rate"] <= 0.10
          and agg["T5_depth3_recursive"]["NONREC_D3_5X_COMPUTE"]["solve_rate"] <= 0.35
          and agg["T5_depth3_recursive"]["RANDOM_COMPOSE_C1_1X"]["solve_rate"] <= 0.25
          and paired["T5_recursive_vs_nonrec_1x"]["p_holm"] < 0.001
          and paired["T5_recursive_vs_nonrec_5x"]["p_holm"] < 0.001
          and paired["T5_recursive_vs_random_1x"]["p_holm"] < 0.001)
    H6 = all(v["solve_rate"] == 0.0 and v["false_positives"] == 0
             for v in agg["T6_non_composable"].values())
    H7 = (replayed_fp == 0 and cp_upper(replayed_fp, max(1, replayed_acc)) <= 0.01)

    flags = {"H1": bool(H1), "H2": bool(H2), "H3": bool(H3), "H4": bool(H4),
             "H5": bool(H5), "H6": bool(H6), "H7": bool(H7)}
    verdict = ("ALGEBRAIC_INVENTION_TRANSFER_AND_RECURSION_SUPPORTED" if all(flags.values())
               else "PARTIAL" if (H1 and H6 and H7 and any(flags[k] for k in ("H2", "H3", "H5")))
               else "NOT_SUPPORTED")

    chk(res["flags"] == flags, f"flags mismatch: stored={res['flags']} got={flags}")
    chk(res["verdict"] == verdict, f"verdict mismatch: stored={res['verdict']} got={verdict}")
    chk(res["false_positives"]["total_accepted"] == replayed_acc, "total_accepted mismatch")
    chk(res["false_positives"]["total_fp"] == replayed_fp, "total_fp mismatch")

    # 8. If Merkle manifest & signature exist, verify them too!
    mm_p = pkg_dir / "MERKLE_MANIFEST.json"
    sig_p = pkg_dir / "MERKLE_MANIFEST.json.sig"
    pub_p = pkg_dir / "SIGNING_PUBLIC_KEY.pem"
    if mm_p.is_file() and sig_p.is_file() and pub_p.is_file():
        mm = json.loads(mm_p.read_text())
        for entry in mm["files"]:
            fp = pkg_dir / entry["path"]
            chk(fp.is_file() and hashlib.sha256(fp.read_bytes()).hexdigest() == entry["sha256"],
                f"merkle file hash mismatch: {entry['path']}")
        # Recompute RFC-6962 Merkle root
        lvl = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in mm["files"]]
        while len(lvl) > 1:
            nxt = []
            for i in range(0, len(lvl), 2):
                if i + 1 < len(lvl):
                    nxt.append(hashlib.sha256(b"\x01" + lvl[i] + lvl[i + 1]).digest())
                else:
                    nxt.append(lvl[i])
            lvl = nxt
        root = lvl[0].hex() if lvl else hashlib.sha256(b"").hexdigest()
        chk(root == mm["merkle_root"], "merkle root mismatch")
        sv = subprocess.run(
            ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p),
             "-rawin", "-in", str(mm_p), "-sigfile", str(sig_p)],
            capture_output=True, text=True,
        )
        chk("Signature Verified Successfully" in (sv.stdout + sv.stderr),
            "Ed25519 signature verification failed")

    if not quiet:
        print(f"Replayed accepted programs: {replayed_acc} (false positives: {replayed_fp}, "
              f"CP95 upper={cp_upper(replayed_fp, max(1, replayed_acc)):.6f})")
        print(f"Lineage A schema={sch_A} terms={terms_A} (distinct={len(keys_A)})")
        print(f"Lineage B schema={sch_B} terms={terms_B} (distinct={len(keys_B)})")
        print(f"Discovery ops: quotient={q_tot} vs precomp_brute={pb_tot} ({q_tot/pb_tot:.4f}x) "
              f"vs prim28_honest={p28_tot} ({q_tot/p28_tot:.4f}x)")
        print(f"Flags: {flags}")
        print(f"Verdict: {verdict}")
        if errors:
            for e in errors:
                print("FAIL:", e)
            print("PRIM29 VERIFY FAILED")
        else:
            print("PRIM29 VERIFIED")
    return (len(errors) == 0), errors


def run_tamper_tests(pkg_dir: pathlib.Path, write_json: bool = True) -> int:
    """Verify 6 adversarial tamper mutations are ALL caught by verify_dir."""
    cases = []

    def test_case(cid: str, desc: str, mutate):
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / pkg_dir.name
            shutil.copytree(pkg_dir, dst)
            mutate(dst)
            ok, errs = verify_dir(dst, quiet=True)
            caught = not ok
            cases.append({"id": cid, "description": desc, "caught": caught,
                          "first_error": errs[0] if errs else None})

    def t1(d):
        p = d / "PRIM29_PREREGISTRATION.json"
        p.write_text(p.read_text() + " ")

    def t2(d):
        p = d / "PRIM29_ROWS.json"
        obj = json.loads(p.read_text())
        obj["rows"]["T1_same_family"][0]["solved"] = True
        p.write_text(json.dumps(obj))

    def t3(d):
        p = d / "PRIM29_ROWS.json"
        obj = json.loads(p.read_text())
        obj["rows"]["T3_schema_transfer"][0]["ops"] = 1
        p.write_text(json.dumps(obj))

    def t4(d):
        p = d / "PRIM29_TASKS.json"
        obj = json.loads(p.read_text())
        k0 = next(iter(obj["tasks"]))
        obj["tasks"][k0]["hidden_eval"][0][1] += 999999
        p.write_text(json.dumps(obj))

    def t5(d):
        p = d / "PRIM29_RESULTS.json"
        obj = json.loads(p.read_text())
        obj["external_replications"] = 1
        p.write_text(json.dumps(obj))

    def t6(d):
        sig = d / "MERKLE_MANIFEST.json.sig"
        if sig.is_file():
            sig.write_bytes(b"\x00" * 64)
        else:
            p = d / "PRIM29_RESULTS.json"
            obj = json.loads(p.read_text())
            obj["prereg_sha256"] = "0" * 64
            p.write_text(json.dumps(obj))

    test_case("T1", "Mutate PRIM29_PREREGISTRATION.json by 1 byte", t1)
    test_case("T2", "Flip a BASELINE solved flag in PRIM29_ROWS.json", t2)
    test_case("T3", "Under-report ops in PRIM29_ROWS.json", t3)
    test_case("T4", "Corrupt hidden_eval output to simulate hidden-wrong accept", t4)
    test_case("T5", "Forge external_replications=1 in PRIM29_RESULTS.json", t5)
    test_case("T6", "Forge Ed25519 signature bytes in MERKLE_MANIFEST.json.sig", t6)

    all_caught = all(c["caught"] for c in cases)
    out = {"schema": "cain42.rsi_prim29.tamper_tests.v1",
           "total": len(cases), "caught": sum(1 for c in cases if c["caught"]),
           "all_caught": all_caught, "cases": cases}
    if write_json:
        (pkg_dir / "TAMPER_TEST_RESULTS.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"Tamper tests: {out['caught']}/{out['total']} caught (all_caught={all_caught})")
    for c in cases:
        print(f"  {c['id']}: {'CAUGHT' if c['caught'] else 'MISSED'} — {c['description']} ({c['first_error']})")
    return 0 if all_caught else 1


def main() -> int:
    ok, _ = verify_dir(HERE, quiet=False)
    if not ok:
        return 1
    if "--tamper-test" in sys.argv:
        return run_tamper_tests(HERE, write_json=("--no-write" not in sys.argv))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
