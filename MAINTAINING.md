# Maintaining this fork

An Antigravity-native fork of [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT). The repo root is the Antigravity plugin itself, checked out directly at `~/.gemini/config/plugins/pstack/`.

Sibling Claude Code marketplace fork: `avesolute/pstack`.

## Upstream base

- Repo: `cursor/plugins`, folder `pstack/`
- Commit: `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb` (Dec 4, 2026)
- Version: `0.15.51` (`0.15.51-agy.5`)
- Vendored companion: `cursor/plugins`, `cursor-team-kit/skills/deslop/` (MIT)

## Our changes (keep this list exact)

Upstream skills, playbooks, and principles stay as close to upstream as possible so updates merge cleanly. Every Antigravity adaptation:

1. **`docs/harness/antigravity.md` (single adapter lever):** Maps Cursor primitives (`Task`, `AskQuestion`, `TodoWrite`, `/loop`, `resume`, `environment: "cloud"`, Custom Modes, `/visualize`) to Antigravity (`invoke_subagent`, `ask_question`, `update_steps`, `/goal` / `schedule` / standalone `/automation`, `send_message`, `Workspace: "share"`/`"branch"` + Remote Agents, `poteto` `mainAgent: true`, `generative_ui`, `run_workflow`, headless `agy -p`), documents live named models (`Gemini Neon (High)`, `Gemini Carbon (High)`, `Gemini Helium (High)`), and defines **Worktree Hygiene (`Workspace: "share"`)**.
2. **User-global model rule (`~/.gemini/config/rules/pstack-models.md`):** Managed by `/setup-pstack` outside the plugin repo (`trigger: always_on`, explicit `<user_rules>` directive for exact named models) so plugin updates never wipe user choices and the git tree stays clean. Never commit a `<plugin>/rules/AGENTS.md` (avoids split-brain).
3. **`plugin.json`:** Antigravity plugin manifest at repo root with `$schema`, `license`, `keywords`, fork `repository`, and version `<upstream>-agy.<n>`.
4. **Compiled Native Agents (`agents/`):**
   - `agents/poteto.md` (`mainAgent: true, subagent: false, inheritMcp: true`, explicit `tools:` allowlist, inherits user/workspace sandbox policy): compiled coordinator body from `skills/poteto-mode/SKILL.md` (persistent Custom Mode across turns; synced & audited by `tools/apply-antigravity.py`).
   - `agents/poteto-agent.md` (`subagent: true, mainAgent: false, inheritMcp: true`, explicit write/shell/subagent `tools:` allowlist, inherits user/workspace sandbox policy): compiled full delegate body from `skills/poteto-mode/worker.md` + delegate-applicable `Non-negotiables`, `Principles` index, `No is an acceptable answer`, and `Writing the reply` (strictly no coordinator playbook router).
   - `agents/comment-sicko.md` (`subagent: true, mainAgent: false, inheritMcp: true`, explicit read/edit/shell `tools:` allowlist): includes explicit path to `skills/why/SKILL.md`.
5. **Vendored MIT `/deslop` (`skills/deslop/`):** Official `cursor-team-kit` code slop-stripper (with `disable-model-invocation: true` and its MIT `LICENSE`), restoring the 3-way cleanup pipeline (`deslop` code → `unslop` prose → `no-comments`).
6. **Project-scoped conversation helper (`skills/poteto-mode/scripts/project-conversations.sh`):** Read-only `ConversationService/ListConversations` query on `$ANTIGRAVITY_PROJECT_ID` using `${ANTIGRAVITY_APP_DATA_DIR:-~/.gemini/antigravity}`, wired into `worktree-audit.sh` (auto-protects pinned/running chats) and referenced by `/recall` and `/automate-me`.
7. **Antigravity-adapted skills & playbooks:**
   - `skills/pstack-swarm/` (renamed from upstream `skills/swarm/` so it does not shadow Antigravity's built-in `/swarm`).
   - `skills/setup-pstack/SKILL.md`: inspects live `invoke_subagent` `Model` enum + `agy models` + `agy usage --json` + toolchain checks, writes `~/.gemini/config/rules/pstack-models.md`.
   - `skills/interrogate/SKILL.md`, `skills/arena/SKILL.md`, `skills/show-me-your-work/SKILL.md`, `skills/poteto-mode/SKILL.md`, `skills/poteto-help/SKILL.md`, `skills/ketchup/SKILL.md`, `skills/reflect/SKILL.md`, `skills/create-verification-skill/SKILL.md`, `skills/maintain-verification-skill/SKILL.md`, `skills/recall/SKILL.md`, `skills/automate-me/SKILL.md`, `skills/no-prose/SKILL.md`, `skills/no-comments/SKILL.md`, and targeted playbooks (`prototype`, `multi-phase-plan`, `opening-a-pr`, `autopilot-full`, `eval`, `worktree-cleanup`, `feature`, `bug-fix`, `refactoring`, `perf-issue`, `hillclimb`).
8. **Omitted Cursor-only features:** `skills/make-bot-ui/` (Cursor cloud webhooks + Grok Bot) and `automations/benny/` (Slack triage pack; Antigravity supports standalone `~/.gemini/config/sidecars/` automations if ever needed, never bundled inside plugin `sidecars/`).
9. **Maintenance files at repo root:** `MAINTAINING.md`, `.gitignore`, `tools/apply-antigravity.py`.

## Pulling an upstream update

1. Fetch upstream `pstack/` at its latest commit (sparse clone of `cursor/plugins` into `/tmp/pstack-upstream`).
2. Diff upstream against the pinned base commit above (`git diff <old-sha>..<new-sha> -- pstack/`) to see every new skill, playbook, principle, or rule change.
3. Review new upstream changes **in spirit** for Antigravity:
   - Copy updated pure-prose skills, playbooks, and principles directly.
   - For Antigravity-adapted skills, merge upstream's new ideas without reverting Worktree Hygiene, named-model support, `project-conversations.sh`, or `~/.gemini/config/rules/pstack-models.md`.
4. Run `python3 tools/apply-antigravity.py` to re-compile `agents/poteto.md` & `agents/poteto-agent.md`, re-apply repeatable path/link patches, stamp `<new-upstream>-agy.1` (bump `-agy.<n>` for fork-only edits), verify zero stale references / broken links, and run `agy plugin validate --strict`.
5. Update "Upstream base" above, commit with a summary of what changed upstream and what we adapted, and push to `avesolute/pstack-antigravity`.
