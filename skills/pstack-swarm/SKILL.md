---
name: pstack-swarm
description: "Fan out N parallel pstack workers using Antigravity's native Swarm board, Dynamic Workflows (run_workflow with with_budget), or parallel subagents. Use for /pstack-swarm, 'pstack-swarm this', or parallel coverage, races, gauntlets, builds, and exploration."
disable-model-invocation: true
---

# pstack Swarm

## Start

Open a checklist with `update_steps` (one entry per phase) before launching anything.

1. Frame & pick native engine
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame & pick the Antigravity native engine

1. State the done predicate and the artifact or report the swarm must return.
2. Pick the worker `Model` from the `pstack-swarm workers` line in `~/.gemini/config/rules/pstack-models.md`. If the rule or that line is missing, use `Gemini Helium (High)` (fallback `flash`). Intersect against the live session model enum (accepts exact display names like `Gemini Helium (High)`, `Gemini Carbon (High)`, `Gemini Neon (High)` as well as `pro`, `flash`, `flash_lite`, `inherit`). For `inherit`, omit `Model` or pass `inherit`. For a model race, name each arm's `Model` up front.
3. Choose the **native Antigravity engine** that fits the shape:
   - **Native Swarm Board (`swarm` tool — default for coordinated multi-worker builds, author + `@verifier` pipelines, or multi-part reviews where workers hand off work and you want the live Swarm UI board):** Read Antigravity's built-in `${ANTIGRAVITY_APP_DATA_DIR:-$HOME/.gemini/antigravity}/builtin/skills/native_swarm/SKILL.md` and `.../swarm_pane/SKILL.md` first, then **explicitly invoke Antigravity's `swarm` tool** (`title`, `add`, `status`, `model`, `kill`) per those skills. Pin worker `model` from step 2, give authors `workspace: "share"` (or `"branch"`), add a `@verifier` worker, prefix every brief with `Read <poteto-mode-dir>/worker.md before anything else.`, and include the returned `open_board` line in your reply. Remember: board tools (`post_message`, `read_board`, `swarm_wait`) arrive one turn after the first `swarm{action:"add"}`, and `kill` deletes `share`/`branch` workspaces so land commits first.
   - **Dynamic Workflow (`run_workflow` — best for programmatic sweeps, coverage matrices, benchmarks, evals, or structured JSON-schema aggregation over many items):** Read Antigravity's built-in `${ANTIGRAVITY_APP_DATA_DIR:-$HOME/.gemini/antigravity}/builtin/skills/run-workflow/SKILL.md`. Use `phase()`, `parallel()` / `pipeline()`, and wrap fan-outs in **`with_budget(..., max_tokens=..., max_agents=..., max_seconds=...)`** + **`tokens_used()`** so big sweeps never burn runaway quota; use **`await trajectory(...)`** to inspect earlier conversation steps without re-running commands. Wrap each parallel worker in `try/except BudgetExceeded: raise` + `except Exception` inside an `async def` helper so one dropout never cancels siblings.
   - **Direct parallel `invoke_subagent` (best for small 1–3 independent slices or fixed model-diversity races like `arena` / `interrogate`):** Spawn all N workers in parallel in one turn with `TypeName: "poteto-agent"` (or `"self"` when full coordinator tools are needed), `Workspace: "share"` (or `"branch"` for writers; `"inherit"` for read-only work), and the step 2 `Model`.
4. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning. When workers verify or measure commits, each brief names the exact SHAs (and sample count, sample definition, and order for measurements). The worker records both in its result.

## Phase B: Fan out

Execute using the engine chosen in Phase A. When a worker must start from a non-default pushed branch, instruct it in its brief to check out that branch first.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it. On a native Swarm board, if a worker hits quota exhaustion, switch its model via `swarm{action:"model"}` instead of killing and re-adding it.

## Phase C: Aggregate

Read the terminal results when the board, workflow, or subagents finish. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front (`first pass`, `rank all`, or `best-of`). Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, token spend (when `run_workflow` ran with `tokens_used()`), and the race rule when used. Clean up temporary workspaces after landing changes: for `invoke_subagent`, call `manage_subagents(Action: "kill", ConversationIds: [...])` on every `Workspace: "share"`/`"branch"` worker; for native `swarm`, post `[done] <summary>` and `kill` finished workers only after their branches are landed.
