# Evidence preservation report (Phase 0)

Before anything was published, the research host's evidence was re-inventoried and compared with the 766-file baseline taken on 2026-12-14 at 19:43 UTC. Infrastructure paths and addresses are deliberately left out of this public summary.

## Baseline comparison (re-hashed 2026-12-15, 184 s, read-only, `O_NOATIME`)

| Outcome | Files | Explanation |
|---|---:|---|
| Identical (size + SHA-256) | **714** | Includes every research artifact in the baseline |
| Changed | 2 | Two live consensus databases of a running cluster node. Expected: they are live, not evidence snapshots |
| Missing | 50 | **44** files of a retired consensus-node data directory (not RSI research data) were deleted on 2026-12-15 at 02:14 UTC by a concurrent automated agent session, which overrode the immutable flag. **6** hourly billing and keystone backups are no longer present. They were not under the immutable lock, and their folders rotate hourly, so this is consistent with routine rotation (inferred, not proven) |
| Inaccessible | 0 | — |

Of the 44 deleted node files:
- **30 were restored**: 26 from an exact earlier archive and 4 side files reconstructed. They went into a new read-only, immutable folder, and their hashes match the baseline.
- **14 were not recoverable**: 3 consensus write-ahead/replay databases and 11 per-node HMAC key files. Older versions are preserved in September archives.

The incident is recorded internally with a full command timeline. **No RSI or AGI research artifact was lost.**

## Current inventory

| | Value |
|---|---|
| Files hashed | 10,404 |
| Bytes hashed | 34,247,574,057 |
| Roots | 31 (the 25 baseline roots + restored folder + research and publication work areas) |
| Hash errors | 1 (the deleted directory itself) |
| Files changed while hashing | 0 |

## Rules followed while building this release

- No evidence was deleted, overwritten, renamed or rewritten. No git history was rewritten, and no garbage collection was run.
- The vault was extracted with `git archive` from commit `f9acba37` into a new audit folder. The private repository was not modified.
- Every verifier was run on a **throwaway copy**.
- Free disk space stayed above 20 GB throughout (27 GB at the last check).
- This release is a new, additive repository. No existing repository was modified to build it.
