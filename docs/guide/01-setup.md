# Set up pstack

In this page you verify the plugin is installed, pick which model tiers pstack uses, and run your first task. Setup is one command plus a short conversation.

## Install the plugin

Clone or enable `pstack` in `~/.gemini/config/plugins/pstack/` and confirm it is enabled in Antigravity's Plugins Manager. See [Architecture](../harness/antigravity.md) for how tools, worktrees, and paths are wired.

## Pick your model tiers

Run:

```text
/setup-pstack
```

[`/setup-pstack`](../../skills/setup-pstack/SKILL.md) detects your live `invoke_subagent` models (plus `agy models` and `agy usage --json`), lets you pick a preset, shows every role (code delegates, judgment, review panels, parallel workers), and writes `~/.gemini/config/rules/pstack-models.md`, a user-global `trigger: always_on` rule outside the plugin directory so updates never overwrite your choices.

Roles accept exact Antigravity display names (`Gemini Neon (High)`, `Gemini Neon (XHigh)`, `Gemini Carbon (High)`, `Gemini Helium (High)`, etc.) or the four aliases (`inherit`, `pro`, `flash`, `flash_lite`):

- **`inherit-first` (default):** `inherit` (follows your chat model) for coding, prose, and judgment; `Gemini Neon (High), Gemini Carbon (High)` for `/interrogate` and `/arena`; `Gemini Carbon (High), Gemini Neon (High)` for `arena cross-judge pool`; `Gemini Helium (High)` for `/pstack-swarm` workers.
- **`large`:** `Gemini Neon (XHigh)` for coding, prose, and judgment; `Gemini Neon (XHigh), Gemini Carbon (High)` for panels; `Gemini Helium (High)` for workers.
- **`medium`:** `Gemini Neon (High)` for coding, prose, and judgment; `Gemini Neon (High), Gemini Carbon (High)` for panels; `Gemini Helium (High)` for workers.
- **`small`:** `Gemini Helium (High)` default across roles; `Gemini Helium (High), Gemini Carbon (Medium)` for panels.

You only override what you care about. A role with no line in `~/.gemini/config/rules/pstack-models.md` keeps the skill's default. To restore a default, delete that role's line. For a panel role the value is a comma-separated list, and one subagent runs per entry, so the list length sets the panel size.

For persistent `poteto-mode` across every turn (like Cursor's Custom Mode), select the bundled **`poteto`** primary agent in the Antigravity App agent selector or run `agy --agent poteto` in the CLI.

## Accept the verification offers, or don't

At the end of setup, `/setup-pstack` looks for a way to prove app behavior in your project, either a `verify-*` skill or an existing harness. If it finds neither, it offers once to generate one with [`/create-verification-skill`](../../skills/create-verification-skill/SKILL.md).

Say yes and it writes `.agents/skills/verify-<app>/`, a project-local skill that teaches agents to drive your app the way a user does. It proves the skill works once before handing it over. Say no and setup moves on. You can run `/create-verification-skill` yourself any time. [Verify and ship](./06-verify-and-ship.md#create-a-project-verification-skill) covers it in depth.

If you're new to pstack, say yes. An agent that can check its own work keeps going until the check passes. An agent that can't hands every result back to you to check by hand. Of everything in this guide, the verification skill pays off the most.

Then setup offers once to generate a formal verification skill with [`/create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), unless the project already has one. Tests check the cases someone thought to write. A formal verification skill checks one key property of your code, such as "a job never runs twice at once", in every case within a stated scope. Say yes when your code has concurrency, retries, a state machine, or a parser, where a bug is costly and tests rarely reach the case that breaks. Otherwise say no, and run it later if that changes. [Verify and ship](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill) covers it.

After setup, start a new chat. The updated rule applies to new sessions.

## Keep the cost in check

pstack spends extra tokens on subagents and review panels. That's the price of the rigor. To spend fewer:

- Rerun `/setup-pstack` and pick `medium` or `small` (`Gemini Helium (High)`).
- Set roles to `inherit` so they follow your chat's own model.
- Shorten a panel list. Each entry runs one subagent.
- Save `/poteto-mode` for work that needs rigor. A small, obvious edit doesn't.

## Run your first task

Pick something real but small, and describe it the way you'd describe it to a colleague:

```text
/poteto-mode add a --json flag to this command. text output stays byte-identical. verify both.
```

Watch the step checklist (`update_steps`). Its first items are the matched playbook's steps copied in—the Feature playbook for this prompt. From here you can type normal follow-ups, or invoke `/poteto-mode` again whenever you start a new task.
