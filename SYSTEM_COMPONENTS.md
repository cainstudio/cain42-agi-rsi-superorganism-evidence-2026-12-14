# System components: source references

Every path below exists in the private monorepo at commit `f9acba37bb5f8ad6bdbd8fcb94251810f01238f3` (2026-12-14T03:27:08Z). The git blob ids are listed so that a future source release can be matched byte-for-byte to these descriptions.

| Component | Path | Git blob | Role (quoted or paraphrased from the file's docstring) |
|---|---|---|---|
| Agent guard / ActionDecision | `cain_sdk/guard.py` | `0d127f928f` | One-line guard decorator. Fail-closed: "NO AUTHORIZATION -> NO EXECUTION". If the gateway is unreachable, the outcome is DENY unless `CAIN_ALLOW_OFFLINE_LOCAL=true` |
| MCP interceptor | `cain/mcp_proxy.py` | `1a5fc8a800` | `MCPTransparentInterceptor.evaluate_tool_call`: a JSON-RPC 2.0 proxy for stdio and HTTP/SSE MCP servers. Dangerous calls are blocked before they reach downstream |
| MCPGate guard stack | `cain/mcpgate_guard_stack.py` | `5b3d4cac65` | Restriction-only stages (for example the killswitch); "none can allow something another check refused" |
| Hosted commit gate | `cain/hosted_commit_gate.py` | `ef29327d91` | MCPGate decision + single-use commit boundary for hosted `/mcp call_service` |
| ClawX package | `clawx/__init__.py` | `7d7ba54cee` | Doctrine; no allow/deny logic of its own; actions go through `clawx.cain_boundary.propose_action` → `cain.guard` |
| ClawX approvals | `clawx/approvals.py`, `clawx/plan_approval.py`, `clawx/control_plane/approvals_bridge.py` | `009d26da09`, `ac03b7bf0c`, `77c37c5d65` | Human approval paths |
| Postcondition verification | `clawx/postcondition.py` | `d2c91a1944` | Re-reads external state; VERIFIED / FAILED / UNKNOWN; "UNKNOWN is never silently promoted to VERIFIED" |
| Governed mission runner | `cain/e124_open_world/mission.py` | `1fb410afce` | Hash-chained journal, signed checkpoints, refusal on corruption |
| Research engines & gates | `cain/` (676 entries), including `promotion_gate/`, `reproduction_gate/`, `governed_evolution/`, `shared_memory_rsi/`, `quorum_memory_rsi/`, `federated_memory_rsi/` | — | Not individually audited here. Each RSI package in `vault/` carries the engine code it ran |
| Public sites | `clawx-site/` (served at clawx.click); cainstudio.online; mcpgate.online | — | Evidence index, lab, product |

The monorepo contains 24,446 Python files. The cited files were read for this audit; **none of them was executed by it**.
