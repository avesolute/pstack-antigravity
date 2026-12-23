# pstack

If you want to go fast, go deep first. `pstack` brings rigorous engineering workflows, playbooks, principles, and multi-model subagent patterns to Google Antigravity so you write less, higher-quality, verified code.

## Quick Start

1. Run `/setup-pstack` to detect your live Antigravity models (`Gemini Neon (High)`, `Gemini Carbon (High)`, `Gemini Helium (High)`, `inherit`, etc.) and write `~/.gemini/config/rules/pstack-models.md`.
2. Either select the bundled **`poteto`** primary agent (App agent selector or `agy --agent poteto`) for persistent `poteto-mode` across every turn, or start a task with `/poteto-mode <your goal and verifiable check>`.
3. Run `/poteto-help` anytime to pick the right skill, playbook, or built-in Antigravity command.

## What's Inside

- **`poteto` Primary Agent + `/poteto-mode` (22 Playbooks)**: Matches your task to a structured playbook (`feature`, `bug-fix`, `hillclimb`, `refactoring`, `visual-parity`, `shipping`, and more) and tracks progress with `update_steps`.
- **24 Engineering Principles**: One-rule skills (`principle-*`) that `poteto-mode` cites and enforces—steer mid-task by naming them directly (e.g., *"apply prove it works"*, *"use subtract before you add"*).
- **35 Standalone Skills**: `/architect`, `/arena`, `/pstack-swarm`, `/interrogate`, `/blast-radius`, `/tdd`, `/create-verification-skill`, `/create-formal-verification-skill`, `/statechart`, `/in-your-own-words`, `/reframe`, `/how`, `/why`, `/teach`, `/deslop`, `/unslop`, `/no-comments`, `/no-prose`, `/correct`, `/ketchup`, `/ketchup-video`, `/setup-pstack`, `/poteto-help`, and more.
- **3 Native Agents**: `poteto` (persistent `mainAgent: true` coordinator), `poteto-agent` (delegate with full MCP access + `worker.md` + Principles index), and `comment-sicko` (fresh comment stripper for `/no-comments`).
- **User-Global Model Config (`~/.gemini/config/rules/pstack-models.md`)**: Controls per-role Antigravity models outside the plugin directory so plugin updates never wipe your setup.

## Working with Antigravity Features

- **Named models & diversity:** `invoke_subagent` dispatches exact Antigravity models (`Gemini Neon (High)`, `Gemini Carbon (High)`, `Gemini Helium (High)`), giving real cross-family Gemini review panels and fast parallel workers (`run_workflow` maps to its documented tiers `"inherit"`, `"pro"`, `"flash"`, and `"flash_lite"`).
- **3-way cleanup before shipping:** `/deslop` (code diff, vendored MIT) → `/unslop` (prose/docs) → `/no-comments` (`comment-sicko`).
- **Project-scoped transcripts:** `project-conversations.sh` queries `ConversationService/ListConversations` on `$ANTIGRAVITY_PROJECT_ID` so `/recall`, `/automate-me`, and `worktree-audit.sh` stay scoped to the active project and auto-protect pinned/running chats.
- **Native companions:** `/btw` for side questions, `Fork in New Git Worktree` for design forks, `generative_ui` & Artifacts (`RequestFeedback: true` on `multi-phase-plan` & `/reflect`), `/goal` / `schedule` / standalone `/automation`, `run_workflow`, and native `/swarm` (for CLI/library repos without MCP/browser needs).

*Based on Lauren Tan's (`@poteto`) `pstack` v0.15.51 (plus vendored MIT `deslop`).*
