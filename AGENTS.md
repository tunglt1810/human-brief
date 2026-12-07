# Repository Guidelines

This repository hosts the `human-brief` Agent Skill following the [Agent Skills specification](https://agentskills.io/specification).

## Rules

- The skill source of truth lives at `skills/human-brief/SKILL.md`. Do not rename or move `skills/human-brief/`.
- Keep `skills/human-brief/SKILL.md` under 500 lines, keep `description` under 1024 characters, and use only standard Agent Skills frontmatter keys (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`).
- Keep repository documentation (`README.md`, `AGENTS.md`, manifests, scripts) in English. Preserve the skill's bilingual English and Vietnamese triggers, examples, `references/ai-tells.md` tables, and `evals/evals.json` test cases.
- Do not commit macOS metadata (`.DS_Store`, `._*`, `__MACOSX/`) or temporary eval workspaces.
- Run `python3 scripts/validate.py` after any edit and ensure it exits 0.
