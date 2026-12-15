#!/usr/bin/env python3
"""Master verifier and index for the four active-probing reproduction kits.

- re-runs each kit's standalone verifier in an isolated interpreter
- verifies each kit's Merkle manifest signature
- records hashes and the current external-replication count (from the canonical
  CAIN42_EXTERNAL_REPRODUCTIONS.json ledger, read-only)

This does NOT create an external replication. A local run by the operator is
internal validation.
"""
from __future__ import annotations
import hashlib, json, pathlib, subprocess, sys

REPO = pathlib.Path("/root/cain-studio-platform")
OUT = REPO / "CAIN42_RSI_REPRO_SUITE_INDEX_2026-12-12"
OUT.mkdir(exist_ok=True)
LEDGER = REPO / "CAIN42_EXTERNAL_REPRODUCTIONS.json"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"

KITS = [
    {"id": "v1_integer_lists", "dir": "CAIN42_RSI_EXTERNAL_REPRO_KIT_2026-12-12",
     "verifier": "verify_kit.py", "kit": "active_probe_repro.py",
     "verification": "KIT_VERIFICATION.json", "expected": "EXPECTED_OUTPUT.json",
     "claim": "entropy-guided probes beat a passive order on 12 integer-list atoms"},
    {"id": "v2_adversarial", "dir": "CAIN42_RSI_EXTERNAL_REPRO_KIT_V2_2026-12-12",
     "verifier": "verify_kit_v2.py", "kit": "active_probe_repro_v2.py",
     "verification": "KIT_V2_VERIFICATION.json", "expected": "EXPECTED_OUTPUT_V2.json",
     "claim": "the gain is information-guided, not merely adaptive or fixed"},
    {"id": "v3_strings", "dir": "CAIN42_RSI_EXTERNAL_REPRO_KIT_V3_2026-12-12",
     "verifier": "verify_kit_v3.py", "kit": "active_probe_repro_v3.py",
     "verification": "KIT_V3_VERIFICATION.json", "expected": "EXPECTED_OUTPUT_V3.json",
     "claim": "the mechanism transfers to string inputs and a new atom catalog"},
    {"id": "v4_noisy20", "dir": "CAIN42_RSI_EXTERNAL_REPRO_KIT_V4_2026-12-12",
     "verifier": "verify_kit_v4.py", "kit": "active_probe_repro_v4.py",
     "verification": "KIT_V4_VERIFICATION.json", "expected": "EXPECTED_OUTPUT_V4.json",
     "claim": "the mechanism survives 20 atoms and observation noise"},
]


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_sig(pkg: pathlib.Path) -> bool:
    pub = pkg / "SIGNING_PUBLIC_KEY.pem"
    man = pkg / "MERKLE_MANIFEST.json"
    sig = pkg / "MERKLE_MANIFEST.json.sig"
    if not (pub.exists() and man.exists() and sig.exists()):
        return False
    r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                        "-rawin", "-in", str(man), "-sigfile", str(sig)],
                       capture_output=True, text=True)
    return r.returncode == 0 and "Signature Verified Successfully" in (r.stdout + r.stderr)


def main() -> int:
    fails = []
    entries = []
    for k in KITS:
        pkg = REPO / k["dir"]
        vr = subprocess.run([sys.executable, "-I", str(pkg / k["verifier"])],
                            capture_output=True, text=True)
        ok_run = vr.returncode == 0
        ok_sig = verify_sig(pkg)
        vp = pkg / k["verification"]
        vj = json.loads(vp.read_text()) if vp.exists() else {}
        ok_int = vj.get("integrity") == "PASS"
        if not (ok_run and ok_sig and ok_int):
            fails.append({"id": k["id"], "run": ok_run, "signature": ok_sig, "integrity": ok_int})
        entries.append({
            "id": k["id"], "claim": k["claim"], "directory": k["dir"],
            "kit_sha256": sha(pkg / k["kit"]),
            "expected_sha256": sha(pkg / k["expected"]),
            "verifier": k["verifier"],
            "verifier_exit": vr.returncode,
            "manifest_signature_verified": ok_sig,
            "internal_validation": "PASS" if ok_int else "FAIL",
            "external_replication": "0 (none recorded)",
        })
    ledger = json.loads(LEDGER.read_text())
    external = len(ledger.get("records", []))
    payload = {
        "schema": "cain42.rsi.repro_suite_index.v1",
        "status_line": STATUS,
        "generated_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
        "kits": entries,
        "external_replications_recorded": external,
        "canonical_ledger": str(LEDGER.relative_to(REPO)),
        "canonical_ledger_definition": ledger.get("definition"),
        "all_internal_checks_pass": not fails,
        "failures": fails,
        "note": "A local suite run is internal validation. Only an unaffiliated run "
                "recorded by the canonical append-only ledger counts as replication.",
    }
    (OUT / "REPRO_SUITE_INDEX.json").write_text(json.dumps(payload, indent=1) + "\n")
    # human-readable index
    L = ["# RSI Active-Probing Reproduction Suite — Index", "", f"**Status:** {STATUS}", "",
         f"**External replications recorded:** {external}", "",
         "| kit | claim | kit SHA-256 (first 16) | internal | signature |", "|---|---|---|---|---|"]
    for e in entries:
        L.append(f"| `{e['id']}` | {e['claim']} | `{e['kit_sha256'][:16]}` | "
                 f"{e['internal_validation']} | {e['manifest_signature_verified']} |")
    L += ["", "## Run the whole suite", "",
          "```bash", "python3 -I verify_suite.py", "```", "",
          "Each kit is also independently runnable: `python3 -I <kit_dir>/verify_kit*.py`.", "",
          "## What counts as replication", "",
          "Only an unaffiliated party running a kit and recording the output hash in the",
          "canonical append-only ledger (`CAIN42_EXTERNAL_REPRODUCTIONS.json`). A local",
          "suite run, operator-controlled CI, or CAIN-internal execution is internal",
          "validation. The ledger currently records **0** external replications.", ""]
    (OUT / "REPRO_SUITE_INDEX.md").write_text("\n".join(L))
    print(f"kits={len(entries)} internal_pass={not fails} external={external}")
    for f in fails:
        print("FAIL", f)
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
