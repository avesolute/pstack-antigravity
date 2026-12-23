---
name: setup-pstack
description: Configure which Antigravity models pstack uses per role and at what reasoning budget. Detects your live available models and writes ~/.gemini/config/rules/pstack-models.md. Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

Write `~/.gemini/config/rules/pstack-models.md` (a user-global `trigger: always_on` Antigravity rule outside the plugin directory, so plugin updates never overwrite your choices and git checkouts stay clean).

## Steps

### 1. Detect available Antigravity models, quota, and toolchain

1. **Live subagent enum (authoritative for `invoke_subagent`; `run_workflow` maps to its documented tiers `"inherit"|"pro"|"flash"|"flash_lite"`):** Inspect the `Model` enum of `invoke_subagent` in this session. It lists both exact named models with thinking levels (such as `Gemini Neon (High)`, `Gemini Neon (XHigh)`, `Gemini Carbon (High)`, `Gemini Helium (High)`, `Gemini Hydrogen (High)`, `Orchestrator (Neon)`, `Orchestrator (Carbon)`) and the four coarse aliases (`inherit`, `pro`, `flash`, `flash_lite`). Never write a model name not in this live enum.
2. **CLI catalog & quota (when `agy` is on `PATH`):** Run `agy models` and `agy usage --json` to show remaining 5-hour and weekly quota across pools (`Gemini Models` vs `Claude and GPT models`). Note if `Claude Opus 5.5` is entitled on the account (available for main chats or headless `agy --model claude-opus-5-5-high -p "<prompt>"` even when absent from `invoke_subagent`'s enum), or if a personal Gemini BYOK key hides third-party models locally.
3. **Environment check (read-only, never install without asking):** Check `git --version`, `bun --version` (for `watch-pr`), `node --version` (22.18+ or `bun` for `/statechart`), and `java -version` (for TLA+ TLC). Report missing optional tools in one line only if relevant.

### 2. Load current state

If `~/.gemini/config/rules/pstack-models.md` exists, read its `# preset:` / `# budget:` line and its per-role values as the current choices. (If a legacy `~/.gemini/config/plugins/pstack/rules/AGENTS.md` still exists, migrate its choices and tell the user to delete that legacy file to avoid duplicate rules.) Otherwise start from the `inherit-first` defaults in step 5. Drop any retired role name not listed in step 5.

### 3. Preset, map, and confirm

**(a) Ask for a preset.** Use `ask_question` with these options, and name the current preset if recorded:

- `inherit-first (Recommended) — inherit for coding/judgment, Neon High + Carbon High panels, Helium High workers`
- `large — Neon XHigh for coding/judgment, Neon XHigh + Carbon High panels, Helium High workers`
- `medium — Neon High for coding/judgment, Neon High + Carbon High panels, Helium High workers`
- `small — Helium High default for everything, Helium High + Carbon Medium panels`

**(b) Apply it.** Intersect every target model against step 1's live `invoke_subagent` enum (falling back down the family/effort ladder → `pro` / `flash` / `inherit` on plans without Neon or Carbon):

- `inherit-first`: `inherit` for `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose`; `Gemini Neon (High), Gemini Carbon (High)` for `arena runners` and `interrogate reviewers`; `Gemini Carbon (High), Gemini Neon (High)` for `arena cross-judge pool`; `Gemini Helium (High)` for `pstack-swarm workers`.
- `large`: `Gemini Neon (XHigh)` for code, prose, and judgment roles; `Gemini Neon (XHigh), Gemini Carbon (High)` for `arena runners` and `interrogate reviewers`; `Gemini Carbon (High), Gemini Neon (XHigh)` for `arena cross-judge pool`; `Gemini Helium (High)` for `pstack-swarm workers`.
- `medium`: `Gemini Neon (High)` for code, prose, and judgment roles; `Gemini Neon (High), Gemini Carbon (High)` for `arena runners` and `interrogate reviewers`; `Gemini Carbon (High), Gemini Neon (High)` for `arena cross-judge pool`; `Gemini Helium (High)` for `pstack-swarm workers`.
- `small`: `Gemini Helium (High)` for all single-role lines and `pstack-swarm workers`; `Gemini Helium (High), Gemini Carbon (Medium)` for `arena runners` and `interrogate reviewers`; `Gemini Carbon (Medium), Gemini Helium (High)` for `arena cross-judge pool`.

Keep any role the user explicitly pinned unless they ask to reset it. Never put `Orchestrator (*)` in leaf subagent/panel defaults; if the user runs their main chat on `Orchestrator`, advise pinning concrete models (like `medium`) rather than `inherit` so leaf delegates do not spawn nested Orchestrators.

**(c) Show the roles and confirm.** Show every role with its model setting(s) and ask via `ask_question` whether to accept as-is or adjust specific roles. For panel roles (`arena runners`, `interrogate reviewers`), one subagent runs per comma-separated model. `arena cross-judge pool` is an ordered preference list; Arena and `show-me-your-work` pick the first entry whose model family differs from the parent session (cross-family Gemini diversity when parent is Gemini; true cross-vendor when parent is Claude). `pstack-swarm workers` is the default `Model` for parallel workers and verification.

### 4. Validate

Every role value must appear in step 1's live `invoke_subagent` `Model` enum (or be `inherit`, `pro`, `flash`, `flash_lite`).

### 5. Write the rule

Ensure `~/.gemini/config/rules/` exists and overwrite `~/.gemini/config/rules/pstack-models.md` with `trigger: always_on` frontmatter and an explicit user directive so `invoke_subagent` honors named models:

```markdown
---
trigger: always_on
description: pstack per-role Antigravity model configuration
---

# pstack Model Configuration

The user explicitly requests passing these exact `invoke_subagent` `Model` values per role whenever present in the live tool schema (`run_workflow` maps them to its documented tiers `"inherit"`, `"pro"`, `"flash"`, or `"flash_lite"`). Delete a line to fall back to the skill default.
# Managed by `/setup-pstack`.
# preset: inherit-first
feature, refactoring: inherit
bug-fix: inherit
perf-issue: inherit
hillclimb: inherit
judgment and prose: inherit
arena runners: Gemini Neon (High), Gemini Carbon (High)
arena cross-judge pool: Gemini Carbon (High), Gemini Neon (High)
pstack-swarm workers: Gemini Helium (High)
interrogate reviewers: Gemini Neon (High), Gemini Carbon (High)
```

### 6. Smoke-check & confirm

Optionally offer to smoke-test each unique non-`inherit` model once (`invoke_subagent` with `TypeName: "research"`, `Prompt: "Reply OK."`) to confirm acceptance in this session. Tell the user `~/.gemini/config/rules/pstack-models.md` was updated and applies to new sessions (and note they can select the **`poteto`** primary agent in the App agent selector or `agy --agent poteto` for persistent `poteto-mode` across turns). Re-running `/setup-pstack` updates it.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (`.agents/skills/verify-*/` or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with `/create-verification-skill`." On yes, read and follow `../create-verification-skill/SKILL.md`. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill. If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with `/create-formal-verification-skill`." On yes, read and follow `../create-formal-verification-skill/SKILL.md`. On no, move on without pushing.
