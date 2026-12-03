# pstack Model Configuration

# Per-role Antigravity `invoke_subagent` model tiers. One line per role. Delete a line to fall back to the skill default.
# Valid tiers: `inherit` (matches your chat dropdown), `pro`, `flash`, `flash_lite`.
# Managed by `/setup-pstack`.
# preset: inherit-first
feature, refactoring: inherit
bug-fix: inherit
perf-issue: inherit
hillclimb: inherit
judgment and prose: inherit
arena runners: pro, inherit
arena cross-judge pool: pro, inherit
pstack-swarm workers: flash
interrogate reviewers: pro, inherit
