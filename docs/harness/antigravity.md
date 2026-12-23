# pstack Architecture in Antigravity

Reference for how `pstack` skills, agents, models, workflows, worktrees, and paths map natively to Google Antigravity (App, CLI, IDE, and Remote Agents).

## Native Tools & Primitives

| Responsibility | Antigravity Primitive |
| --- | --- |
| Persistent Custom Mode | Select the bundled **`poteto`** agent (`mainAgent: true`, via App agent picker or `agy --agent poteto`) so `poteto-mode` stays in system instructions across every turn; use `/poteto-mode` for one-shot invocation in a normal chat |
| Delegated playbook tasks | `invoke_subagent` (`TypeName: "poteto-agent"`, `"self"`, `"research"`, `"comment-sicko"`, `"browser"`) |
| Continuing an existing subagent | `send_message` with its `conversationId` (or `@<type>:<role>` in CLI / side-panel message box in App) |
| Structured user choices | `ask_question` (plain text for simple yes/no or headless `agy -p`) |
| Task progress checklist | `update_steps` (+ `update_focus` for current phase) |
| Side questions without derailing a playbook | `/btw <question>` (read-only fork, zero tokens added to main history) |
| Branching a live design / worktree fork | `Fork in New Git Worktree` (auto-copies staged, unstaged, and untracked edits + side-by-side split view) |
| Referencing a specific prior chat | `@conversation:<query>` (avoids multi-agent mining) |
| Context compaction | `/compact <what to keep>` (preserves active subagents, tasks, and artifacts) |
| Long-running / recurring wake mechanisms | `/goal` (single-task finish-condition loop), `schedule` tool (`DurationSeconds` + `TimerCondition` for one-shot watches, `CronExpression` for recurring in-chat heartbeats; use `NotificationTimeoutSeconds` on `run_command` for shell waits), or standalone `/automation` (`~/.gemini/config/sidecars/<id>/sidecar.json` + `agentapi`) for recurring scheduled upkeep (never bundle `sidecars/` inside the `pstack` plugin) |
| Isolated parallel workspaces | `Workspace: "share"` (git worktree) or `Workspace: "branch"` (isolated clone); `"inherit"` for read-only or shared work |
| Code-driven parallel sweeps & pipelines | `run_workflow` (Python `phase`, `parallel`, `pipeline`, `agent(schema=..., model=...)`, `with_budget(lambda: parallel(...))`, `tokens_used()`, `trajectory()`; documented `model` tiers `"inherit"|"pro"|"flash"|"flash_lite"`; best for read-only sweeps since `"share"`/`"branch"` worktrees auto-delete on `await` exit unless patches return via `finish`) |
| Blinded skill evals & Condition C isolation | Headless `agy --model <slug> --disable-slash-commands --sandbox --output-format stream-json -p "<prompt>"` (supports all `agy models` slugs, clean zero-skill isolation, and exact NDJSON tool/token traces) |
| UI & browser verification | Project `.agents/skills/verify-<app>/`, built-in `browser` subagent (`/browser`, `Model: "flash"`, sandboxed — never prepend `Read worker.md`, resume via `send_message`, leave idle), or `chrome-devtools` MCP |
| Visuals, prototypes & approval gates | `generative_ui` (inline `<agent-embed>` <=450px or side-pane HTML artifact; follow semantic `var(--*)` rules strictly with no `:root` fallbacks; wrap `localStorage`/clipboard in `try/catch`), Markdown Artifacts (`mermaid`, ````carousel), native CSV/TSV File Viewer tables for `decisions.tsv`, and `RequestFeedback: true` ONLY on explicit approval gates (`multi-phase-plan`, `/reflect`) |
| Parallel fan-outs & multi-agent orchestrators | `/pstack-swarm` (one-shot slices/races returning one `PASS`/`ISSUES`/`BLOCKED` table, keeps full MCP/browser access); built-in **`/swarm`** for collaborating workers + `@verifier` on CLI/library repos (note: native `/swarm` workers have file+shell tools only—no MCP, plugins, or `browser` subagent); `/boost` for single-locus hard bugs; `/grill-me` for upfront user-requested scoping interviews; `/teamwork` for multi-milestone standalone projects |
| Personal memory vs. repo rules | Durable repo skills & checks → `/reflect` + `/correct`; personal cross-chat preferences → built-in `/memory` (never `/learn`, which writes repo `AGENTS.md`/rules/skills) |
| Cloud / laptop-closed execution | **Remote Agents** (App Remote toggle, Web, Mobile, `agy --remote-agent`) + `.agents/environment.json` (`/env-setup`); note local `~/.gemini/config/plugins/pstack/` does not auto-sync to Remote Agents—upload `poteto-mode` as a Personal Skill or commit `.agents/skills/` for cloud runs |
| Codebase search | `run_command` (`rg`, `find`) or `read_file` |

## Models & Per-Role Configuration

Per-role model choices live in the user-global rule **`~/.gemini/config/rules/pstack-models.md`** (`trigger: always_on`, managed by `/setup-pstack`) so plugin updates never overwrite user choices and git checkouts stay clean.

- `invoke_subagent` accepts both exact named models from the live session schema (e.g., `Gemini Neon (High)`, `Gemini Neon (XHigh)`, `Gemini Carbon (High)`, `Gemini Helium (High)`, `Gemini Hydrogen (High)`, `Orchestrator (Neon)`, `Orchestrator (Carbon)`) and the four coarse aliases (`inherit`, `pro`, `flash`, `flash_lite`). `run_workflow`'s documented `model` tiers are `"inherit"`, `"pro"`, `"flash"`, and `"flash_lite"` — map configured names to those tiers in workflow scripts.
- Always intersect configured names against the current session's live `invoke_subagent` `Model` enum before spawning; if a configured model is absent on the current plan/BYOK setup, fall back cleanly down the family/effort ladder → `pro`/`flash`/`inherit` and disclose the fallback once.
- **Honesty on model diversity:** `Gemini Neon (High)` vs `Gemini Carbon (High)` provides **cross-family Gemini** diversity (not cross-vendor). `invoke_subagent` and `run_workflow` currently expose Gemini/Orchestrator models only; true cross-vendor (`Claude Opus 5.5` vs `Gemini`) review happens when the parent chat runs Claude Opus 5.5 (spawning Gemini subagents) or via headless `agy --model claude-opus-5-5-high -p "<prompt>"`.
- **Orchestrator note:** `Orchestrator (Neon)` / `Orchestrator (Carbon)` are great for the main chat selector, but avoid passing `Orchestrator (*)` to leaf subagent/panel roles (and if your main chat runs `Orchestrator`, pin explicit non-Orchestrator models in `pstack-models.md` rather than `inherit` so leaf delegates do not run nested Orchestrators).

## Worktree Hygiene (`Workspace: "share"`)

When spawning isolated subagents with `Workspace: "share"` (in `/interrogate`, `/arena`, or `/pstack-swarm`):

1. **Include staged & unstaged edits (multi-repo safe):** `Workspace: "share"` starts from `HEAD`. For each workspace git repo with uncommitted or staged changes in scope, export `git diff HEAD --binary` to `/tmp/pstack-run-<slug>/patches/<repo>.patch` (plus any untracked in-scope files) and instruct each subagent to apply the patch inside its worktree. For non-git or out-of-workspace targets, pass the explicit path (or copy into `/tmp/pstack-run-<slug>/scope/`).
2. **Hydrate gitignored dependencies (`node_modules`):** `"share"` worktrees contain tracked files only. When a subagent runs `tsc`, `npm test`, or a dev server inside a `"share"` worktree whose `node_modules` is missing, symlink `node_modules` read-only from the parent checkout first (and assign distinct dev ports `3101`, `3102` when booting servers).
3. **Write `/tmp` scratch files via shell:** Write `/tmp` repros or handoff files via sandboxed `run_command` rather than `write_file`, avoiding non-workspace permission timeouts in background subagents.
4. **Always clean up worktrees after verification:** After rerunning repros or grafting artifacts, call `manage_subagents(Action: "kill", ConversationIds: [...])` on every `Workspace: "share"` or `"branch"` subagent so Antigravity deletes its temporary worktrees cleanly.

## Paths

| Artifact | Path |
| --- | --- |
| Project-local skills | `.agents/skills/<name>/SKILL.md` |
| User-global skills | `~/.gemini/config/skills/<name>/SKILL.md` |
| Installed `pstack` plugin | `~/.gemini/config/plugins/pstack/` (`plugin.json` at root) |
| Per-role model configuration | `~/.gemini/config/rules/pstack-models.md` (`trigger: always_on`) |
| Standalone user automations | `~/.gemini/config/sidecars/<id>/sidecar.json` |
| Skill authoring reference | Built-in `agy-customizations` skill (`docs/skills.md`) |
| Conversation transcripts | `${ANTIGRAVITY_APP_DATA_DIR:-~/.gemini/antigravity}/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` |
| Project-scoped conversation lookup | `skills/poteto-mode/scripts/project-conversations.sh` (`ConversationService/ListConversations` on `$ANTIGRAVITY_PROJECT_ID`) |
