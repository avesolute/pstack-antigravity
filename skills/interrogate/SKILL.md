---
name: interrogate
description: "Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test this code\", \"find blind spots\", or \"tear this apart\". Adversaries try to break a change or design, and only findings proven by a run survive."
disable-model-invocation: true
---

# Interrogate

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## Frame

The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. State the intent with the **in-your-own-words** skill, from the user's message, the commits, and the PR description. Ask the user when the intent is unclear.

## Fan out

Read the `interrogate reviewers` line in `~/.gemini/config/rules/pstack-models.md` (default `Gemini Neon (High), Gemini Carbon (High)`). Intersect every entry against the session's live `invoke_subagent` `Model` enum (falling back cleanly and noting any fallback once). Spawn one `invoke_subagent` (`TypeName: "self"`, `Workspace: "share"`) per entry in the same turn, following `~/.gemini/config/plugins/pstack/docs/harness/antigravity.md` › **Worktree Hygiene**:
- Export any uncommitted or staged in-scope changes per repo (`git diff HEAD --binary` + untracked files) under `/tmp/pstack-run-<slug>/patches/` so each adversary applies them in its worktree.
- Assign distinct dev-server ports (`3101`, `3102`) and tell adversaries to symlink missing `node_modules` from the parent checkout if needed, and to write `/tmp` repros via sandboxed `run_command` (not `write_file`).

Give every adversary the scope, the intent, and this brief:

> Read ~/.gemini/config/plugins/pstack/skills/poteto-mode/worker.md before anything else.
>
> Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, a browser check, or read-only DB/command output that shows the wrong behavior. Prove offline first (`npm test`, `tsc`, repro scripts); keep any live DB/MCP checks strictly read-only and NEVER mutate shared live databases, live sheets, or external services. Keep repros in `/tmp/pstack-run-<slug>/<role>-repros/` via sandboxed `run_command` (never modify tracked repo files permanently). Report each finding with a title, the exact command/steps, the output it printed, and the output the intent requires. Leave out anything you did not run (no style, naming, structure, or hypothetical risks). No findings is a valid result.

## Verify

Verify each finding independently by rerunning its command or check **before** cleaning up the adversaries' `"share"` worktrees. Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause. For long or multi-PR reviews (or when asked), optionally save the verified report as a user-facing Markdown artifact (`<artifactDir>/pstack-interrogate-<slug>.md` with `ArtifactMetadata: {Summary: ..., UserFacing: true, RequestFeedback: false}` — and point to it instead of duplicating it in chat); otherwise keep the concise report in chat. Call `manage_subagents(Action: "kill", ConversationIds: [...])` on every adversary afterward so Antigravity removes their temporary `"share"` worktrees cleanly.

Skip arena Phases C, D, and E. Adversaries find different failures, so the verdict keeps every verified finding, not one adversary's list.

## Output

- **Intent**: the restatement.
- **Reviewers**: each adversary and the actual model that ran (read from its `transcript.jsonl` `"model"`), noting whether diversity was cross-vendor or cross-family Gemini and any dropout.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and the adversaries that found it. Say "no verified findings" when none survive.
- **Dropped**: for each adversary, the count of dropped findings and why.
