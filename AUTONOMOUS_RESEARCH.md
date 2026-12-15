# Autonomous research operations

## Who does what

| Activity | Done by | Evidence |
|---|---|---|
| Writes candidate research code | A model (`claude-haiku-5-5`), inside E153 / E155 | E155 `api_ledger.jsonl`: 293 ledger rows, $0.59 spend |
| Searches, fetches and cites literature; reviews directions; audits cited numbers | Model-assisted workforce (E154) | 23 requests, 29 searches, 20 sources verified; 0 PROCEED / 6 REVISE / 0 REJECT; 11/59 numbers flagged |
| Program search, primitive invention, meta-policy updates | CAIN research engines, deterministic. **Model calls: 0** in the RSI vault packages, as each package reports | `vault/*/` |
| Designing each study, writing its preregistration and freezing it | The research agent / operator session that authored the package. Several reports write in the first person ("my preregistered prediction") and include provenance addenda "from the session that wrote and froze the study" | e.g. [HO-58](vault/CAIN42_RSI_HO58_LENGTH_FALSIFICATION_2026-12-13/), [PGI-1](vault/CAIN42_RSI_PGI1_PRIOR_INDUCTION_2026-12-13/) |
| Approving consequential actions | Humans, via ClawX approvals; the gateway fails closed | `clawx/approvals.py`, `cain_sdk/guard.py` (see [ARCHITECTURE](ARCHITECTURE.md)) |

**Honest framing:** the *experiments* run autonomously and deterministically, under preregistered rules. The *research program* (choosing the next study, writing the preregistration) is carried out by an agent session working with the owner. That is model-assisted research. It is not evidence that the system sets its own research agenda unaided.

## Operations dashboard (real measurements)

| Measure | Value | Source |
|---|---:|---|
| Sealed RSI study packages, Dec 12–14 | 249 | vault |
| Studies per day | 88 / 103 / 58 | vault dates |
| Preregistered (preregistration file present) | 192 | vault |
| RFC-3161 timestamped | 188 | vault |
| Charged primitive applications (examples) | CRITIC-1: 52,183,546; ADEQ-1: 23,913,351; AUDIT-1: 18,119,804 | package reports |
| Dated public E/KSR bundles (to cutoff) | 447 | [data](data/public_eline_ksr_bundles.tsv) |
| Longest continuous governed run | 12.003 h (E124) | [FRONTIER](FRONTIER_2026-12-14.md) |
| Model-written candidates accepted (E155) | 0 of 216 | E155 |
| Independently verified results | **0** | — |

**Time is not achievement.** Of the 261 registry rows at the cutoff, 126 report supported or positive outcomes *on their own preregistered gates*. None of those outcomes has been independently verified.

The interactive version is the [dashboard](docs/index.html).
