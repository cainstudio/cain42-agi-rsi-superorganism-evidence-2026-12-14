# Corrections and clarifications, 2026-12-15

Found by recomputing from the published raw rows. Original files are unchanged.

1. **EXTBENCH-RSI-1, H2 is labelled SUPPORTED; the data do not establish it.** First-level arm minus ungoverned random search: +0.0062, 95% interval [−0.0025, 0.016] over 18 runs. With the dataset as the unit (n = 6), p = 0.15. The label came from a rule on means, not from a test. The second-level arm against random search is +0.0119 [0.0013, 0.0245] over runs, and p = 0.11 over datasets.
2. **RSI-SO-2, unseen domain.** On the `dynamic` domain the full system's advantage over the first-order twin is +0.0167 [−0.029, 0.063], and over compute-matched search +0.0125 [−0.033, 0.058]. Second-order transfer to that unseen domain is not established. The pooled five-domain result is unaffected.
3. **RSI-SO-2 names two different studies** in two repositories, timestamped 2026-12-12T00:38:14Z and 04:52:02Z. Cite the repository with the ID.
4. **RSI-SO-2 against the human design** (+0.1125) used 2.38 times the human design's operations. It is not a win at equal compute.
5. **`cain42-hda1-stream-v2-rsi-evidence` verifies 15 of 16 checks** because `artifacts/hda/HDA1_PREREGISTRATION.json` and `.tsr` are not in that repository. The copies in `cain-42-meta-evolution-2026-12-12/artifacts_hda/` verify (timestamp 2026-12-11T20:57:43Z). The gap is packaging, not the timestamp.
6. **Many preregistrations, no programme-wide correction.** We hold 303 distinct preregistration timestamps from 2026-12-11 to 2026-12-14; the median gap is 1.8 minutes. Each study corrects within itself. Nothing corrects across the programme, so isolated positive results, especially those with lower bounds near zero, should be read with that in mind.
7. **"Compounding".** Growth from an empty library over generations (for example +0.836 from generation 1 to 6 in HO-7's six-generation study) shows library accumulation. It does not show that the improver gets better at improving. That remains not established.
8. **RSI-SO-4 and SO-4 FINAL** measure the benefit of switching on primitive families that were already written in source (`ext3.py`: WINDOW_SPAN, LATCH_TRANSITIONS, WINDOW_KTH) after repeated failures. The gains reproduce. They are not evidence that the system invented those families or that its improver improved itself.
