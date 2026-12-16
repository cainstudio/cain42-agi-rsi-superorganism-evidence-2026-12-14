# Start here: replicate or refute LINEAGE-3

**Nobody outside has repeated LINEAGE-3 yet.** One honest run by someone unaffiliated with us would be the first for this study, whether or not it agrees. [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) and [Darla Brown](https://zenodo.org/records/25246277) have checked other parts of CAIN-42.

**The claim:** letting a system inherit its search strategy did **not** help. The difference was +0.0011, 95% interval −0.0076 to +0.0095, over 48 replicates. Verdict `NO_EFFECT`.

We chose this study because it is complete, public, short, and a null result. You are not being asked to endorse a success.

**You need:** Python 3.12 or newer, git, and about 10 minutes. No packages, account or network after cloning.

```bash
git clone https://github.com/cainstudio/cain42-rsi-lineage3-2026-12-15 && cd cain42-rsi-lineage3-2026-12-15
git checkout 4e82a5340ae424b323b364965bf6492fae875d19
sha256sum -c --quiet MANIFEST.sha256 && echo "files intact"
cp -r . ../l3run
(cd CAIN42_RSI_LINEAGE3_2026-12-15 && python3 -I verify_lineage3_offline.py)
cd ../l3run/CAIN42_RSI_LINEAGE3_2026-12-15 && python3 -I run_lineage3.py
git diff LINEAGE3_RESULTS.json
```

On our 2-vCPU server each of the two Python steps took about 2.5 minutes. The only differences should be run times and timestamps.

## What each step would show

| You did | It counts as |
|---|---|
| Ran the verifier | Artifact and statistics check |
| Ran `run_lineage3.py` and compared | Live reproduction of our code |
| Wrote your own version, or used new seeds | Independent replication; the most useful |

## Where to attack it

- Arms that do not inherit start from a human-written strategy, which gives them a head start of about 0.067.
- The transfer endpoint is always 1.000, so it cannot detect anything.
- The search space has only 4,914 distinct genomes.

These are described in our [forensic review](https://github.com/cainstudio/cain42-rsi-post-lineage3-forensics-2026-12-15). Finding another is a valuable result.

## Reporting

[Open an issue](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/issues/new) with the commit, your machine and Python version, the output, anything you changed, and whether it matched. Please also state any payment, employment, family or other tie to FIRME AI CORPORATION. "Could not run it" and "did not match" are published the same way as a match.
