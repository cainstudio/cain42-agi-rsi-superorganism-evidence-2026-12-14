# HO-58 execution provenance (post-seal correction)

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## Timeline of what actually happened

| time (UTC) | event |
|---|---|
| 04:11:23 | `phase_ho58_length_falsification.py` froze `RSI_HO58_PREREGISTRATION.json`; RFC-3161 token (`.tsq`/`.tsr`) obtained. No execution. |
| 04:13:31 | A second runner (`RUN_HO58_ALTERNATE_UNEXECUTED.py`, sha `8b7416dc…`) was written into this directory by another process/agent. **It was never executed.** It has no `fork` start-method workaround, and this host's default `forkserver` fails with `ConnectionResetError`, so if it had been launched it would have died before producing rows. No result file can be attributed to it. |
| 04:15–04:16 | The frozen design was executed by `RUN_HO58_EXECUTED.py` (sha `894d0cdc…`). It re-verified the code hashes and re-derived the seeded randomisation from the frozen beacon before running. Results written at 04:16:38 (sha `35bfab75…`), wall 131.92 s. |
| 04:20 | `verify_ho58_offline.py` independently recomputed every statistic from the raw rows: `HO58 VERIFIED`. |
| 04:21 | First seal (merkle root `4f7a8df1…`) accidentally included the unexecuted alternate runner and omitted the executed one. |
| now | Correction: alternate preserved under an explicit `_UNEXECUTED` name, executed runner added, this note added, package resealed. |

## What is and is not affected

* **The scientific result is unaffected.** `RSI_HO58_RESULTS.json` was produced by `RUN_HO58_EXECUTED.py`; its `execution` field says `frozen-prereg; prereg NOT rewritten; seeds re-derived and verified`. The offline verifier uses only the raw rows and the frozen prereg, not either runner.
* **The preregistration was never rewritten.** Its mtime is still 04:11:23; its sha256 still matches `prereg_sha256` in the results and the `code_hashes` in it still match the files on disk.
* **No result is claimed from the unexecuted alternate.** It is retained only so the correction is auditable rather than silent.
* Cryptographic sealing proves the bytes existed together at seal time. It does not prove scientific truth, and it does not by itself establish which process wrote which file; this note exists because the seal alone could not.

## Hashes at reseal

The current Merkle root and sealed-file count are recorded in `PUBLICATION_LOG.json`
(which is not itself sealed). The first seal's root is retained above as history.

```
RUN_HO58_EXECUTED.py              894d0cdc97251f387332e63ee0b9534b593618d827f9364a4ea69a8b91ac2202
RUN_HO58_ALTERNATE_UNEXECUTED.py  8b7416dc7f81f8498646a32bdf15b38e29f1831c1f39066972ca9b718c1523bd
RSI_HO58_RESULTS.json             35bfab75d231420d8f4b029ab78aac12e010c3048854a1618c382be9cb7e0176
```
