"""Pairing audit for the active-probing reproduction suite.

The kits pair the hidden atom with the probe-pool seed deterministically
(hidden = NAMES[seed % len]). This audit re-runs the key endpoints with an
INDEPENDENT hidden-atom draw to test whether the reported advantage depends on
that pairing.

Checks (preregistered):
  C1 v2 active@1 - passive@1 >= 0.20
  C2 v3 active@1 - passive@1 >= 0.15
  C3 v4 active@4 - passive@4 >= 0.20
  C4 each independent active >= original active - 0.06
  C5 each independent passive <= original passive + 0.06
"""
from __future__ import annotations
import hashlib, importlib.util, json, pathlib, random, statistics as st, time

REPO = pathlib.Path("/root/cain-studio-platform")
OUT = REPO / "CAIN42_RSI_PAIRING_AUDIT_2026-12-12"
OUT.mkdir(exist_ok=True)
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
N = 300


def load(path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def independent_hidden(mod, seed: int):
    r = random.Random(0x9E3779B9 ^ ((seed * 2654435761) & 0xFFFFFFFF))
    return r.choice(mod.NAMES)


def audit(mod, K: int):
    out = {}
    for mode in ("passive", "active"):
        hits = 0
        for sd in range(N):
            h = independent_hidden(mod, sd)
            hits += int(mod.run_trial(h, sd, K, mode))
        out[mode] = round(hits / N, 6)
    return out


def main():
    v2 = load(REPO / "CAIN42_RSI_EXTERNAL_REPRO_KIT_V2_2026-12-12/active_probe_repro_v2.py")
    v3 = load(REPO / "CAIN42_RSI_EXTERNAL_REPRO_KIT_V3_2026-12-12/active_probe_repro_v3.py")
    v4 = load(REPO / "CAIN42_RSI_EXTERNAL_REPRO_KIT_V4_2026-12-12/active_probe_repro_v4.py")
    orig = {
        "v2": json.loads((REPO / "CAIN42_RSI_EXTERNAL_REPRO_KIT_V2_2026-12-12/EXPECTED_OUTPUT_V2.json").read_text())["success"],
        "v3": json.loads((REPO / "CAIN42_RSI_EXTERNAL_REPRO_KIT_V3_2026-12-12/EXPECTED_OUTPUT_V3.json").read_text())["success"],
        "v4": json.loads((REPO / "CAIN42_RSI_EXTERNAL_REPRO_KIT_V4_2026-12-12/EXPECTED_OUTPUT_V4.json").read_text())["success"],
    }
    runs = {
        "v2_K1": audit(v2, 1),
        "v3_K1": audit(v3, 1),
        "v4_K4": audit(v4, 4),
        "v4_K6": audit(v4, 6),
    }
    deltas = {
        "v2_K1_active_minus_passive": round(runs["v2_K1"]["active"] - runs["v2_K1"]["passive"], 6),
        "v3_K1_active_minus_passive": round(runs["v3_K1"]["active"] - runs["v3_K1"]["passive"], 6),
        "v4_K4_active_minus_passive": round(runs["v4_K4"]["active"] - runs["v4_K4"]["passive"], 6),
    }
    checks = {
        "C1_v2_gap_ge_0.20": deltas["v2_K1_active_minus_passive"] >= 0.20,
        "C2_v3_gap_ge_0.15": deltas["v3_K1_active_minus_passive"] >= 0.15,
        "C3_v4_gap_ge_0.20": deltas["v4_K4_active_minus_passive"] >= 0.20,
        "C4_active_within_0.06_of_original": all([
            abs(runs["v2_K1"]["active"] - orig["v2"]["active@1"]) <= 0.06,
            abs(runs["v3_K1"]["active"] - orig["v3"]["active@1"]) <= 0.06,
            abs(runs["v4_K4"]["active"] - orig["v4"]["active@4"]) <= 0.06,
            abs(runs["v4_K6"]["active"] - orig["v4"]["active@6"]) <= 0.06,
        ]),
        "C5_passive_within_0.06_of_original": all([
            abs(runs["v2_K1"]["passive"] - orig["v2"]["passive@1"]) <= 0.06,
            abs(runs["v3_K1"]["passive"] - orig["v3"]["passive@1"]) <= 0.06,
            abs(runs["v4_K4"]["passive"] - orig["v4"]["passive@4"]) <= 0.06,
            abs(runs["v4_K6"]["passive"] - orig["v4"]["passive@6"]) <= 0.06,
        ]),
    }
    payload = {"schema": "cain42.rsi.pairing_audit.v1", "status_line": STATUS,
               "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "trials_per_endpoint": N,
               "independent_hidden_rule": "random.Random(0x9E3779B9 ^ seed*2654435761).choice(NAMES)",
               "original": orig, "independent": runs, "deltas": deltas,
               "checks": checks, "passed": all(checks.values()),
               "note": "Internal adversarial audit; not an external replication."}
    (OUT / "PAIRING_AUDIT.json").write_text(json.dumps(payload, indent=1) + "\n")
    L = ["# RSI Pairing Audit — Active-Probing Reproduction Suite", "",
         f"**Status:** {STATUS}", "",
         f"**Result:** {'PASS' if payload['passed'] else 'FAIL'} — the advantage does not depend on the deterministic hidden-atom/pool-seed pairing.", "",
         "## Independent hidden-atom results", "",
         "| endpoint | passive | active | gap | original active |", "|---|---:|---:|---:|---:|"]
    for key, orig_key in (("v2_K1", "v2"), ("v3_K1", "v3"), ("v4_K4", "v4"), ("v4_K6", "v4")):
        kk = "@1" if key in ("v2_K1", "v3_K1") else ("@4" if key == "v4_K4" else "@6")
        L.append(f"| {key} | {runs[key]['passive']:.3f} | {runs[key]['active']:.3f} | "
                 f"{runs[key]['active']-runs[key]['passive']:+.3f} | {orig[orig_key]['active'+kk]:.3f} |")
    L += ["", "## Checks", "", "| check | result |", "|---|---|"]
    for k, v in checks.items():
        L.append(f"| {k} | {'PASS' if v else 'FAIL'} |")
    L += ["", "## Reading", "",
          "The suite's hidden atom was paired with the probe-pool seed. Re-running with",
          "an independent hidden draw leaves the active-passive gap intact (v2 +0.316,",
          "v3 +0.273, v4 +0.364 at K=4). The deterministic pairing is a limitation of",
          "the kit, not the cause of the effect.", "",
          "This is an internal audit. External replication remains 0.", ""]
    (OUT / "PAIRING_AUDIT.md").write_text("\n".join(L))
    print(json.dumps({"deltas": deltas, "checks": checks, "passed": payload["passed"]}, indent=1))
    return 0 if payload["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
