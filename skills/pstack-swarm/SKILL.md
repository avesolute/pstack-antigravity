---
name: pstack-swarm
description: "Fan out N parallel pstack workers, drain them, and return one report. Use for /pstack-swarm, 'pstack-swarm this', or pstack-style parallel coverage, races, gauntlets, and exploration (complements Antigravity's built-in /swarm)."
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
3. Pick the worker `Model` from the `pstack-swarm workers` line in `~/.gemini/config/rules/pstack-models.md`. If the rule or that line is missing, use `Gemini Helium (High)` (fallback `flash`). Intersect against the session's live `invoke_subagent` `Model` enum (accepts exact display names like `Gemini Helium (High)`, `Gemini Carbon (High)`, `Gemini Neon (High)` as well as `pro`, `flash`, `flash_lite`, `inherit`). For `inherit`, omit `Model` or pass `inherit`. For a model race, name each arm's `Model` up front.
4. Give each worker its own writable workspace (`Workspace: "share"` or `"branch"`) when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers in parallel in one turn using `invoke_subagent` with `TypeName: "self"`, `Workspace: "share"` (or `"branch"` for full isolation; use `"inherit"` only for read-only work or when the worker needs local uncommitted state), and the step 3 `Model`. For large programmatic sweeps or structured JSON-schema aggregation over many items, Antigravity's `run_workflow` tool also supports exact named Gemini models and auto-cleans ephemeral `"share"`/`"branch"` workspaces (wrap each worker in `try/except` inside an `async def` helper so one dropout never cancels siblings in `parallel()`).

When a worker must start from a non-default pushed branch, instruct it in `Prompt` to check out that branch first.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results when the subagents notify you. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used. After aggregating, call `manage_subagents(Action: "kill", ConversationIds: [...])` on every `Workspace: "share"` or `"branch"` worker so Antigravity deletes its temporary worktrees cleanly.
