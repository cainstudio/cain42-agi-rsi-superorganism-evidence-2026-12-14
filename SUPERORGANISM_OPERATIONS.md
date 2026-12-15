# Inside the CAIN-42 superorganism: one real research cycle, end to end

This page follows **one real candidate** through the sealed E155 study (OMEGA-000000099, verifier PASS). Every value comes from three files in the sealed bundle, copied unchanged into [data/traces/e155/](data/traces/e155/):

| File | SHA-256 |
|---|---|
| `candidates_public.jsonl` | `de01121eff4d788dab190782aa1e93b846b19cb0319d247c2145b224cda721fa` |
| `api_ledger.jsonl` | `6d6ec5f48d02ed9f1ee8e2e04f919370dd3182736ca605f171a7eaaa85bd9e60` |
| `development_log.txt` | `d3722210a6584f9519b3c376a45269d6142344b7bccfc900ecf440e488ca7be4` |

This is a historical record, not a demonstration. The candidate's source code is not published (`source_published: false`, an owner directive). Its hashes are.

## 1. The agent proposes

`api_ledger.jsonl`, the model call that wrote candidate 3 of arm `Cb1` in generation 1:

```json
{"arm": "Cb1", "generation": 1, "i": 3, "kind": "propose", "model": "claude-haiku-5-5",
 "request_id": "msg_011ChLWzEaB5U7nyz6MBwtcb", "status": "OK", "ts": "2026-11-23T20:49:00Z",
 "usage": {"input": 2227, "output": 1926, "cache_write": 1027, "cost_usd_estimate": 0.001314}}
```

The agent read its parent's diagnostics and stated its rationale (`candidates_public.jsonl`, truncated at source):

> "Parent diagnostics show 9 submissions with 2 false promotions and only 3 discoveries, and most of the candidate pool dies in screening. Candidate generation is the focus. This change splits the random-jitter proposals across two scales, a coarse sigma and a fine sigma/2, and requires each jittered proposal to be at…"

It also predicted its own chance of success: `predicted_success_probability: 0.3`.

## 2. CAIN checks it: static and behavioural classification, security review, sandbox

```json
"parent_id": "G0", "parent_sha256": "2228176b…8371b",
"child_sha256": "78668067c653e2ccee8e0397e05dc974b90db73857e1ce72b08c3aa01abec7df",
"diff_lines": 10, "functions_changed": ["research"], "static_class": "CODE_CHANGE",
"behaviour_class": "ALGORITHM_CHANGE",
"repairs": [{"attempt": 0, "error_kind": "", "failed": false}]
```

This candidate passed security review and compilation on its first attempt. Across the study, 28 candidates were first stopped at "security review / compile errors" and 21 at sandbox runtime errors. They were sent back for repair; they were **not** waved through. This is the **NO AUTHORIZATION → NO EXECUTION** boundary for model-written code.

## 3. The system executes: two-stage evaluation on development problems

```json
"stage1": {"n": 4,  "research_used": 4288,  "discoveries": 0, "false_promotions": 1, "mean_U": 0.00707,
           "parent_mean_U": 0.00243, "outcomes": {"SUBMITTED": 4}},
"stage2": {"n": 16, "research_used": 17152, "discoveries": 3, "false_promotions": 3, "mean_U": 0.019501,
           "outcomes": {"SUBMITTED": 11, "CONFIRMATION_REJECTED": 5}}
```

On the development screen it looked better than its parent: U 0.0195 against 0.0024, with 3 discoveries. It became the arm's **champion**.

## 4. CAIN decides: the preregistered selection rule

The champion is compared with its parent on 48 problems at **identical research budgets** (51,456 each):

```json
"selection": {"n": 48, "rate_a": 0.125, "rate_b": 0.125, "mean_dU": -0.000863, "sd_dU": 0.017573,
              "t": -0.3402, "p_dense": 0.6324, "fp_a": 10, "fp_b": 9, "research_a": 51456, "research_b": 51456},
"promotion_decision": "REJECTED_AT_SELECTION"
```

`development_log.txt`, line 2:

```
[g1 Cb1] 6 candidates {'NON_BEHAVIOURAL': 1, 'ALGORITHM_CHANGE': 5}; champion Cb1_g1_c03_78668067c6 (independent) dU=-0.000863 p=0.6323997741367732 -> REJECTED; spend $0.0139
```

The development gain **did not survive** the matched comparison: identical solve rate (0.125 vs 0.125), and ΔU slightly negative. The rule rejected it.

## 5. Evidence remembers

- The rejection is kept. It is not deleted or rerun. The next generation (log line 15) starts again from `parent G0`.
- The shared colony memory recorded the outcome (M1: 72 colony entries; "each proposal read at most the last 32 entries of its own store").
- The rows, ledger and log were hashed into the Merkle root `c5fee9a6…d045ed515` and sealed as **OMEGA-000000099** at 2026-11-24T01:14:53Z. Anyone can recheck the seal with `verify_all.py --full`.

## 6. How a later cycle uses it, and what E155 shows about that

In E155, **no** candidate was ever accepted, so **no** discovery entered a successor and the inheritance path was never exercised:
- `parent_id = G0` for all 216 candidates,
- `exchanged_from = null` for all 216,
- `uses_library = false` for all 216.

To see the inheritance path actually used, look at RSI-SO-2. There the FULL arm carries inherited library and policy state across 6 generations, and the NO_INHERITANCE ablation is **−0.160** on final solve ([RSI_RESEARCH.md](RSI_RESEARCH.md)). That trace is in the 240 raw rows of `RSI_SO2_RESULTS.json` (field `final_policy_version`, mean 1.54 policy versions per seed).

## The same cycle at scale

![funnel](figures/e155_funnel.svg)

- **Time operating:** E155 development ran on 2026-11-23, with model spend of $0.59 in total.
- **Cycles:** 7 arms × 3 generations = 21 decisions, with 6–24 candidates each.
- **Unique experiments:** 216 candidates.
- **Discoveries in development screens:** non-zero (for example the 3 above).
- **Accepted inventions:** **0**.
- **Independently verified:** 0.

Activity is not achievement: this page shows the machinery working *correctly*, including rejecting its own development "wins" when they failed the matched comparison.
