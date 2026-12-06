# pstack

If you want to go fast, go deep first. `pstack` brings rigorous engineering workflows, playbooks, principles, and subagent patterns to Antigravity so you write less, higher-quality, verified code.

## Quick Start

1. Run `/setup-pstack` to configure subagent model tiers (`inherit`, `pro`, `flash`, `flash_lite`) in `rules/AGENTS.md`.
2. Start an engineering task with `/poteto-mode <your goal and verifiable check>`.
3. Run `/poteto-help` anytime to pick the right skill or playbook.

## What's Inside

- **`/poteto-mode` + 22 Playbooks**: Matches your task to a structured playbook (`feature`, `bug-fix`, `hillclimb`, `refactoring`, `visual-parity`, `shipping`, and more) and tracks progress with `update_steps`.
- **24 Engineering Principles**: One-rule skills (`principle-*`) that `/poteto-mode` cites and enforces—steer mid-task by naming them directly (e.g., *"apply prove it works"*, *"use subtract before you add"*).
- **34 Standalone Skills**: `/architect`, `/arena`, `/pstack-swarm`, `/blast-radius`, `/tdd`, `/create-verification-skill`, `/create-formal-verification-skill`, `/statechart`, `/in-your-own-words`, `/reframe`, `/how`, `/why`, `/teach`, `/unslop`, `/no-comments`, `/no-prose`, `/correct`, `/ketchup-video`, `/setup-pstack`, `/poteto-help`, and more.
- **2 Native Subagents**: `poteto-agent` (playbook delegate) and `comment-sicko` (comment stripper for `/no-comments`).
- **Model Config (`rules/AGENTS.md`)**: Controls which Antigravity subagent tier (`inherit`, `pro`, `flash`, `flash_lite`) runs each role.

## Working with Antigravity Features

- **`/poteto-mode`** delegates coding steps via `invoke_subagent` (`TypeName: "poteto-agent"`), verifies UI via the `browser` subagent or `chrome-devtools` MCP, and uses `schedule` / `/goal` for long runs.
- **`/pstack-swarm`** runs fast, one-shot parallel fan-outs (`flash` by default) and returns a single report table. Use Antigravity's built-in **`/swarm`** when workers need a shared message board to collaborate live (point workers at `skills/poteto-mode/worker.md` to keep `pstack` discipline).

*Based on Lauren Tan's (`@poteto`) `pstack` v0.15.51.*
