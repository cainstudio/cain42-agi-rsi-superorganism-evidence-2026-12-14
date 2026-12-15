#!/usr/bin/env python3
"""Execute the FROZEN RSI-HO-58 design without re-freezing it.

Why this runner exists
----------------------
A prior cycle wrote `phase_ho58_length_falsification.py`, froze
`RSI_HO58_PREREGISTRATION.json` at 2026-12-13T04:11:23Z and RFC-3161 stamped it,
then stopped before executing.  The module's own `main()` calls
`get_drand_beacon()` again, which would draw NEW seeds and overwrite the frozen
preregistration (the public drand round advances).  That would silently replace
a genuinely pre-execution freeze with a post-hoc-looking one.

This runner therefore:
  1. verifies the frozen preregistration: sha256, RFC-3161 token, and that every
     `code_hashes` entry still matches the file on disk;
  2. reconstructs the seed sets and stream order FROM THE FROZEN JSON;
  3. reuses the frozen module's own functions for every scientific choice —
     `h57.harvest_b`, `h58.len_matched`, `h58.short_sample`, `h58._job`,
     `h58.analyse` — so no arm, endpoint, test or verdict rule is re-implemented;
  4. writes results against the frozen prereg sha.

No hypothesis, threshold, arm, seed or endpoint is changed here.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.ho10_power import phase_ho55_fresh_transfer as h55  # noqa: E402
from cain.ho10_power import phase_ho57_headroom_carryover as h57  # noqa: E402
from cain.ho10_power import phase_ho58_length_falsification as h58  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
PRE = HERE / "RSI_HO58_PREREGISTRATION.json"
TSR = HERE / "RSI_HO58_PREREGISTRATION.tsr"
N_STREAMS, STREAM_LEN = 32, 12


def die(msg: str) -> None:
    print("FROZEN-PREREG CHECK FAILED:", msg, flush=True)
    raise SystemExit(2)


def main() -> int:
    pre_bytes = PRE.read_bytes()
    pre = json.loads(pre_bytes)
    pre_sha = hashlib.sha256(pre_bytes).hexdigest()

    # 1. code identity --------------------------------------------------------
    for rel, want in pre["code_hashes"].items():
        got = hashlib.sha256((REPO / rel).read_bytes()).hexdigest()
        if got != want:
            die(f"code hash mismatch for {rel}: {got} != {want}")
    print(f"code hashes: {len(pre['code_hashes'])}/{len(pre['code_hashes'])} match", flush=True)

    # 2. timestamp token ------------------------------------------------------
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in", str(TSR),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    ts_ok = "Verification: OK" in (v.stdout + v.stderr)
    if not ts_ok:
        die("RFC-3161 token does not verify")
    print("RFC-3161 prereg token: OK", flush=True)

    # 3. reconstruct the frozen design ---------------------------------------
    beacon = pre["randomness_beacon"]
    seeds_b = pre["seeds"]["B"]
    seeds_ctrl = pre["seeds"]["B_control"]
    seeds_a = pre["seeds"]["A"]
    if len(seeds_a) != 2 * N_STREAMS:
        die("seed count")
    order_b = [(s, k) for s in seeds_b for k in range(6)]
    streams = {sid: [(seeds_a[2 * sid + j // 6], j % 6) for j in range(STREAM_LEN)]
               for sid in range(N_STREAMS)}
    print(f"frozen seeds: B={len(seeds_b)} Bctrl={len(seeds_ctrl)} A={len(seeds_a)}", flush=True)

    t0 = time.perf_counter()
    h_b, b_rows = h57.harvest_b(order_b)
    lm = h58.len_matched(h_b, seeds_ctrl, f"ho58|len|{beacon['randomness']}")
    sh = h58.short_sample(len(h_b), f"ho58|short|{beacon['randomness']}")
    allsh = h55.FAM["B"]["short"]()
    carried = {"BASE": [], "EMPTY": [], "CARRY": h_b, "CARRY_LEN": lm,
               "CARRY_SHORT": sh, "CARRY_ALLSHORT": allsh}
    if len(lm) != len(h_b):
        die(f"length-matched battery is smaller than H_B ({len(lm)} vs {len(h_b)}) - volume confound")
    print(f"H_B {len(h_b)}  len-matched {len(lm)}  short {len(sh)}  all-short {len(allsh)}",
          flush=True)

    jobs = [(reg, sid, a, streams[sid], carried[a])
            for reg in h58.REGIMES for sid in range(N_STREAMS) for a in h58.ARMS]
    with ProcessPoolExecutor(7) as ex:
        outs = list(ex.map(h58._job, jobs))
    wall = round(time.perf_counter() - t0, 2)

    rows = list(b_rows)
    for *_, r, _n in outs:
        rows += r

    stats, flags, verdict = h58.analyse(rows)

    # diagnostics (not hypotheses): realised length multiset and per-arm mean ops
    def lens(xs):
        c = {}
        for x in xs:
            c[len(x)] = c.get(len(x), 0) + 1
        return dict(sorted(c.items()))
    a_rows = [r for r in rows if r["family"] == "A" and r["regime"] == "THIN"]
    diag = {
        "carry_length_multiset": lens(h_b),
        "carry_len_length_multiset": lens(lm),
        "carry_short_length_multiset": lens(sh),
        "mean_ops_thin_by_arm": {
            a: round(sum(r["ops"] for r in a_rows if r["arm"] == a)
                     / max(1, sum(1 for r in a_rows if r["arm"] == a)), 2)
            for a in h58.ARMS},
        "h_b_size": len(h_b),
        "len_matched_size": len(lm),
    }
    res = {
        "schema": "cain42.rsi_ho58.length_falsification.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": h55.STATUS,
        "study_id": pre["study_id"],
        "prereg_sha256": pre_sha, "prereg_frozen_at": pre["frozen_at"],
        "rfc3161_verified": ts_ok, "rfc3161_tsa": "timestamp.sectigo.com/digicert (token file)",
        "execution_mode": "frozen-prereg runner (no re-freeze, no new beacon)",
        "runner_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
        "wall_seconds": wall,
        "carried_sizes": {k: len(v) for k, v in carried.items()},
        "diagnostics": diag,
        "stats": stats, "flags": flags, "verdict": verdict,
        "external_replications": 0, "raw_rows": rows,
    }
    (HERE / "RSI_HO58_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")

    print("\n=== RSI-HO-58 (frozen) === wall", wall, "H_B", len(h_b))
    for reg, s in stats.items():
        print(reg, "wrong", s["wrong"], "true", s["true"])
        print("   CARRY<EMPTY", s["carry_vs_empty"], " rel", round(s["rel_reduction"], 4))
        print("   CARRY<LEN  ", s["carry_vs_len"])
        print("   CARRY<SHORT", s["carry_vs_short"])
    print("flags", flags, "VERDICT", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
