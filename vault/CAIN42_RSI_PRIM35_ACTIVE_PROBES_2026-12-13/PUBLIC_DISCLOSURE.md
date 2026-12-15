# RSI-PRIM-35 — Public Scientific Disclosure

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-35-ACTIVE-IDENTIFIABILITY-PROBES`
**Parent:** PRIM-34 pilot (`b16a189d5`)
**Prereg payload SHA-256:** `533034ceaab3b3241fbcadcd758be8887091f44532d768eccc2fca01d097591f`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**External replications:** `0`

**Verdict:** **`ACTIVE_IDENTIFIABILITY_PROBES_SUPPORTED`**

PRIM-33's adaptive controller improved regime reliability but accepted 7 hidden-wrong programs on the hold streams. PRIM-34 showed that post-hoc selection cannot fix them. PRIM-35 used **one active witness query** when two visible-consistent programs disagreed.

## Results

- **Hold (1,342 tasks):** hidden-wrong accepts `7 → 0`; solve `0.8677 → 0.8729`; false alarms unchanged at `0.2089`; ops essentially unchanged.
- **Witness resolution:** `108/108` witnessed pairs resolved (100%).
- **Query cost:** `108` labels (8.0% of tasks), versus `412` random labels in the passive control.
- **Passive control:** same one-query budget, random input; it removed **none** of the 7 false accepts.
- **New S5 order:** solve `0.8576` both; false alarms `0.3397` both; `18/18` witnessed pairs resolved.

## Why it works

The failure is **identifiability**, not selection. When two programs fit the visible sample, a witness where they disagree plus one label tells the system which one is correct. Random labels usually do not separate them.

## Bounds

Active label access is assumed. The witness search is bounded; 412 ambiguous pairs were found and only 108 had a witness within 300 random lists. The remaining 304 are not distinguished on the probe domain and are preserved as a named non-identifying set. Constructed algebraic streams, one host, one task grammar. External replication remains zero. This is not AGI, general RSI, or Level E.

## Next

RSI-PRIM-36: targeted witness search, query-only-when-it-matters under 25/50/100% label budgets, string-domain active probes, and a non-identifying register. A new preregistration and new held-out seeds are required.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
