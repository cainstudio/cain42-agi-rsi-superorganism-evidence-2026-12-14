# Independent replication

**Independent external replications to date: 0.**

Everything in this repository was verified by CAIN-42 or by this audit, which ran on CAIN-42's own infrastructure. A replication counts as **independent** only when all of the following hold:
1. It is run by a person or organization unaffiliated with FIRME AI CORPORATION.
2. It runs on their own hardware, from a fresh download of a tagged release.
3. It re-executes the experiment, not just its verifier, under the package's preregistered decision rule.
4. It reports the outcome whether it agrees or not.

## How to replicate a vault study

```bash
# 1. get the release and the large raw rows
git clone --depth 1 --branch v1.0.0 https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14
cd cain42-agi-rsi-superorganism-evidence-2026-12-14
gh release download v1.0.0 -p 'cain42-vault-large-raw-rows-2026-12-14.tar.gz'   # or download it from the Releases page
python3 verifier/verify_showcase.py --large cain42-vault-large-raw-rows-2026-12-14.tar.gz
tar -xzf cain42-vault-large-raw-rows-2026-12-14.tar.gz -C vault/
# 2. pick a package, read its *_PREREGISTRATION.json (decision rule, seeds, thresholds)
cd vault/CAIN42_RSI_RESID7_BUDGET3_2026-12-14
# 3. run its offline verifier (recomputes statistics from the raw rows; ~half need private CAIN source, see RESEARCH_REGISTRY)
python3 verify_*offline*.py
# 4. re-run the experiment from the package's own engine code on NEW seeds you choose,
#    apply the frozen decision rule, and publish the result as a GitHub issue here.
```

Good first targets, because they make strong claims and their packages are complete:
- **RESID-7** (`ALL_GATES_PASS`, +3 tasks at 1.057× ops)
- **QUERY-2** (one-step identification)
- **RSI-SO-2** (in [cain42-meta-evolution-rsi-so2-so3](https://github.com/cainstudio/cain42-meta-evolution-rsi-so2-so3))
- **XFER-2** (prospective transfer)

A replication that *fails* is just as valuable, and it will be listed here.

| Study | Replicator | Date | Outcome |
|---|---|---|---|
| — | — | — | none yet |
