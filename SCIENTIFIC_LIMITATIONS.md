# Scientific limitations

1. **Constructed domains.** Every benchmark (KSR-81R, Micro-IR, `bool` / `opt`, the bench-v1 tiers, the five "domains") was built by the same organization. No external benchmark result is part of any RSI verdict. E155 lists "external benchmarks BLOCKED".
2. **One team, one host, one model family.** All candidate code comes from `claude-haiku-5-5`. There has been no outside reviewer.
3. **Zero independent scientific replications.** One outside person, [Darla Brown](https://zenodo.org/records/25246277), published a signed report of rerunning the frozen KSR-81R engine (15 December 2026; run output not public yet). For the other studies: Reproduction kits exist (EXTERNAL_REPRO_KIT v1–v4, HO-33/34/35), but none has been run by an unaffiliated party.
4. **Closed substrates.** The post-LINEAGE-3 forensics (after the cutoff) found that bench-v1 has a closed candidate space: every target is already in the candidate sets, with 4,914 behaviourally distinct genomes on dev. Results on such substrates cannot show open-ended invention.
5. **Compute confounds.** HDA-1 needed 1.87× compute. LINEAGE-1's gain came with 2.66× ops. LINEAGE-1 bench's verdict is `C_COMPUTE`. Every claim here is reported with its compute ratio.
6. **Design vs discovery.** Several "inventions" are hand-specified templates with fitted parameters (INV-1, grade C). Several "learned" components lose to fixed designs (HO-59A, HO-59 static-short).
7. **Transfer is bounded.** The positive transfer results (five-domain, XFER-2, RGT-1, CROSS-INV-1) are within in-house DSL families. XFER-1, V8-GATE-K and HOE-1 failed.
8. **Preregistration timing.** Timestamps prove a rule existed before the confirmation run. They cannot rule out pilot tuning before preregistration, and several packages disclose pilots.
9. **Verdict extraction.** Audit statuses come from each package's own verdict string. 66 were assigned by hand ([data/status_overrides.json](data/status_overrides.json)). This audit did **not** re-run each experiment. It re-ran each package's *verifier* (see [RESEARCH_REGISTRY](RESEARCH_REGISTRY.md)).
10. **E124 and E153 rest on summaries.** Their primary rows or journals are not public.
11. **Private source.** The engine and governance descriptions rely on source the public cannot yet read ([SYSTEM_COMPONENTS](SYSTEM_COMPONENTS.md)).
12. **Package verifiers are mostly not standalone.** When the audit re-ran them on clean copies, only 90 of 198 passed. 93 need the private `cain` package or private engine source, 10 reported failed checks (listed in [RESEARCH_REGISTRY](RESEARCH_REGISTRY.md)), and 5 timed out. The repository-level verifier (`verifier/verify_showcase.py`) is standalone, but it checks integrity only.
