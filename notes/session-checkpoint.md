# Current Goal
Plan and spec: “single machine, single local model, multi-agent” where a main orchestrator delegates to peer agent profiles (same model, fresh context per peer) and peers can share tool/task load.

# Current State
- Ran `checkpoint` and created/updated this file.
- Read `AGENTS.md` and `README.md`.
- Repo entrypoints (from README): `./scripts/dev.sh`, `uv run python -m pi_agent.main`, typecheck via `pyright`.
- Docs structure exists: `docs/specs/`, `docs/decisions/`, `docs/reference/`.
- Read `vision.md` describing “single-model peer architecture”: peers as system-prompt + toolset; delegation spins a sub-session using the same already-loaded model (context isolation vs model swapping).
- Captured v1 decisions from user: vLLM on port `8002` serving `omnicoder-9b`; peers directly call tools; tool safety enforced by config; v1 sequential; base on pi-mono; peers: `coder`, `researcher`, `reviewer`; Telegram IO for Coordinator.
- Wrote ADR draft in `docs/decisions/0001-template.md` and v1 spec+plan draft in `docs/specs/0001-v1-single-model-multi-peer.md`.

# Decisions
- Work as a planning/analysis partner first; don’t implement until plan is approved (per `AGENTS.md`).
- This session: analysis + specs + helper scripts only; do not modify application source code in `src/` (and avoid touching `tests/` unless explicitly requested).
- Use `vision.md` as the target architecture; produce an implementable plan with explicit open questions (model server choice, tool-calling support, concurrency).
- ADR: Single-model multi-peer architecture (pi-mono based), vLLM `:8002`, config-gated tools, `peers/` prompt profiles, Coordinator-only UI with Telegram gateway (v1).

# Open Problems
- Which local model server / API surface is the target (Ollama OpenAI-compatible, llama.cpp server, vLLM, etc.)?
- Do peer agents need to *directly* call tools (function calling), or can they return plans and let the orchestrator run tools?
- Expected concurrency: sequential peer calls (low VRAM) vs any parallelism (riskier).
- Artifact preference: plan in-chat only vs also write a spec in `docs/specs/` + ADR in `docs/decisions/`.
- Refine `pi-agent.json` schema: agent tree, prompt-part lists, tool permissions, sampling params, skills.
- Confirm Telegram v1 behavior: single-user vs multi-user, session mapping, admin allowlist.
- Confirm vLLM tool-calling compatibility path in pi-mono (OpenAI-style tool calls vs custom).

# Resume Instructions
1. Ask the user for the specific objective + constraints + “done” definition.
2. Once clarified, inspect relevant docs under `docs/specs/` and `docs/decisions/`, plus any runtime logs/output they provide.
3. Use targeted commands (e.g. `rg`, `uv run ...`) and small helper scripts (prefer `notes/`) to support analysis.
4. Iterate with user to approve the ADR + spec, then move into implementation phase (separate session/turn) without redesigning scope.
