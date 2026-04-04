# Spec: V1 Single-Model Multi-Peer Agent (pi-mono based)

## Problem
We want an “openclaw-like” experience (one ultra-capable agent) without the bloat and deadweight of adopting or trimming an
existing large system. The target is a **single local model** that can behave like multiple specialized agents (“peers”)
to share tool load and task focus, while the user interacts only with a single main Coordinator.

## Scope
V1 includes:
- A Coordinator agent (the only agent the user talks to).
- Three specialist peers: `coder`, `researcher`, `reviewer`.
- Single model served by vLLM on `http://localhost:8002` (initial: `omnicoder-9b`).
- A config file (`pi-agent.json`) defining:
  - agent tree (Coordinator + peers)
  - tool permissions / allowlists
  - sampling parameters (per agent)
  - skills / prompt inputs (per agent)
- Peer definitions stored under `peers/`.
- Prompt composition from multiple markdown files (shared + per-peer).
- Tool-calling peers (peers can directly call tools).
- Local PI TUI as a primary interface and a Telegram gateway as an additional IO channel (Telegram only for remote v1).
- Basic logging/tracing (JSONL) with bounded retention.

Out of scope / deferred:
- Web search / browsing tools (explicitly disabled for v1).
- Aggressive parallelism (parallel peer sessions and parallel tool calls): v1 is sequential.
- Long-term memory system (vector search, embeddings, etc.). Keep a placeholder in the design and decide later.
- “Openclaw completeness” (plugins, workflows, fancy agent marketplace, etc.).

## Requirements
### Multi-peer behavior (single model)
- The system uses one model endpoint (vLLM) and achieves multi-agent behavior via peer profiles + fresh sub-sessions.
- Coordinator delegates work to peers and receives concise results back (summary + artifacts + next actions).
- Peer sessions are context-isolated: only include the minimum task context and relevant artifacts, not full chat history.

### Tools and safety
- Peers can call tools directly (function/tool calling).
- Tool safety is enforced by config (`pi-agent.json`) at execution time.
- Default v1 stance is conservative:
  - no web search
  - limited file write/edit
  - limited shell execution (tight allowlist + timeouts)
  - expand permissions iteratively as trust increases

### Prompt composition
We need predictable prompt assembly from multiple markdown sources:
- A shared “high-level” prompt component used across agents.
- The Coordinator includes additional components (e.g., identity, user interaction style, tool usage guidelines).
- Specialists can be “boring task rabbits” with minimal instruction (e.g., shared AGENTS/task rules + role-specific brief).
- For debugging and auditability, we can reconstruct “what prompt did agent X run for call Y”.

### Interfaces
- Local interface: PI TUI for interacting with the Coordinator.
- Remote interface (v1): Telegram messaging with the Coordinator (bot-based).

### Logging & artifacts
- Write a per-session JSONL trace capturing:
  - user messages (redacted as needed)
  - coordinator/peer messages (or hashes + references if too large)
  - tool calls + results
  - prompt build metadata (which files/parts were used)
- Bounded retention: size cap and/or rolling file handler (avoid retaining everything forever).
- Artifact store: a small, queryable list of “results worth reusing” (tool output summaries, file paths, extracted facts).

## Constraints
- Must be based on pi-mono as the foundation; keep custom glue thin.
- Model endpoint is vLLM on port `8002` and should be configurable for future endpoints.
- V1: sequential orchestration.
- Keep the system prompt compact and composable (avoid “blob prompts”).

## Acceptance Criteria
- Running locally with vLLM at `http://localhost:8002`, the Coordinator can:
  - accept a user request via PI TUI and via Telegram
  - delegate to `coder`, `researcher`, and `reviewer` peers
  - receive peer results and present a unified answer to the user
- A peer can call at least one tool successfully, and the tool runner enforces config permissions.
- The system can show (or log) which prompt parts were used for each peer call.
- JSONL trace is produced per session and does not grow without bound.
- Web search tools are not available/enabled in v1.

## Open Questions
- vLLM API compatibility: are we using OpenAI-compatible `chat.completions` endpoints + tool calling? Any required
  adapters in pi-mono?
- Telegram details:
  - single-user vs multi-user support in v1?
  - how to map chat IDs to sessions?
  - required admin/allowlist behavior for safety?
- Prompt composition format:
  - do we store an explicit ordered list of prompt parts per peer in `pi-agent.json`, or infer it from folder structure?
  - do we support “include” directives inside markdown?
- Tool permission model:
  - global registry + per-peer allowlist vs “peer owns a tool subset”
  - how to handle dangerous tool categories (exec, file writes, git)?
- Artifact store format: JSONL, sqlite, plain files? (Prefer simplest that meets debugging needs.)

## Plan (First Draft)
1. **Inventory pi-mono building blocks**
   - Identify which pi-mono packages provide: AgentSession/session mgmt, tool calling, tool registry, PI TUI, skills,
     logging hooks, and any existing Telegram IO.
   - Document what we will reuse vs what we must implement as thin glue.

2. **Define config shape (`pi-agent.json`)**
   - Coordinator + peers (coder/researcher/reviewer) definition.
   - Per-agent: prompt parts list, tool permissions, sampling params, enabled skills.
   - Decide defaults for v1 safety (no web, constrained exec/write).

3. **Define peer prompt layout (`peers/`)**
   - Create a shared prompt parts folder (shared instruction).
   - Create per-peer prompt parts (role brief, tool usage norms).
   - Implement deterministic prompt assembly rules (order, precedence, and trace metadata).

4. **Coordinator orchestration loop**
   - Coordinator receives user messages, decides when to delegate, and spawns peer sub-sessions (same model endpoint).
   - Coordinator manages peer lifecycle and merges peer outputs into a user-facing response.

5. **Tool execution pipeline (config-gated)**
   - Central tool registry.
   - Tool calls are attributed to the active agent (Coordinator or specific peer).
   - Enforce allowlist + limits at tool execution time (timeouts, path allowlists, command allowlists).

6. **Interfaces**
   - Hook into PI TUI (local).
   - Implement Telegram gateway for the Coordinator (v1):
     - message -> session routing
     - send responses and status updates (e.g., “delegating to reviewer…”)

7. **Logging + bounded retention**
   - Per-session JSONL trace, plus rotation/size cap.
   - Include prompt build metadata and tool call records.

8. **Smoke test scenarios**
   - Coordinator-only conversation.
   - Delegate to each peer and get back structured summary.
   - Peer calls a permitted tool; a forbidden tool is denied by config.
   - Telegram round-trip works end-to-end.
