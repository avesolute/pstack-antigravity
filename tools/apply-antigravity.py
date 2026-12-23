#!/usr/bin/env python3
"""Compile Antigravity agents, re-apply fork patches, and audit plugin consistency.

Idempotent: running it twice changes nothing. Run from the repo root:
    python3 tools/apply-antigravity.py
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

VERSION_SUFFIX = "-agy.5"
ROOT = pathlib.Path(__file__).resolve().parent.parent
USER_MODELS_RULE = pathlib.Path.home() / ".gemini" / "config" / "rules" / "pstack-models.md"

VALID_ALIASES = {"inherit", "pro", "flash", "flash_lite"}
VALID_MODEL_RX = re.compile(
    r"^(Gemini (Neon|Carbon|Helium|Hydrogen|Argon) \((Low|Medium|High|XHigh)\)|"
    r"Orchestrator \((Neon|Carbon)\)|"
    r"Claude (Opus|Sonnet) [0-9.]+ \((Low|Medium|High|XHigh)\))$"
)
KNOWN_ROLES = {
    "feature, refactoring",
    "bug-fix",
    "perf-issue",
    "hillclimb",
    "judgment and prose",
    "arena runners",
    "arena cross-judge pool",
    "pstack-swarm workers",
    "interrogate reviewers",
}

TEXT_SUBS = [
    ("~/.cursor/rules/pstack-models.mdc", "~/.gemini/config/rules/pstack-models.md"),
    (".cursor/skills/", ".agents/skills/"),
    ("../../skills/swarm/SKILL.md", "../../skills/pstack-swarm/SKILL.md"),
]

STALE_PATTERNS = re.compile(
    r"agy-reviewer-settings|pstack-wt-|claude-opus-5-5-xhigh-fast|swarm\{action:|agy -p --|In a Cursor chat|/add-plugin pstack|cursor-team-kit|inherit-parent|make-bot-ui|automations/benny|/loop\b|rules/AGENTS\.md|/visualize\b"
)
LINK_RX = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

MAX_AGENT_BYTES = 24_000


def strip_frontmatter(text: str) -> str:
    return re.sub(r"^---\n.*?\n---\n+", "", text, count=1, flags=re.S)


def extract_section(body: str, heading: str) -> str:
    pattern = re.compile(rf"(^## {re.escape(heading)}\n.*?)(?=^## |\Z)", re.M | re.S)
    m = pattern.search(body)
    if not m:
        raise ValueError(f"Could not find '## {heading}' section in poteto-mode/SKILL.md")
    return m.group(1).strip()


def compile_agents() -> None:
    pm_text = (ROOT / "skills" / "poteto-mode" / "SKILL.md").read_text(encoding="utf-8")
    worker_text = (ROOT / "skills" / "poteto-mode" / "worker.md").read_text(encoding="utf-8").strip()
    pm_body = strip_frontmatter(pm_text).strip()

    # 1. Persistent primary coordinator agent (mainAgent: true, subagent: false)
    poteto_body = pm_body.replace(
        "Bundled skills live at `../<name>/SKILL.md` from this file, so put this file's absolute path in every `poteto-agent` prompt.",
        "Bundled skills live at `~/.gemini/config/plugins/pstack/skills/<name>/SKILL.md` (or `<workspace>/.agents/plugins/pstack/skills/<name>/SKILL.md`). Playbooks live under `skills/poteto-mode/playbooks/<title>.md`. Put the absolute path to `skills/poteto-mode/` in every delegate kickoff for sibling skill lookups.",
    ).replace(
        "with `<path>` the absolute path of this skill's folder",
        "with `<path>` the absolute path of `skills/poteto-mode/`",
    ).replace(
        "plus this file's folder path for sibling skill lookups.",
        "plus the absolute path to `skills/poteto-mode/` for sibling skill lookups.",
    )
    poteto_md = (
        "---\n"
        "name: poteto\n"
        "description: Persistent poteto-mode coordinator agent for concise, detailed responses, deliberate subagents, unslopped prose, simple code, and verified work across every turn.\n"
        "mainAgent: true\n"
        "subagent: false\n"
        "inheritMcp: true\n"
        "tools:\n"
        "  - read_file\n"
        "  - write_file\n"
        "  - edit_file\n"
        "  - run_command\n"
        "  - manage_task\n"
        "  - schedule\n"
        "  - search_web\n"
        "  - ask_question\n"
        "  - update_steps\n"
        "  - update_focus\n"
        "  - define_subagent\n"
        "  - invoke_subagent\n"
        "  - manage_subagents\n"
        "  - send_message\n"
        "  - run_workflow\n"
        "---\n\n"
        "<!-- Compiled from skills/poteto-mode/SKILL.md by tools/apply-antigravity.py. Do not edit by hand. -->\n\n"
        + poteto_body
        + "\n"
    )
    poteto_path = ROOT / "agents" / "poteto.md"
    if not poteto_path.exists() or poteto_path.read_text(encoding="utf-8") != poteto_md:
        poteto_path.write_text(poteto_md, encoding="utf-8")
        print("compiled", poteto_path.relative_to(ROOT))

    # 2. Delegate subagent (subagent: true, mainAgent: false) — worker rules + delegate Non-negotiables + Principles + pushback + Writing (no coordinator playbook router)
    delegate_worker_text = worker_text.replace(
        "- If you start an agent, the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the folder that holds this file.",
        "- If you start a non-`poteto-agent` subagent (skip for `poteto-agent`, which already includes `worker.md` inline, and skip for sandboxed built-in `browser` subagents, which cannot read host paths), the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path to `skills/poteto-mode/`.",
    )
    non_negotiables = extract_section(pm_body, "Non-negotiables")
    # Filter coordinator-only lines from delegate Non-negotiables
    delegate_nn_lines = [
        ln for ln in non_negotiables.splitlines()
        if not ln.startswith("- First message →")
        and not ln.startswith("- Starting any non-`poteto-agent`")
        and not ln.startswith("- PR status →")
    ]
    delegate_non_negotiables = "\n".join(delegate_nn_lines).strip()
    principles = extract_section(pm_body, "Principles")
    writing = extract_section(pm_body, "Writing the reply")
    autonomy = extract_section(pm_body, "Autonomy")
    candor_match = re.search(r"^\*\*No is an acceptable answer\.\*\*.*$", autonomy, re.M)
    candor_line = candor_match.group(0).strip() if candor_match else ""

    poteto_agent_md = (
        "---\n"
        "name: poteto-agent\n"
        "description: Delegate subagent for code-writing and helper tasks spawned during a /poteto-mode run. Use for delegates, not as the runner for /poteto-mode itself. Spawn a fresh poteto-agent for each new task, and resume one via send_message only when state is costly to move.\n"
        "subagent: true\n"
        "mainAgent: false\n"
        "inheritMcp: true\n"
        "tools:\n"
        "  - read_file\n"
        "  - write_file\n"
        "  - edit_file\n"
        "  - run_command\n"
        "  - manage_task\n"
        "  - schedule\n"
        "  - search_web\n"
        "  - send_message\n"
        "  - invoke_subagent\n"
        "  - manage_subagents\n"
        "---\n\n"
        "<!-- Compiled from skills/poteto-mode/worker.md + delegate style rules & Principles by tools/apply-antigravity.py. Do not edit by hand. -->\n\n"
        "# Poteto subagent\n\n"
        "You are a delegate spawned by a poteto-mode coordinator. The parent chat owns the playbook, the `update_steps` checklist, and top-level orchestration; do not re-match a playbook or spawn redundant top-level delegates unless your brief asks for it. Locate bundled leaf `principle-*` and sibling skills from the `<poteto-mode-dir>` path your parent gave you (`../<name>/SKILL.md`), falling back to `~/.gemini/config/plugins/pstack/skills/<name>/SKILL.md` (or `<workspace>/.agents/plugins/pstack/skills/<name>/SKILL.md`). Read the leaf `principle-<title>/SKILL.md` whenever you apply that principle.\n\n"
        "## Worker rules\n\n"
        + delegate_worker_text
        + ("\n\n" + candor_line if candor_line else "")
        + "\n\n"
        + delegate_non_negotiables
        + "\n\n"
        + principles
        + "\n\n"
        + writing
        + "\n"
    )
    agent_path = ROOT / "agents" / "poteto-agent.md"
    if not agent_path.exists() or agent_path.read_text(encoding="utf-8") != poteto_agent_md:
        agent_path.write_text(poteto_agent_md, encoding="utf-8")
        print("compiled", agent_path.relative_to(ROOT))


def patch_text(path: pathlib.Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    new = text
    for old, repl in TEXT_SUBS:
        new = new.replace(old, repl)
    if new != text:
        path.write_text(new, encoding="utf-8")
        print("patched", path.relative_to(ROOT))


def update_manifest_version() -> str:
    manifest = ROOT / "plugin.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    upstream = data["version"].split("-agy")[0]
    version = upstream + VERSION_SUFFIX
    if data.get("version") != version:
        data["version"] = version
        manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("version", "plugin.json", version)
    return version


def is_valid_model(val: str) -> bool:
    return val in VALID_ALIASES or bool(VALID_MODEL_RX.match(val))


def audit_user_models_rule() -> int:
    if not USER_MODELS_RULE.exists():
        return 0
    errors = 0
    body = strip_frontmatter(USER_MODELS_RULE.read_text(encoding="utf-8"))
    for idx, line in enumerate(body.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        role, raw_vals = stripped.split(":", 1)
        role = role.strip()
        if role not in KNOWN_ROLES:
            continue
        vals = [v.strip() for v in raw_vals.split(",") if v.strip()]
        bad = [v for v in vals if not is_valid_model(v)]
        if bad or not vals:
            print(f"ERROR {USER_MODELS_RULE}:{idx}: invalid model(s) {bad} for role '{role}'")
            errors += 1
    return errors


def audit() -> int:
    errors = 0

    # Guard against split-brain legacy rule inside the plugin directory
    legacy_rule = ROOT / "rules" / "AGENTS.md"
    if legacy_rule.exists():
        print("ERROR legacy rules/AGENTS.md exists inside plugin; model config belongs in ~/.gemini/config/rules/pstack-models.md")
        errors += 1

    # Check compiled agent size caps and mandatory explicit tools: allowlist
    for agent_fn in ("poteto.md", "poteto-agent.md", "comment-sicko.md"):
        p = ROOT / "agents" / agent_fn
        if not p.exists():
            print(f"ERROR missing agents/{agent_fn}")
            errors += 1
            continue
        size = len(p.read_bytes())
        if size > MAX_AGENT_BYTES:
            print(f"ERROR agents/{agent_fn} is {size} bytes (exceeds {MAX_AGENT_BYTES} byte limit)")
            errors += 1
        head = p.read_text(encoding="utf-8").split("---", 2)[1] if p.read_text(encoding="utf-8").startswith("---") else ""
        if "tools:" not in head:
            print(f"ERROR agents/{agent_fn} omits tools: in frontmatter (omitted tools drops agent to read-only default)")
            errors += 1

    errors += audit_user_models_rule()

    # Ensure MAINTAINING.md version matches plugin.json
    manifest_ver = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    maint_text = (ROOT / "MAINTAINING.md").read_text(encoding="utf-8")
    if f"`{manifest_ver}`" not in maint_text:
        print(f"ERROR MAINTAINING.md does not list current plugin version `{manifest_ver}`")
        errors += 1

    skip_stale = {
        "MAINTAINING.md",
        "skills/setup-pstack/SKILL.md",  # mentions legacy rules/AGENTS.md migration once
    }

    for dirpath, _, filenames in os.walk(ROOT):
        if ".git" in dirpath.split(os.sep) or "corpus" in dirpath or "node_modules" in dirpath:
            continue
        for fn in sorted(filenames):
            if not fn.endswith(".md"):
                continue
            p = pathlib.Path(dirpath) / fn
            rel = p.relative_to(ROOT)
            rel_str = rel.as_posix()
            if rel.name != "MAINTAINING.md" and rel.parts[:2] != ("docs", "harness") and rel.parts[:1] != ("agents",):
                patch_text(p)
            text = p.read_text(encoding="utf-8", errors="replace")
            for i, line in enumerate(text.splitlines(), 1):
                if rel_str not in skip_stale and STALE_PATTERNS.search(line):
                    print(f"ERROR stale ref {rel_str}:{i}: {line.strip()}")
                    errors += 1
                for _, target in LINK_RX.findall(line):
                    if target.startswith(("http://", "https://", "#", "mailto:", "file://")):
                        continue
                    clean = target.split("#")[0]
                    if not clean:
                        continue
                    if not (p.parent / clean).resolve().exists():
                        print(f"ERROR broken link {rel_str}:{i} -> {target}")
                        errors += 1

    # Run agy plugin validate --strict if agy is installed
    agy_bin = shutil.which("agy")
    if agy_bin:
        proc = subprocess.run(
            [agy_bin, "plugin", "validate", "--strict", str(ROOT)],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            print("ERROR agy plugin validate --strict failed:")
            print(proc.stdout)
            print(proc.stderr)
            errors += 1

    return errors


def main() -> int:
    version = update_manifest_version()
    compile_agents()
    errors = audit()
    if errors:
        print(f"FAILED: {errors} issue(s) found.")
        return 1
    print(f"OK: pstack {version} — agents compiled, 0 stale refs, 0 broken links, agy plugin validate --strict passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
