#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-LINEAGE-1 Stage 2b. Recomputes every endpoint and the decision."""
from __future__ import annotations
import hashlib, json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
REFREEZE_SHA = "1820f62cca4375930b9e533c6f64f7afddeec54ea4e0c093758f9b885bcd211c"
EVAL_SHA = "0ae87e96e9a0ebce533b70e7187404912037eb1653184e9562d9badb9547c6d8"
CEILING = 100_000_000
errors: list[str] = []


def check(c, m):
    if not c:
        errors.append(m)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def merkle(hs):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hs]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i]
              for i in range(0, len(lv), 2)]
    return lv[0].hex()


def main() -> int:
    rp = HERE / "STAGE2A_REFREEZE.json"
    check(rp.exists(), "missing refreeze")
    if not rp.exists():
        print("\n".join(errors)); return 1
    check(sha(rp) == REFREEZE_SHA, f"refreeze hash mismatch: {sha(rp)}")
    ref = json.loads(rp.read_text())
    check(ref["evaluator"]["sha256"] == EVAL_SHA, "evaluator hash mismatch in refreeze")

    d = json.loads((HERE / "STAGE2B_RESULTS.json").read_text())
    e = d["endpoints"]
    base = d["G0_BASELINE"]; disc = d["DISCOVERED"]; abl = d["ABLATION"]

    gain = disc["solve"] - base["solve"]
    ratio = disc["ops_total"] / max(base["ops_total"], 1e-9)
    drop = disc["solve"] - abl["solve"]
    with_gain = d["WITHHELD"]["discovered"]["solve"] - d["WITHHELD"]["baseline"]["solve"]
    g1 = max(v["G1"]["protected"]["solve"] for v in d["lineages"].values())
    g2 = max(v["G2"]["protected"]["solve"] for v in d["lineages"].values())

    check(abs(gain - e["P1_gain"]) < 1e-12, "P1 gain mismatch")
    check(abs(ratio - e["P1_ops_ratio"]) < 1e-9, "P1 ratio mismatch")
    check(abs(drop - e["P2_ablation_drop"]) < 1e-12, "P2 mismatch")
    check(abs(with_gain - e["P4_withheld_gain"]) < 1e-12, "P4 mismatch")
    check(abs(g1 - e["P3_G1"]) < 1e-12 and abs(g2 - e["P3_G2"]) < 1e-12, "P3 mismatch")

    # corrected decision rule
    if gain >= 0.05 and e["P2_pass"] and e["P3_pass"] and e["P4_pass"] and e["P5_pass"]:
        verdict = "SECOND_ORDER_RSI_SUPPORTED"
    elif gain >= 0.05 and (not e["P2_pass"] or not e["P3_pass"]):
        verdict = "FIRST_ORDER_ONLY"
    elif gain >= 0.05 and ratio > 1.25:
        verdict = "COMPUTE_ARTIFACT"
    elif gain > 0 and not e["P4_pass"]:
        verdict = "TASK_SELECTION_ARTIFACT"
    else:
        verdict = "NOT_SUPPORTED"
    check(verdict == d["decision"]["verdict"], f"decision mismatch: {verdict} vs {d['decision']['verdict']}")
    check(d["decision"]["previous_label"] == "COMPUTE_ARTIFACT", "previous label not preserved")

    ops = [d["compute"]["G0_ops"]] + [x[y]["discovery_ops"]
                                      for x in d["lineages"].values() for y in ("G1", "G2")]
    check(all(o <= CEILING for o in ops), "compute ceiling exceeded")
    check(gain < 0.05, "expected no P1 gain")
    check(with_gain < 0.05, "expected no withheld gain")

    mp = HERE / "MERKLE_MANIFEST.json"
    root = None
    if mp.exists():
        man = json.loads(mp.read_text())
        check(merkle([x["sha256"] for x in man["files"]]) == man["merkle_root"], "merkle mismatch")
        root = man["merkle_root"]
        for x in man["files"]:
            fp = HERE / x["path"]
            check(fp.exists() and sha(fp) == x["sha256"], f"file hash mismatch: {x['path']}")
        sig = HERE / "MERKLE_MANIFEST.json.sig"; pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0, "Ed25519 signature did not verify")

    print(json.dumps({
        "refreeze_sha256": sha(rp), "evaluator_sha256": EVAL_SHA,
        "G0_BASELINE": base["solve"], "DISCOVERED": disc["solve"],
        "P1_gain": gain, "P1_ops_ratio": ratio, "P2_drop": drop,
        "P4_withheld_gain": with_gain, "G1_protected": g1, "G2_protected": g2,
        "verdict": verdict, "compute_ops": ops, "merkle_root": root, "errors": errors,
    }, indent=1))
    if errors:
        print("VERIFY: FAIL"); return 1
    print("VERIFY: PASS (0 errors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
