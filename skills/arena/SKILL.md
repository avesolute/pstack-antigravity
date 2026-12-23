---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
disable-model-invocation: true
---

# Arena

Open a checklist with `update_steps` (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Pick the runners from the `arena runners` line in `~/.gemini/config/rules/pstack-models.md` (default `Gemini Neon (High), Gemini Carbon (High)`). Intersect every entry against the session's live `invoke_subagent` `Model` enum (falling back down the family/effort ladder → `pro` / `inherit` and disclosing once) with `TypeName: "self"` (for `inherit`, omit `Model` or pass `"inherit"`).
4. Give each candidate its own isolated worktree (`Workspace: "share"` or `"branch"`), following `~/.gemini/config/plugins/pstack/docs/harness/antigravity.md` › **Worktree Hygiene** (export per-repo `git diff HEAD --binary` if uncommitted changes exist, symlink missing `node_modules`, assign distinct ports `3101`/`3102`), per the **separate-before-serializing-shared-state** principle skill.

## Phase B: Fan out

Spawn all candidates in parallel in one turn via `invoke_subagent`. Start each brief with `Read ~/.gemini/config/plugins/pstack/skills/poteto-mode/worker.md before anything else.`, then give each candidate the task, the path to the shared grounding, its own output location, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge

After all Phase B candidates complete, spawn one fresh read-only judge via `invoke_subagent` (`TypeName: "research"`, or `"self"` with an explicit "do not edit files" brief if shell verification is needed) from the `arena cross-judge pool` line in `~/.gemini/config/rules/pstack-models.md` (default `Gemini Carbon (High), Gemini Neon (High)`), picking the first available model whose family differs from the parent session. Label `Neon ↔ Carbon` honestly as cross-family Gemini (not cross-vendor) unless the parent chat runs a different vendor such as Claude Opus 5.5.

While you read in Phase D, the judge scores each candidate, by path label (never model names), on each rubric criterion and recommends a base.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the **redesign-from-first-principles** principle skill, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the **prove-it-works** principle skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it. For long comparisons (or when asked), optionally save the synthesis note as a user-facing Markdown artifact (`<artifactDir>/pstack-arena-<slug>.md` with `ArtifactMetadata: {Summary: ..., UserFacing: true, RequestFeedback: false}` — pointing to it rather than repeating it in chat); otherwise keep the concise synthesis note in chat. Call `manage_subagents(Action: "kill", ConversationIds: [...])` on every candidate and judge **after** grafting and verifying so Antigravity deletes their temporary worktrees cleanly.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming each runner and cross-judge with the actual model that ran (from `transcript.jsonl`) and whether judging was cross-vendor or cross-family Gemini, the base and why, the cross-judge's verdict or fallback note, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.
