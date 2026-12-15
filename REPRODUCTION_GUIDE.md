# Reproduction and verification guide

Requirements: Python ≥ 3.10. The repository verifier uses the standard library only. Package verifiers may need `cryptography` (Ed25519) and, for a few, `numpy` / `sympy`. Without those, a package verifier reports an error rather than a pass.

## 1. Integrity of this repository

```bash
python3 verifier/verify_showcase.py
```

This checks:
- every file against `MANIFEST.sha256`, with no file missing and no unlisted file;
- the registry's internal consistency (allowed status vocabulary, unique ids, the cutoff flags, external replications = 0 on every row);
- that the counts quoted in `README.md` equal the counts in the registry;
- that every relative link in every markdown file resolves;
- that the status line appears in `README.md` and `STATUS.md`.

## 2. The large raw rows

```bash
python3 verifier/verify_showcase.py --large cain42-vault-large-raw-rows-2026-12-14.tar.gz
```

This streams the release tarball and checks each of the 115 files against `vault/LARGE_FILES.tsv`. To unpack them into place:

```bash
tar -xzf cain42-vault-large-raw-rows-2026-12-14.tar.gz -C vault/
```

## 3. Tamper test

```bash
python3 verifier/tamper_test.py
```

This copies the repository to a temporary directory and runs the verifier against four tampered copies: a modified registry row, a modified report, a deleted file and an added file. It confirms that each one **fails**.

## 4. A single study

```bash
cd vault/<PACKAGE>
sha256sum -c SHA256SUMS.txt                          # file integrity (needs the large rows unpacked first, if any)
openssl ts -reply -in *_PREREGISTRATION.tsr -text    # timestamp of the frozen preregistration
python3 verify_*offline*.py  [optional: .]           # the package's own verifier
```

The audit's own run of every package verifier is recorded in [data/package_verifier_results.json](data/package_verifier_results.json).

## Scope of each verifier

| Verifier | Checks | Does not check |
|---|---|---|
| `verify_showcase.py` | Bytes, registry consistency, README numbers, links, status line | Any experiment's correctness |
| `tamper_test.py` | That `verify_showcase.py` detects tampering | — |
| Package `verify_*_offline.py` | The package's hashes, Merkle root and signature; most also recompute the headline statistics from raw rows and check the verdict against the frozen rule | Re-running the experiment; whether the benchmark is meaningful |
| E-line `verify_all.py --full` | OMEGA seal signature, Merkle root, content ledger; runs the bundle verifier in a temporary copy | As above |
