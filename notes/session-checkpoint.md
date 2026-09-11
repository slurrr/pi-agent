# Current Goal
Plan and spec: “single machine, single local model, multi-agent” where a main orchestrator delegates to peer agent profiles (same model, fresh context per peer) and peers can share tool/task load.

# Current State
- Ran `checkpoint` and created/updated this file.
- Read `AGENTS.md` and `README.md`.
- Repo entrypoints (from README): `./scripts/dev.sh`, `uv run python -m pi_agent.main`, typecheck via `pyright`.
- Docs structure exists: `docs/specs/`, `docs/decisions/`, `docs/reference/`.
- Read `vision.md` describing “single-model peer architecture”: peers as system-prompt + toolset; delegation spins a sub-session using the same already-loaded model (context isolation vs model swapping).
- Captured v1 decisions from user: vLLM on port `8002` serving `omnicoder-9b`; peers directly call tools; tool safety enforced by config; v1 sequential; base on pi-mono; peers: `coder`, `researcher`, `reviewer`; Telegram IO for Coordinator.
- ADR approved and renamed to `docs/decisions/0001-single-model-multi-peer.md`.
- Spec updated in `docs/specs/0001-v1-single-model-multi-peer.md` (vLLM OpenAI Chat Completions tool-calling confirmed; Telegram single-user policy; pi-mono research notes).
- Captured additional decisions (2026-04-03 America/Denver): config lives at repo root with globals + nested agents; prompts are folder-based under `peers/` (not in config); `.pi/SYSTEM.md` is shared base prompt; Telegram gateway should be mom-like host.
- Captured memory direction: persistent sessions + active recall required; evaluating Hindsight (`vectorize-io/hindsight`) as a plug-and-play long-term memory subsystem.
- Captured updated memory direction: persistent sessions for Coordinator+peers plus Hindsight with full-transcript retention (stable `document_id`) and background consolidation/observations; v2 aims for rolling window + memory to reduce compaction reliance.
- Added decision: create a dedicated `memory` peer for memory ops (missions/templates/reflect/debug), while core retain/recall remains deterministic host behavior.
- Locked memory defaults: enable observations by default; retain full transcripts (“retain it all”) using stable `document_id` updates per session.
- Locked memory `document_id` strategy: retain one transcript document per agent session (Coordinator + peers) and tag with `project:*`, `agent:*`, `session:*`; configure `observation_scopes` to build durable observations at project/agent scopes (not session by default).

# Decisions
- Work as a planning/analysis partner first; don’t implement until plan is approved (per `AGENTS.md`).
- This session: analysis + specs + helper scripts only; do not modify application source code in `src/` (and avoid touching `tests/` unless explicitly requested).
- Use `vision.md` as the target architecture; produce an implementable plan with explicit open questions (model server choice, tool-calling support, concurrency).
- ADR: Single-model multi-peer architecture (pi-mono based), vLLM `:8002`, config-gated tools, `peers/` prompt profiles, Coordinator-only UI with Telegram gateway (v1).

# Open Problems
- Refine `pi-agent.json` schema: global defaults + nested agents, tool permissions, sampling params, skills.
- Decide prompt composition rules for `peers/` (shared + per-peer parts; ordering; traceability).
- Decide where config lives (repo root `pi-agent.json` vs under `.pi/`), and how it coexists with pi’s own settings.
- Telegram gateway details (single user): how session persistence/logging should work, and how to handle long tool output safely.
- Decide implementation form: pi extension vs standalone Node app using `createAgentSession` (or both).
- Decide peer persistence + memory approach (stateless peers vs per-peer persistent sessions vs hybrid memory files).
- Decide memory solution + integration approach (Hindsight bank/tag strategy, retain/recall/reflect policy, LLM backend for Hindsight).
- Lock memory policy specifics: full-transcript retention (stable `document_id`) vs per-turn packet vs hybrid; whether to enable observations by default; background scheduling model.
- Decide `document_id` scheme (Coordinator-only vs per-agent sessions) and tagging conventions.

# Resume Instructions
1. Ask the user for the specific objective + constraints + “done” definition.
2. Once clarified, inspect relevant docs under `docs/specs/` and `docs/decisions/`, plus any runtime logs/output they provide.
3. Use targeted commands (e.g. `rg`, `uv run ...`) and small helper scripts (prefer `notes/`) to support analysis.
4. Use `docs/decisions/0001-single-model-multi-peer.md` + `docs/specs/0001-v1-single-model-multi-peer.md` as the baseline; resolve remaining unknowns, then move to implementation in a separate session/turn.
