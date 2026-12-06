#!/usr/bin/env python3
"""Re-apply repeatable Antigravity fork patches and audit plugin consistency.

Idempotent: running it twice changes nothing. Run from the repo root:
    python3 tools/apply-antigravity.py
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys

VERSION_SUFFIX = "-agy.2"
ROOT = pathlib.Path(__file__).resolve().parent.parent

VALID_TIERS = {"inherit", "pro", "flash", "flash_lite"}

TEXT_SUBS = [
    ("~/.cursor/rules/pstack-models.mdc", "~/.gemini/config/plugins/pstack/rules/AGENTS.md"),
    (".cursor/skills/", ".agents/skills/"),
    ("../../skills/swarm/SKILL.md", "../../skills/pstack-swarm/SKILL.md"),
]

STALE_PATTERNS = re.compile(
    r"agy -p|agy-reviewer-settings|pstack-wt-|agy models|claude-opus-5-5|swarm\{action:|In a Cursor chat|/add-plugin pstack|cursor-team-kit|inherit-parent|make-bot-ui|automations/benny|/loop\\b|\\bdeslop\\b"
)
LINK_RX = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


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


def audit() -> int:
    errors = 0

    rules_path = ROOT / "rules" / "AGENTS.md"
    for idx, line in enumerate(rules_path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            print(f"ERROR rules/AGENTS.md:{idx}: invalid line: {stripped}")
            errors += 1
            continue
        _, raw_vals = stripped.split(":", 1)
        vals = [v.strip() for v in raw_vals.split(",") if v.strip()]
        bad = [v for v in vals if v not in VALID_TIERS]
        if bad or not vals:
            print(f"ERROR rules/AGENTS.md:{idx}: invalid tier(s) {bad} (expected subset of {sorted(VALID_TIERS)})")
            errors += 1

    for dirpath, _, filenames in os.walk(ROOT):
        if ".git" in dirpath.split(os.sep) or "corpus" in dirpath or "node_modules" in dirpath:
            continue
        for fn in sorted(filenames):
            if not fn.endswith(".md"):
                continue
            p = pathlib.Path(dirpath) / fn
            rel = p.relative_to(ROOT)
            if rel.name != "MAINTAINING.md" and rel.parts[:2] != ("docs", "harness"):
                patch_text(p)
            text = p.read_text(encoding="utf-8", errors="replace")
            for i, line in enumerate(text.splitlines(), 1):
                if rel.name != "MAINTAINING.md" and STALE_PATTERNS.search(line):
                    print(f"ERROR stale ref {rel}:{i}: {line.strip()}")
                    errors += 1
                for _, target in LINK_RX.findall(line):
                    if target.startswith(("http://", "https://", "#", "mailto:", "file://")):
                        continue
                    clean = target.split("#")[0]
                    if not clean:
                        continue
                    if not (p.parent / clean).resolve().exists():
                        print(f"ERROR broken link {rel}:{i} -> {target}")
                        errors += 1

    return errors


def main() -> int:
    version = update_manifest_version()
    errors = audit()
    if errors:
        print(f"FAILED: {errors} issue(s) found.")
        return 1
    print(f"OK: pstack {version} — 0 stale refs, 0 broken links, valid tiers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
