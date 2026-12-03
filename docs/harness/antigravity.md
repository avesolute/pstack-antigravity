# pstack Architecture in Antigravity

Reference for how `pstack` skills, agents, model tiers, worktrees, and paths work natively in Google Antigravity.

## Native Tools & Agents

| Responsibility | Antigravity Primitive |
| --- | --- |
| Delegated tasks & panels | `invoke_subagent` (`TypeName: "poteto-agent"`, `"self"`, `"research"`, `"comment-sicko"`, `"browser"`) |
| Continuing an existing subagent | `send_message` using the subagent's `conversationId` |
| Structured user choices | `ask_question` (or plain text for simple yes/no) |
| Task progress checklist | `update_steps` (+ `update_focus` for current phase) |
| Long-running / recurring checks | `schedule` tool (`CronExpression` or `DurationSeconds`), `/schedule`, or `/goal` |
| Isolated parallel workspaces | `Workspace: "share"` (git worktree) or `Workspace: "branch"` (isolated clone); `"inherit"` for read-only or shared work |
| Codebase search | `run_command` (`rg`, `find`) or `read_file` |
| UI & browser verification | Built-in `browser` subagent (`/browser`), `chrome-devtools` MCP, or `.agents/skills/verify-<app>/` |
| Parallel slice fan-outs | `/pstack-swarm` (one-shot `invoke_subagent` fan-out); Antigravity's built-in `/swarm` when workers need a live shared board |

## Model Tiers

Every `pstack` role dispatches through `invoke_subagent` using Antigravity's four model tiers: `inherit`, `pro`, `flash`, and `flash_lite`. Per-role overrides live in `~/.gemini/config/plugins/pstack/rules/AGENTS.md` and are managed by `/setup-pstack`.

- `inherit` runs on the active chat's model (omit `Model` or pass `"inherit"`).
- Review and design panels (`interrogate reviewers`, `arena runners`, `arena cross-judge pool`) default to `pro, inherit` so every subagent runs natively with full workspace, `browser`, and MCP tool access.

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
| Model tier configuration | `~/.gemini/config/plugins/pstack/rules/AGENTS.md` |
| Skill authoring reference | Built-in `agy-customizations` skill (`docs/skills.md`) |
| Conversation transcripts | `~/.gemini/antigravity/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` |
