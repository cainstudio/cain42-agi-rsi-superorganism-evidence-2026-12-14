# HO-58 provenance — addendum from the session that wrote and froze the study

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

`PROVENANCE.md` was written by a concurrent agent that did not observe the originating run. Two of its
statements are inaccurate. This addendum corrects them; it does not change any result. It is not
part of the Merkle seal (it was added afterwards and is listed here so the correction is not silent).

1. **"04:11:23 … No execution." — inaccurate.** The originating session ran
   `phase_ho58_length_falsification.py run`, which froze the prereg at 04:11:23 and **executed the
   study in the same process**, writing `RSI_HO58_RESULTS.json` at 04:13:04 (sha256 `ae416620…`,
   wall 101.27 s, verdict `LENGTH_EXPLAINS`). That run was not abandoned; it was still packaging.
2. **"RUN_HO58_ALTERNATE_UNEXECUTED.py … was never executed." — inaccurate.** At ~04:15 the
   originating session observed, via the process table, `python3 …/RUN_HO58_FROZEN.py` running
   with forkserver worker processes (it is the file now named `_ALTERNATE_UNEXECUTED`). Whether it
   completed and which process wrote the 04:16:38 file cannot be decided from here.

**What does not change:** the originating run's results (backed up before any re-run) and the
current `RSI_HO58_RESULTS.json` were compared row by row: **4,704 / 4,704 rows identical** in
`accepted`, `true_ok` and `ops`; identical stats, flags and verdict. All executions of the frozen
design agree, so this is a same-host determinism check, not a discrepancy.

Separately, the HO-58/59 *interpretation* was later narrowed by HO-60B (short batteries overlapped
the scoring truth set) and LFS-1 (under a protected set the short-input benefit generalizes and the
harvest still shows no selection advantage). See those studies.
