---
name: pstack-swarm
description: "Fan out N parallel pstack workers, drain them, and return one report. Use for /pstack-swarm, 'pstack-swarm this', or parallel coverage, races, gauntlets, and exploration (keeps full MCP & browser access; complements Antigravity's built-in /swarm)."
disable-model-invocation: true
---

# pstack Swarm

## Start

Open a checklist with `update_steps` (one entry per phase) before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick each worker's `Model` from the `pstack-swarm workers` line in `~/.gemini/config/rules/pstack-models.md` (default `Gemini Helium (High)`, fallback `flash`), sizing harder slices up and trivial mechanical slices down per `skills/poteto-mode/SKILL.md` › Subagents. Intersect against the session's live `invoke_subagent` `Model` enum (accepts exact display names like `Gemini Helium (High)`, `Gemini Carbon (High)`, `Gemini Neon (High)` as well as `pro`, `flash`, `flash_lite`, `inherit`). For `inherit`, omit `Model` or pass `"inherit"`. For a model race, name each arm's `Model` up front.
4. Give each writer its own isolated workspace (`Workspace: "share"` or `"branch"`), following `docs/harness/antigravity.md` › **Worktree Hygiene** (export dirty `git diff HEAD --binary` patches if uncommitted changes are in scope, symlink missing `node_modules`, assign distinct dev ports). Use `"inherit"` for read-only work. When workers verify or measure commits, each brief names the exact SHAs (and sample count, sample definition, and order for measurements). The worker records both in its result.

## Phase B: Fan out

- **Default — parallel `invoke_subagent` (all standard slices, races, write tasks, and anything needing MCP, plugins, or the `browser` subagent):** Spawn all N workers in parallel in one turn with `TypeName: "self"`, the step 3 `Model`, and step 4 `Workspace`. Prefix each brief with `Read <poteto-mode-dir>/worker.md before anything else.` (resolved as sibling `../poteto-mode/worker.md`).
- **Large read-only programmatic sweeps / evals / structured JSON-schema aggregation (many items):** Optionally use Antigravity's `run_workflow` tool (read the built-in `run-workflow` skill first). Map step 3's model choice to `run_workflow`'s documented 4 tiers (`"flash"`, `"flash_lite"`, `"pro"`, `"inherit"`), set a required `schema`, include `Read <poteto-mode-dir>/worker.md before anything else.` in each worker prompt, and wrap fan-outs in a callable **`with_budget(lambda: parallel(...), max_tokens=..., max_agents=..., max_seconds=...)`** + **`tokens_used()`** (note `max_tokens` includes `cache_read_tokens`; catch `BudgetExceeded` around the outer `with_budget(...)` call and `except Exception` inside each per-item `async def` worker helper so one dropout never cancels siblings). Use `await trajectory(...)` when inspecting earlier conversation steps without rerunning commands. Note: `run_workflow` immediately deletes `"share"`/`"branch"` worktrees when `await agent(...)` exits, so keep `run_workflow` read-only unless each worker returns its diff/patch via `finish` before exiting.
- *(For collaborative multi-turn teams on file+shell/CLI/library work that need a shared message board and zero MCP/browser tools, the user can invoke Antigravity's built-in `/swarm` directly.)*

When a worker must start from a non-default pushed branch, instruct it in its brief to check out that branch first.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results when the subagents or workflow finish. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once (via a follow-up `invoke_subagent` if `run_workflow` already returned). After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front (`first pass`, `rank all`, or `best-of`). Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, token spend (when `run_workflow` ran with `tokens_used()`), and the race rule when used. After aggregating and landing any edits, call `manage_subagents(Action: "kill", ConversationIds: [...])` on every `Workspace: "share"` or `"branch"` worker so Antigravity deletes its temporary worktrees cleanly.
