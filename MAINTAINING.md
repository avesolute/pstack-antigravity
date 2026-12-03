# Maintaining this fork

An Antigravity-native fork of [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT). The repo root is the Antigravity plugin itself, checked out directly at `~/.gemini/config/plugins/pstack/`.

Sibling Claude Code marketplace fork: `avesolute/pstack`.

## Upstream base

- Repo: `cursor/plugins`, folder `pstack/`
- Commit: `ee0b0d82edfc0b352f78943a4703b7866d0f98e6` (Dec 2, 2026)
- Version: `0.15.50` (`0.15.50-agy.1`)

## Our changes (keep this list exact)

Upstream skills, playbooks, and principles stay as close to upstream as possible so updates merge cleanly. Every Antigravity adaptation:

1. **`docs/harness/antigravity.md` (single adapter lever):** Maps Cursor primitives (`Task`, `AskQuestion`, `TodoWrite`, `/loop`, `resume`, `environment: "cloud"`) to Antigravity (`invoke_subagent`, `ask_question`, `update_steps`, `schedule`/`/goal`, `send_message`, `Workspace: "share"`/`"branch"`), sets pure `invoke_subagent` tiers (`inherit`, `pro`, `flash`, `flash_lite`), and defines **Worktree Hygiene (`Workspace: "share"`)**:
   - Export per-repo staged + unstaged edits (`git diff HEAD --binary` + untracked files) before spawning `"share"` worktrees.
   - Symlink missing gitignored `node_modules` from the parent checkout inside `"share"` worktrees; assign distinct dev ports (`3101`, `3102`).
   - Write `/tmp` scratch files via sandboxed `run_command` (not `write_file`, avoiding 60s non-workspace permission prompts).
   - Clean up `"share"` / `"branch"` subagents via `manage_subagents(Action: "kill", ...)` after verification so worktrees never leak.
2. **`rules/AGENTS.md`:** Always-on Antigravity plugin rule storing per-role `invoke_subagent` tiers (`preset: inherit-first`; `inherit` for coding/judgment, `pro, inherit` for `interrogate reviewers`, `arena runners`, and `arena cross-judge pool`, `flash` for `pstack-swarm workers`).
3. **`plugin.json`:** Antigravity plugin manifest at repo root (version `<upstream>-agy.<n>`).
4. **Antigravity-adapted skills:**
   - `skills/pstack-swarm/` (renamed from upstream `skills/swarm/` so it does not shadow Antigravity's built-in `/swarm`).
   - `skills/setup-pstack/SKILL.md`: writes `rules/AGENTS.md` using pure `invoke_subagent` tiers (`inherit-first`, `large`, `medium`, `small`).
   - `skills/interrogate/SKILL.md`, `skills/arena/SKILL.md`, `skills/show-me-your-work/SKILL.md`, `skills/poteto-mode/SKILL.md`, `skills/poteto-help/SKILL.md`: pure `invoke_subagent` dispatch (`pro, inherit` panels), `worker.md` kickoff line, Worktree Hygiene pointer, `/tmp/pstack-<skill>-latest.md` handoff copy, and `manage_subagents(kill)` cleanup.
   - `agents/poteto-agent.md` and `agents/comment-sicko.md`: Antigravity agent definitions.
5. **Omitted Cursor-only features:** `skills/make-bot-ui/` and `automations/benny/` (require Cursor Automations).
6. **Maintenance files at repo root:** `MAINTAINING.md`, `.gitignore`, `tools/apply-antigravity.py`.

## Pulling an upstream update

1. Fetch upstream `pstack/` at its latest commit (sparse clone of `cursor/plugins` into `/tmp/pstack-upstream`).
2. Diff upstream against the pinned base commit above (`git diff <old-sha>..<new-sha> -- pstack/`) to see every new skill, playbook, principle, or rule change.
3. Review new upstream changes **in spirit** for Antigravity:
   - Copy updated pure-prose skills, playbooks, and principles directly.
   - For skills touching Cursor-specific tools (`interrogate`, `arena`, `setup-pstack`, `show-me-your-work`, `poteto-mode`, `poteto-help`, `swarm` → `pstack-swarm`), merge upstream's new ideas into our Antigravity versions without reverting Worktree Hygiene or `invoke_subagent` tier discipline.
   - Check if Antigravity's `invoke_subagent` has added new capabilities (e.g. named model IDs) before changing `docs/harness/antigravity.md`.
4. Run `python3 tools/apply-antigravity.py` to re-apply repeatable path/link patches, stamp `<new-upstream>-agy.1` (bump `-agy.<n>` for fork-only edits), and verify zero stale references and zero broken links.
5. Update "Upstream base" above, commit with a summary of what changed upstream and what we adapted, and push to `avesolute/pstack-antigravity`.
