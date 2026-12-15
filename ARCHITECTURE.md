# Inside the CAIN-42 superorganism — architecture

> Every component description below cites the source file it comes from. The file paths refer to the CAIN-42 private monorepo snapshot `f9acba37` (2026-12-14T03:27:08Z), and the quoted docstrings are verbatim. That source is not part of this release (see [GOVERNANCE_AND_SECURITY.md](GOVERNANCE_AND_SECURITY.md#what-is-not-published)). The research packages in `vault/` *do* include their own experiment code.

## The doctrine as it appears in code

`clawx/__init__.py`:

```text
Doctrine (do not violate anywhere in this package):
    THE AGENT PROPOSES.
    CAIN DECIDES.
    MCPGATE ENFORCES.
    THE SYSTEM EXECUTES.
    EVIDENCE REMEMBERS.

CLAWX never implements its own allow/deny logic for a consequential agent action.
Every action a worker wants to take is submitted through `clawx.cain_boundary.propose_action`,
which calls the real `cain.guard` decision path already shipped in this repository. CLAWX
renders the result; it does not compute it.
```

## System map

```mermaid
flowchart LR
  subgraph AG["Autonomous agents"]
    A1["Research agents<br/>propose hypotheses, code, experiments"]
    A2["Model-assisted workforce (E154)<br/>literature, review, audit"]
  end
  subgraph CAIN["CAIN-42 research & decision engine"]
    C1["cain.guard / ActionDecision<br/>fail-closed decision"]
    C2["Research engines<br/>search · invention · meta-evolution"]
    C3["Promotion & reproduction gates<br/>preregistered decision rules"]
  end
  subgraph GATE["MCPGate + ClawX"]
    M1["MCPTransparentInterceptor<br/>cain/mcp_proxy.py"]
    M2["Guard stack (restriction-only)<br/>cain/mcpgate_guard_stack.py"]
    X1["ClawX approvals, plans, postconditions<br/>clawx/*.py"]
  end
  subgraph EV["Persistent evidence & memory"]
    E1["Hash-chained journals<br/>signed checkpoints"]
    E2["Sealed packages<br/>SHA-256 · Merkle · Ed25519 · RFC-3161"]
    E3["Governed memory<br/>provenance-tracked facts"]
  end
  A1 -- proposal --> C1
  A2 -- review / evidence audit --> C3
  C1 -- ALLOW / DENY / HOLD --> M1
  M1 --> M2 --> X1
  X1 -- executes · verifies postcondition --> E1
  C2 -- results --> C3 -- seal --> E2
  E2 -- inherited library / priors --> C2
  E3 -- recall --> A1
```

## The four layers

| Layer | What it does, according to its source | Where the evidence is |
|---|---|---|
| **Autonomous agents** | They propose. In E155, `claude-haiku-5-5` wrote 216 candidate replacements for a research procedure. Each request is logged in `development/api_ledger.jsonl` with its request id and cost. | [E155 trace](SUPERORGANISM_OPERATIONS.md) |
| **CAIN-42 decision & research engine** | `cain_sdk/guard.py`: "NO AUTHORIZATION -> NO EXECUTION (Fail-closed). UNKNOWN/ERROR never become ALLOW or TRUSTED. Every consequential action generates an immutable, signed ActionDecision." If the gateway is unreachable, the decision is `DENY` unless an operator sets `CAIN_ALLOW_OFFLINE_LOCAL=true`. The research engines, preregistered decision rules and promotion gates live under `cain/` (676 top-level entries). | `vault/*/` (each package has its own engine code and decision rule) |
| **MCPGate (enforcement)** | `cain/mcp_proxy.py`, the `MCPTransparentInterceptor`, is "a transparent JSON-RPC 2.0 proxy between autonomous AI agents and ANY downstream Model Context Protocol (MCP) server … Dangerous tool calls blocked BEFORE hitting downstream … Zero self-authoring". `cain/mcpgate_guard_stack.py`: "Each stage can only refuse or hold a call; none can allow something another check refused." `cain/hosted_commit_gate.py` adds a single-use commit boundary to the hosted `/mcp call_service` tool. | public product: mcpgate.online |
| **ClawX (distribution, approval & execution UX)** | It holds no decision logic of its own (see the doctrine above). It contains `clawx/approvals.py`, `clawx/plan_approval.py` and `clawx/control_plane/approvals_bridge.py` for human approval. `clawx/postcondition.py`: "A tool returning HTTP 200 is NOT proof that the desired business outcome occurred … UNKNOWN is never silently promoted to VERIFIED." The 245 Python modules in `clawx/`. | public site: clawx.click (also hosts the evidence index) |
| **Persistent evidence & memory** | `cain/e124_open_world/mission.py` provides an "append-only SHA-256 hash-chained journal (one record per cycle) · Ed25519-signed checkpoints … corruption is detected and the mission refuses to resume silently". Study packages carry `SHA256SUMS.txt`, `MERKLE_MANIFEST.json` with an Ed25519 `.sig`, and an RFC-3161 `.tsr` token on their preregistration. | `vault/`, [LONG_HORIZON_RESEARCH.md](LONG_HORIZON_RESEARCH.md) |

## CAIN Studio vs MCPGate vs ClawX

| | CAIN Studio | MCPGate | ClawX |
|---|---|---|---|
| Role | The hosted research lab and platform (cainstudio.online). It serves the live mission API `/e124/api/mission` and the lab pages. | The enforcement product: an MCP proxy that authorizes, holds or refuses agent tool calls before they reach a server. | The front end for distribution, onboarding, approvals and execution UX. It renders CAIN decisions, collects human approvals and verifies postconditions. It also hosts the public evidence index. |
| Decides? | No: it hosts the research engines that produce evidence | It enforces CAIN's decision and can only make it more restrictive | No: by doctrine it never computes allow/deny |
| Source (snapshot `f9acba37`) | `platform-gateway/` (deployment unit, inferred from its Dockerfile), `cain/` | `cain/mcp_proxy.py`, `cain/mcpgate_guard_stack.py`, `cain/hosted_commit_gate.py` | `clawx/` (245 .py), `clawx-site/` |

## How a research result flows

```mermaid
sequenceDiagram
  autonumber
  participant Ag as Agent (model)
  participant Eng as CAIN research engine
  participant Gate as Security review / sandbox
  participant Eval as Frozen evaluator
  participant Ev as Evidence (ledger, seal)
  Ag->>Eng: proposal + rationale (api_ledger.jsonl)
  Eng->>Gate: static review, compile, sandbox (repairs[])
  Gate-->>Eng: pass / "security review / compile errors"
  Eng->>Eval: stage 1 (n=4) → stage 2 (n=16) on dev problems
  Eval-->>Eng: discoveries, false promotions, ΔU
  Eng->>Eng: champion vs parent on 48 problems (preregistered rule)
  Eng->>Ev: decision (ACCEPTED / REJECTED_AT_SELECTION / NOT_SELECTED …)
  Ev-->>Ev: rows + manifest → Merkle root → OMEGA seal
```

Every arrow in this diagram matches a field in E155's sealed `development/candidates_public.jsonl` or `development_log.txt`. The [operations page](SUPERORGANISM_OPERATIONS.md) walks through one real record.

## Scale of the engineering (snapshot `f9acba37`)

| Measure | Value |
|---|---|
| Python files in the monorepo | 24,446 |
| Files under `cain/` | 6,337 (676 top-level entries) |
| `clawx/` Python modules | 245 |
| Sealed RSI study packages | 249 (in this release) |
| Public GitHub repositories (cainstudio) | 910 (audited README-by-README, see [PUBLIC_EVIDENCE_INDEX.md](PUBLIC_EVIDENCE_INDEX.md)) |

## What this architecture does *not* show

- None of the CAIN, MCPGate or ClawX code paths above was exercised by this audit. They are described from their source and docstrings. The operational evidence this repository verifies is the research evidence: packages, ledgers and seals.
- E155 is the one preregistered test of the colony / shared-memory / mechanism-exchange design. It recorded **0 mechanism exchanges**, and every colony-vs-single contrast was NOT_TESTABLE ([FRONTIER](FRONTIER_2026-12-14.md)).
