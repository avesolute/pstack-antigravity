---
name: poteto-help
description: Guides users through pstack setup, /poteto-mode, and picking the skill, playbook, or principle for a task in Antigravity. Type /poteto-help with a question.
disable-model-invocation: true
---

# Poteto help

Answer the user's question about pstack, hand them a prompt they can send, and link the file the answer came from. For a help question, don't start the work. The user asked how, and a pstack run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use pstack to fix this bug", is not a help question. Read [`poteto-mode`](../poteto-mode/SKILL.md) and do the work under it.

This file maps questions to the skills and guide pages that hold the answers. Those files own the details. Read the file you route to before you quote it, and trust it when it disagrees with this map. Local files live in `~/.gemini/config/plugins/pstack/`.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a PR?", goes straight to its section. If the need is still unclear, ask one multiple-choice question with `ask_question` using these options, then answer only the section they pick:

- Get set up
- Start a task with `/poteto-mode`
- Pick a skill for a situation
- Fix a run that went wrong
- Make pstack my own

Check the state that changes the answer, and mention it only when it does:

- Missing `~/.gemini/config/rules/pstack-models.md` means `/setup-pstack` hasn't been customized yet, so every role uses the plugin default (`inherit` for code/judgment, `Gemini Neon (High), Gemini Carbon (High)` for panels, `Gemini Carbon (High), Gemini Neon (High)` for cross-judge, `Gemini Helium (High)` for workers).
- No `.agents/skills/verify-*/` skill or other app harness in the project means agents have no scripted way to drive the app. Mention `/create-verification-skill` when the question is about proving a change works.
- No formal verification skill in the project means no property is checked past what tests reach. Mention `/create-formal-verification-skill` when the question is about a race, an invariant, or another case tests rarely hit. When one exists and the code it covers changed after the commit it records as last in sync, mention `/maintain-formal-verification-skill` if the question touches that code.

When the user is new or asks about setup or cost, ask whether they want to configure model tiers and a reasoning budget now with `/setup-pstack`.

## Get set up

1. Confirm `pstack` is enabled in Antigravity's Customizations UI (`~/.gemini/config/plugins/pstack/`).
2. Run [`/setup-pstack`](../setup-pstack/SKILL.md). It inspects the live `invoke_subagent` `Model` enum (plus `agy models` and `agy usage --json`), asks for a preset (`inherit-first`, `large`, `medium`, or `small`), maps exact Antigravity models (`Gemini Neon (High)`, `Gemini Carbon (High)`, `Gemini Helium (High)`, `inherit`, etc.) to each role, and writes `~/.gemini/config/rules/pstack-models.md`. The updated rule applies to new sessions. Then it offers once each to generate a verification skill and a formal verification skill for the project, unless the project already has one.
3. Start a real task with `/poteto-mode`, a goal, and a check that can pass or fail—or select the bundled **`poteto`** primary agent (App agent selector or `agy --agent poteto`) to keep `poteto-mode` active across every turn.

Installing changes nothing until the user invokes a skill or selects the `poteto` agent. Only `/setup-pstack` loads automatically from the user's words. The [README](../../README.md) and [guide page 1](../../docs/guide/01-setup.md) have the details. Offer to word their first prompt with them, per [`references/prompting.md`](references/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. pstack spends extra tokens on subagents and review panels. Rerun `/setup-pstack` and pick `medium` or `small` (`Gemini Helium (High)`). A role set to `inherit` runs on the chat's active model. A shorter panel list in `~/.gemini/config/rules/pstack-models.md` runs fewer subagents, one for each entry. Save `/poteto-mode` for work that needs rigor.

## Start a task with `/poteto-mode`

`/poteto-mode` matches the task to a playbook, tracks its steps with `update_steps`, and runs the other skills as the steps need them. A good prompt states the goal and how to tell it's done. It doesn't list skills, because a hand-written sequence tends to drop or reorder steps the playbook would keep. Read [`references/prompting.md`](references/prompting.md) before you help word one. [Guide page 2](../../docs/guide/02-poteto-mode.md) has examples.

Start each new task with `/poteto-mode` (or say "new task" mid-chat to match a fresh playbook). `/poteto-mode` spawns `TypeName: "poteto-agent"` via `invoke_subagent` for delegated coding tasks.

## Pick a skill

The default answer is `/poteto-mode`, which runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | [`/poteto-mode`](../poteto-mode/SKILL.md) |
| Check that the agent understood their goal and the problem before it starts | [`/in-your-own-words`](../in-your-own-words/SKILL.md) |
| Get a prompt rewritten deeper, not bigger, before sending it | [`/sharpen`](../sharpen/SKILL.md) |
| Learn the expert words for what they're building and refine their description | [`/reframe`](../reframe/SKILL.md) |
| Know how code works now, or where new code should live | [`/how`](../how/SKILL.md) |
| Know why code is shaped this way, or where a number came from | [`/why`](../why/SKILL.md) |
| Understand a change or subsystem, explained plainly | [`/teach`](../teach/SKILL.md) |
| Catch up on their own recent work on a topic | [`/recall`](../recall/SKILL.md) |
| Catch up on what changed in this chat since their last message | [`/ketchup`](../ketchup/SKILL.md) |
| Catch up like `/ketchup`, in a short subtitled video of slides | [`/ketchup-video`](../ketchup-video/SKILL.md) |
| Know what a small diff could break outside itself | [`/blast-radius`](../blast-radius/SKILL.md) |
| Settle types and module shape before code that crosses a function boundary | [`/architect`](../architect/SKILL.md) |
| Get several attempts at one brief, merged into the best one | [`/arena`](../arena/SKILL.md) |
| Run parallel pstack checks over slices, or race workers in isolated workspaces | [`/pstack-swarm`](../pstack-swarm/SKILL.md) |
| Have different subagent tiers review a diff and try to break it | [`/interrogate`](../interrogate/SKILL.md) |
| Fix a bug test-first when a cheap local test exists | [`/tdd`](../tdd/SKILL.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`/typescript-best-practices`](../typescript-best-practices/SKILL.md) |
| Clean AI code slop out of the branch diff before commit | [`/deslop`](../deslop/SKILL.md) |
| Strip comments before review, using a reviewer that didn't write them | [`/no-comments`](../no-comments/SKILL.md) |
| Clean AI tells out of prose | [`/unslop`](../unslop/SKILL.md) |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`/technical-writing`](../technical-writing/SKILL.md) |
| Hear the last reply again in plain words | [`/bro`](../bro/SKILL.md) |
| Give agents a scripted way to drive the app and prove behavior | [`/create-verification-skill`](../create-verification-skill/SKILL.md) |
| Bring a verification skill and its feature map back in line with the app | [`/maintain-verification-skill`](../maintain-verification-skill/SKILL.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`/create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) |
| Bring a formal verification back in line after the code it covers changed | [`/maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) |
| Show a TLA+ model or a Lean 4 proof as Mermaid charts | [`/statechart`](../statechart/SKILL.md) |
| Vet a performance number before reporting or acting on it | [`/benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`/figure-it-out`](../figure-it-out/SKILL.md) |
| Keep a decision log during a run, and review it afterward | [`/show-me-your-work`](../show-me-your-work/SKILL.md) |
| Pick a model tier for each role and a reasoning budget | [`/setup-pstack`](../setup-pstack/SKILL.md) |
| Turn their own working habits into a personal mode skill | [`/automate-me`](../automate-me/SKILL.md) |
| Turn what a finished task taught into skill edits | [`/reflect`](../reflect/SKILL.md) |
| Stop agents from repeating the same mistakes in this repo | [`/correct`](../correct/SKILL.md) |
| Audit agent-facing prose, replace enforceable rules with code and checks, and prune the rest by blinded ablation | [`/no-prose`](../no-prose/SKILL.md) |
| Find their way around pstack | `/poteto-help` |

Close calls:

- `/how` explains what the code does. `/why` explains the reasons. `/teach` runs one or both and explains the result plainly.
- `/arena` gives every worker the same brief and merges the best parts. `/pstack-swarm` splits work into slices or a race and returns one report. Antigravity's built-in `/swarm` coordinates a shared message board swarm.
- `/interrogate` reviews the diff. `/blast-radius` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `/recall` rebuilds context across recent chats. `/ketchup` covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- `/figure-it-out` designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.
- `/correct` starts from recurring agent mistakes and encodes fixes. `/no-prose` audits existing docs, rules, and skills top-down and deletes prose that fails blinded ablation.

Built-in Antigravity commands that complement pstack:

- **`poteto` primary agent** (`agy --agent poteto` or App agent picker) for persistent `poteto-mode` across every turn.
- `/btw` for read-only side questions mid-run without polluting context or derailing a playbook.
- `Fork in New Git Worktree` for interactive side-by-side design branches with uncommitted changes copied.
- `@conversation:<query>` to pull in one specific prior conversation directly, and `/compact <what to keep>` to reclaim context.
- `/plan` and `/grill-me` for interactive planning and design interviews before code.
- `/goal` for single-task unattended finish-condition loops, `/schedule` (`schedule` tool) for in-chat timers/heartbeats, and `/automation` for recurring standalone upkeep (`~/.gemini/config/sidecars/`).
- `/run-workflow` for code-driven parallel/staged Python workflows (supports `with_budget`, `tokens_used`, `trajectory`, and tiers `"inherit"`, `"pro"`, `"flash"`, `"flash_lite"`).
- `/swarm` for live collaborating workers + `@verifier` on CLI/library repos (note: native `/swarm` workers have file+shell tools only, no MCP or `browser` subagent).
- `/boost` for deep iterative reasoning on a single tough bug/algorithm, and `/teamwork` for multi-milestone standalone projects.

## Playbooks and principles

Playbooks are step lists inside `/poteto-mode`, not skills, so they have no slash command. Inside `/poteto-mode`, describing the task picks one, and these phrases name one directly:

- "babysit this pr" or "check on pr 123" runs Babysit. It drives the PR to merge-ready and stops there. It doesn't merge unless the user asks to merge, land, or ship.
- "land the stack" runs Shipping.
- "take over this branch" runs Session pickup.
- "pause safely" runs Pause safely.
- "full autopilot on this queue" runs Autopilot-full. "autopilot, don't merge" runs Autopilot-stack.
- "run the eval playbook" runs Eval.

The Playbooks section of [`poteto-mode`](../poteto-mode/SKILL.md) lists every playbook. [Guide page 6](../../docs/guide/06-verify-and-ship.md) covers opening, babysitting, and landing a PR.

For work that spans phases or stacked PRs, asking `/poteto-mode` for a plan runs the [Multi-phase plan playbook](../poteto-mode/playbooks/multi-phase-plan.md), which writes the plan and doesn't implement it. For a design question, the Prototype playbook or `/architect` settles it in code first.

Principles are one-rule skills that `/poteto-mode` reads and cites in its replies. The user rarely invokes one. They steer with the names instead, as in "apply prove it works. show me the real output." Typing `/principle-<name>` still loads one on demand. [Guide page 8](../../docs/guide/08-principles.md) lists them.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The mode stopped applying after a few turns | Select the **`poteto`** primary agent (`agy --agent poteto` or App agent picker) for persistent mode across turns, or invoke `/poteto-mode` again. |
| A question got treated as the next step of the last task | Use `/btw <question>` for mid-run side questions, or say "new task" to re-match a fresh playbook. |
| A new model choice had no effect | `~/.gemini/config/rules/pstack-models.md` updates from `/setup-pstack` apply to new sessions. Start a new conversation. |
| Runs cost more than expected | Run `/setup-pstack` and pick `medium` or `small` (`Gemini Helium (High)`), or set heavy roles to `inherit`. |
| A skill didn't load on its own | Only `/setup-pstack` loads automatically from user wording. Invoke others with `/<name>` or via `/poteto-mode`. |
| Parallel agents overwrote each other | Spawn them with `Workspace: "share"` or `"branch"` in `invoke_subagent`. |
| An overnight run moved but finished nothing | Give `/goal` or `schedule` a check that can pass or fail, not just a duration. See [guide page 7](../../docs/guide/07-overnight.md). |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile. That's the prove-it-works principle. |

For a run that drifts, [`references/prompting.md`](references/prompting.md) has one-line steers. [Guide page 10](../../docs/guide/10-recipes-and-pitfalls.md) has more pitfalls and the recipes worth copying.

## Make pstack my own

- [`/automate-me`](../automate-me/SKILL.md) drafts a personal mode skill from your own history, to use alongside `/poteto-mode`.
- [`/reflect`](../reflect/SKILL.md) after a session turns its lessons into skill edits you approve.
- `/poteto-mode write a skill for <workflow>` runs the authoring playbook. The eval playbook tests a skill change blind.
- Fix a misbehaving skill in its own PR, not inside the feature work where it went wrong.

[Guide page 9](../../docs/guide/09-make-it-yours.md) covers each of these.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from [`references/recipes.md`](references/recipes.md) when one fits, then the link to that file. Keep it short unless the user asked for the whole map.
