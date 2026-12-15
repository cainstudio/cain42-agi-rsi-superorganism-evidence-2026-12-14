"""Execute RSI-HO-58 strictly against the already-frozen preregistration.

Does NOT rewrite the preregistration. Re-derives the prereg seeds from the frozen
beacon and asserts they match before running, so execution cannot silently use a
different randomisation than the one that was time-stamped.
"""
import hashlib
import json
import multiprocessing as mp
import pathlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor

# Host forkserver is broken (ConnectionResetError); fork is semantically
# equivalent here because every job is a pure function of its arguments.
mp.set_start_method("fork", force=True)

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.ho10_power import phase_ho55_fresh_transfer as h55
from cain.ho10_power import phase_ho57_headroom_carryover as h57
from cain.ho10_power import phase_ho58_length_falsification as h58

OUT = REPO / "CAIN42_RSI_HO58_LENGTH_FALSIFICATION_2026-12-13"
pp = OUT / "RSI_HO58_PREREGISTRATION.json"
pre = json.loads(pp.read_text())
pre_sha = hashlib.sha256(pp.read_bytes()).hexdigest()

# 1. code integrity vs frozen prereg
bad = [f for f, h in pre["code_hashes"].items()
       if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h]
assert not bad, f"code changed since freeze: {bad}"
print("code hashes: MATCH", flush=True)

# 2. seeds re-derive from the frozen beacon
bb = bytes.fromhex(pre["randomness_beacon"]["randomness"])


def draw(tag, base, n):
    s, i = [], 0
    while len(s) < n:
        v = int.from_bytes(hashlib.sha256(
            bb + f"|ho58|{tag}|".encode() + i.to_bytes(4, "big")).digest()[:4],
            "big") % 90000 + base
        if v not in s:
            s.append(v)
        i += 1
    return s


seeds_b = draw("B", 61000000, 16)
seeds_ctrl = draw("Bctrl", 62000000, 16)
seeds_a = draw("A", 63000000, 2 * h58.N_STREAMS)
assert seeds_b == pre["seeds"]["B"], "B seeds mismatch"
assert seeds_ctrl == pre["seeds"]["B_control"], "B_control seeds mismatch"
assert seeds_a == pre["seeds"]["A"], "A seeds mismatch"
print("seed derivation: MATCH", flush=True)

order_b = [(s, k) for s in seeds_b for k in range(6)]
streams = {sid: [(seeds_a[2 * sid + j // 6], j % 6) for j in range(h58.STREAM_LEN)]
           for sid in range(h58.N_STREAMS)}

t0 = time.perf_counter()
h_b, b_rows = h57.harvest_b(order_b)
lm = h58.len_matched(h_b, seeds_ctrl, f"ho58|len|{pre['randomness_beacon']['randomness']}")
sh = h58.short_sample(len(h_b), f"ho58|short|{pre['randomness_beacon']['randomness']}")
allsh = h55.FAM["B"]["short"]()
carried = {"BASE": [], "EMPTY": [], "CARRY": h_b, "CARRY_LEN": lm,
           "CARRY_SHORT": sh, "CARRY_ALLSHORT": allsh}
print("H_B", len(h_b), "len-matched", len(lm), "short", len(sh), "allshort", len(allsh), flush=True)

jobs = [(reg, sid, a, streams[sid], carried[a])
        for reg in h58.REGIMES for sid in range(h58.N_STREAMS) for a in h58.ARMS]
with ProcessPoolExecutor(7) as ex:
    outs = list(ex.map(h58._job, jobs))
wall = round(time.perf_counter() - t0, 2)

rows = list(b_rows)
for _reg, _sid, _a, r, _own in outs:
    rows += r
stats, flags, verdict = h58.analyse(rows)

res = {"schema": "cain42.rsi_ho58.length_falsification.results.v1",
       "organization": "FIRME AI CORPORATION", "status_line": h58.STATUS,
       "study_id": pre["study_id"], "prereg_sha256": pre_sha,
       "execution": "frozen-prereg; prereg NOT rewritten; seeds re-derived and verified",
       "rfc3161_verified": pre.get("rfc3161_verified"),
       "wall_seconds": wall,
       "carried": {k: v for k, v in carried.items() if k != "CARRY_ALLSHORT"},
       "carried_sizes": {k: len(v) for k, v in carried.items()},
       "h_b_lengths": {str(n): sum(1 for x in h_b if len(x) == n) for n in sorted({len(x) for x in h_b})},
       "stats": stats, "flags": flags, "verdict": verdict,
       "external_replications": 0, "raw_rows": rows}
(OUT / "RSI_HO58_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")

print("\n=== RSI-HO-58 === wall", wall)
for reg, s in stats.items():
    print(reg, json.dumps(s))
print("h_b lengths", res["h_b_lengths"])
print("flags", flags, "VERDICT", verdict)
