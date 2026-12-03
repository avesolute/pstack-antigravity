---
name: setup-pstack
description: Configure which Antigravity subagent model tiers pstack uses per role and at what budget. Writes the model configuration section in the plugin's rules/AGENTS.md file. Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

Update `~/.gemini/config/plugins/pstack/rules/AGENTS.md` (plain markdown, no YAML frontmatter), an always-on plugin rule that sets pstack's `invoke_subagent` `Model` tier per role.

## Steps

### 1. Check available Antigravity model tiers

Every role dispatches via Antigravity's native `invoke_subagent` `Model` enum, which accepts four tier aliases:
- `inherit`: uses the parent session's active model (default when `Model` is omitted).
- `pro`: larger Gemini tier for complex coding, planning, and judgment.
- `flash`: faster Gemini tier for routine tasks, verification, and parallel exploration.
- `flash_lite`: lightest, fastest tier for trivial or high-volume mechanical tasks.

### 2. Load current state

If `~/.gemini/config/plugins/pstack/rules/AGENTS.md` already exists, read its `# preset:` / `# budget:` line and its per-role values as the current choices. Otherwise start from the `inherit-first` defaults shown in step 5. Drop any retired role name not listed in step 5.

### 3. Preset, map, and confirm

**(a) Ask for a preset.** Use `ask_question` with these options, and name the current preset if recorded:

- `inherit-first — follow my chat dropdown for coding/judgment, flash for workers, pro + inherit for panels`
- `large — pro for coding/judgment, flash for workers, pro + inherit for panels`
- `medium — pro for features/bugs, flash for perf/hillclimb/prose/workers, pro + inherit for panels`
- `small — flash default for everything, flash + inherit for panels`

**(b) Apply it.** Map roles by preset:
- `inherit-first`: `inherit` for code, prose, and judgment roles; `pro, inherit` for `arena runners`, `arena cross-judge pool`, and `interrogate reviewers`; `flash` for `pstack-swarm workers`.
- `large`: `pro` for code, prose, and judgment roles; `pro, inherit` for `arena runners`, `arena cross-judge pool`, and `interrogate reviewers`; `flash` for `pstack-swarm workers`.
- `medium`: `pro` for `feature, refactoring` and `bug-fix`; `flash` for `perf-issue`, `hillclimb`, `judgment and prose`, and `pstack-swarm workers`; `pro, inherit` for `arena runners`, `arena cross-judge pool`, and `interrogate reviewers`.
- `small`: `flash` for all single-role lines and `pstack-swarm workers`; `flash, inherit` for `arena runners` and `interrogate reviewers`; `pro, inherit` for `arena cross-judge pool`.

Keep any role the user explicitly pinned unless they ask to reset it.

**(c) Show the roles and confirm.** Show every role with its model setting(s) and ask via `ask_question` whether to accept as-is or adjust specific roles. For panel roles (`arena runners`, `interrogate reviewers`), one `invoke_subagent` runs per comma-separated tier. `arena cross-judge pool` is an ordered preference list; Arena and `show-me-your-work` walk it in order, preferring a tier that differs from the parent session when available. `pstack-swarm workers` is the default `Model` for parallel workers.

### 4. Validate

Every role value must be one of `pro`, `inherit`, `flash`, or `flash_lite`.

### 5. Write the rule

Overwrite `~/.gemini/config/plugins/pstack/rules/AGENTS.md` with **no YAML frontmatter**:

```markdown
# pstack Model Configuration

# Per-role Antigravity `invoke_subagent` model tiers. One line per role. Delete a line to fall back to the skill default.
# Valid tiers: `inherit` (matches your chat dropdown), `pro`, `flash`, `flash_lite`.
# Managed by `/setup-pstack`.
# preset: inherit-first
feature, refactoring: inherit
bug-fix: inherit
perf-issue: inherit
hillclimb: inherit
judgment and prose: inherit
arena runners: pro, inherit
arena cross-judge pool: pro, inherit
pstack-swarm workers: flash
interrogate reviewers: pro, inherit
```

### 6. Confirm

Tell the user `rules/AGENTS.md` was updated and applies to new sessions. Re-running `/setup-pstack` updates it.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (`.agents/skills/verify-*/` or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with `/create-verification-skill`." On yes, read and follow `../create-verification-skill/SKILL.md`. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill. If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with `/create-formal-verification-skill`." On yes, read and follow `../create-formal-verification-skill/SKILL.md`. On no, move on without pushing.
