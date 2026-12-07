# human-brief

[![skills.sh](https://skills.sh/b/tunglt1810/human-brief)](https://skills.sh/tunglt1810/human-brief)

`human-brief` is an [Agent Skill](https://agentskills.io) that writes and rewrites short, plain English and Vietnamese. It cuts AI filler without dropping into hard-to-read shorthand.

## Before and after

AI draft (135 words):

> In today's fast-paced digital landscape, observability has become a pivotal cornerstone of modern engineering. We are thrilled to announce that our team has embarked on a transformative journey to revamp our logging infrastructure. Not because our old system was broken, but because we wanted to unlock new possibilities. By leveraging OpenTelemetry, we have seamlessly migrated 42 services in just 6 weeks. The result? A staggering 38% reduction in log storage costs and p95 query latency that dropped from 4.2s to 900ms. This is a testament to our team's meticulous planning, robust collaboration, and innovative spirit. Furthermore, engineers can now trace requests across services end-to-end. Moreover, on-call incidents related to missing logs fell from 11 per month to 2. In conclusion, this initiative underscores our unwavering commitment to engineering excellence. Stay tuned for more exciting updates!

With `human-brief` (49 words):

> We migrated 42 services to OpenTelemetry in 6 weeks. The old system wasn't broken. After the move:
>
> - Log storage costs dropped 38%.
> - p95 query latency fell from 4.2s to 900ms.
> - Engineers can trace requests across services end-to-end.
> - On-call incidents from missing logs dropped from 11 to 2 per month.

## Install

Use the skills CLI (works with Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode, and other Agent Skills tools):

```bash
# Current project
npx skills add tunglt1810/human-brief

# Global
npx skills add tunglt1810/human-brief -g

# Specific agent
npx skills add tunglt1810/human-brief -g -a claude-code
```

In Claude Code, you can also install it as a plugin:

```text
/plugin marketplace add tunglt1810/human-brief
/plugin install human-brief@human-brief
```

For manual install, copy `skills/human-brief/` into `.agents/skills/human-brief`, `.claude/skills/human-brief`, or `~/.claude/skills/human-brief`.

## Usage

- **Reply mode**: ask the assistant to use `human-brief` (or run `/human-brief`) for brief replies all session. Say `stop human-brief` or `normal mode` to stop.
- **Rewrite mode**: paste an email, Slack message, announcement, README, PR description, postmortem, blog post, or LinkedIn post and ask to shorten or humanize it. The output is copy-ready and keeps every fact, number, name, and position. If the source has a factual error, such as a wrong weekday for a date, it adds one short note at the end.
- **Skip it for**: translation, ASD-STE100 rewrites, token-saving caveman mode, commit messages, long specs, proofreading only, or poetry.

## Files and validation

- `skills/human-brief/SKILL.md`: core rules and examples.
- `skills/human-brief/references/ai-tells.md`: English and Vietnamese AI tells.
- `skills/human-brief/evals/evals.json`: evaluation prompts and checks.
- `.claude-plugin/`: `plugin.json` and `marketplace.json` manifests.
- `scripts/validate.py` and `.github/workflows/validate.yml`: local and CI checks.
- `AGENTS.md`: rules for coding agents working in this repo.

Validate locally:

```bash
python3 scripts/validate.py
```

## License

[MIT](LICENSE)
