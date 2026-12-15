#!/usr/bin/env python3
"""Verifier for RSI-BOUND-3. Independently recomputes the exact set cover and checks every
recorded field, flag, verdict and the Merkle root. Deterministic; no seeds."""
from __future__ import annotations

import hashlib
import itertools
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def merkle(hexes):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
              if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
    return lv[0].hex()


def main():
    pub = json.loads((HERE / "BOUND3_RESULTS.json").read_text())
    pre = json.loads((HERE / "BOUND3_PREREGISTRATION.json").read_text())
    ok = True

    def chk(c, m):
        nonlocal ok
        if not c:
            ok = False; print("FAIL:", m)

    chk(sha(HERE / "BOUND3_PREREGISTRATION.json") == pub["prereg_sha256"], "prereg hash")
    chk(pre["status_line"] == STATUS and pub["status_line"] == STATUS, "status")
    chk(pre["code_sha256"]["bound3_cover.py"] == sha(HERE / "bound3_cover.py"), "code hash")

    fams, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    nonempty = 0
    for i, s in enumerate(sets):
        if s:
            nonempty |= 1 << i
    masks = sorted({m & nonempty for m in pats if m and (m & nonempty)})
    checks = {}
    best = None
    for k in range(1, 5):
        found = None
        for comb in itertools.combinations(masks, k):
            u = 0
            for m in comb:
                u |= m
            if u == nonempty:
                found = comb; break
        checks[f"cover_{k}"] = found is not None
        if found is not None and best is None:
            best = found
    cover = [{"mask": bin(m), "hits": [fams[i].name for i in range(len(fams)) if (m >> i) & 1]}
             for m in (best or ())]
    mine = {"families": len(fams), "domain": len(dom),
            "nonempty_bits": bin(nonempty).count("1"), "patterns": len(pats),
            "masks": len(masks), "kappa": len(best) if best else None,
            "checks": checks, "cover": cover, "cover_union_full": bool(best)}
    for k, v in mine.items():
        chk(pub["result"][k] == v, f"result {k}")
    b2 = REPO / "CAIN42_RSI_BOUND2_STOP_COVER_2026-12-14" / "BOUND2_RESULTS.json"
    b2_head = None
    if b2.exists():
        d = json.loads(b2.read_text())
        b2_head = {k: d["per_family"]["HEAD_ONLY"]["STOP_B"][k] for k in
                   ("labels", "stop_rate", "false_rate", "solve")}
    H = {"H1": mine["kappa"] == 4,
         "H2": (not checks.get("cover_1", True) and not checks.get("cover_2", True)
                and not checks.get("cover_3", True)),
         "H3": bool(cover) and mine["cover_union_full"],
         "H4": bool(b2_head and b2_head["labels"] == 4.0 and b2_head["stop_rate"] == 0.0),
         "H5": mine["kappa"] == 4}
    verdict = ("NO_ERROR_CERTIFICATION_BOUND_ESTABLISHED"
               if H["H1"] and H["H2"] and H["H3"] and H["H4"] else "NOT_ESTABLISHED")
    chk(H == pub["flags"], f"flags {H} vs {pub['flags']}")
    chk(verdict == pub["verdict"], f"verdict {verdict} vs {pub['verdict']}")
    chk(b2_head == pub["bound2_head"], "bound2 head")

    mm = HERE / "MERKLE_MANIFEST.json"
    if mm.exists():
        man = json.loads(mm.read_text())
        chk(merkle([e["sha256"] for e in man["files"]]) == man["merkle_root"], "merkle root")
        for e in man["files"]:
            chk(sha(HERE / e["path"]) == e["sha256"], f"file hash {e['path']}")

    print("kappa", mine["kappa"], "checks", checks, "flags", H, "verdict", verdict)
    print("BOUND3 VERIFIED" if ok else "BOUND3 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
