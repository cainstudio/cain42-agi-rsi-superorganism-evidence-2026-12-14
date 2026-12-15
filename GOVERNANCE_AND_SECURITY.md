# Governance and security

## Governance as implemented

- **Fail-closed authorization** (`cain_sdk/guard.py`): if the gateway errors or is unreachable, the outcome is DENY. UNKNOWN never becomes ALLOW.
- **Restriction-only enforcement** (`cain/mcpgate_guard_stack.py`): each MCPGate stage can only refuse or hold a call.
- **No self-authorization.** The RSI-SO-2 security report records "Default-deny GovernanceGate, 0 self-authorizations, 8/8 frozen HDA-1 hashes intact, immutable IndependentEvaluator, 8/8 tamper detection". The audit re-ran its verifier: **17/17 PASS**.
- **Security review of model-written code** (E155): 28 candidates were stopped at security review or compile errors and 21 at sandbox runtime errors, then sent back for repair.
- **Owner rules recorded in the evidence:**
  - an unsealed result is not a claim (2026-11-23);
  - procedure source of the E-line is not published;
  - the public name reverts if the superorganism test fails.

## Cryptographic evidence chain

| Layer | Proves | Does not prove |
|---|---|---|
| SHA-256 manifests (`SHA256SUMS.txt`, this repo's `MANIFEST.sha256`) | The bytes are unchanged since the manifest was written | That the result is correct |
| Merkle root + Ed25519 signature (`MERKLE_MANIFEST.json.sig`) | The signing key holder approved this exact set of files | Who designed the experiment, or whether it is valid |
| RFC-3161 timestamp (`*.tsr`, Sectigo / public TSA) | The preregistration existed by that time | That no pilot runs came before it |
| OMEGA seal | CAIN-42 re-ran the bundle verifier and its IP guard when sealing | Scientific truth, or third-party audit |

## What is not published

- **Private keys.** None are in this release. The audit scanned all 3,704 vault files for `PRIVATE KEY` blocks, cloud and API token patterns, private-range IP addresses and email addresses: **0 hits**. Only `SIGNING_PUBLIC_KEY.pem` files are included.
- **The private monorepo source.** It is outside the research packages. Components are described by path, docstring and git blob id ([SYSTEM_COMPONENTS](SYSTEM_COMPONENTS.md)).
- **E-line procedure source** (owner directive). E155 candidate code is identified by hash only.
- **The E124 journal and checkpoints.** They are not available on the published side ([LONG_HORIZON_RESEARCH](LONG_HORIZON_RESEARCH.md)).
- **Infrastructure addresses, host names and operational incident details.**
- **Three `__pycache__/*.pyc` files** (build by-products).

## Reporting a problem

If you find an error, a secret, or a claim the evidence does not support, open an issue on this repository. Corrections are made as new commits and new releases. Published history is never rewritten.
