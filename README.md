# human-brief

[![skills.sh](https://skills.sh/b/tunglt1810/human-brief)](https://skills.sh/tunglt1810/human-brief)

An Agent Skill that writes and rewrites text so it is short, clear, and sounds like a person wrote it. It works in English and Vietnamese, sitting between padded AI prose and hard-to-read shorthand.

## Before and after

AI draft (150 words):

> In today's fast-paced digital landscape, observability has become a pivotal cornerstone of modern engineering. We are thrilled to announce that our team has embarked on a transformative journey to revamp our logging infrastructure. Not because our old system was broken, but because we wanted to unlock new possibilities. By leveraging OpenTelemetry, we have seamlessly migrated 42 services in just 6 weeks. The result? A staggering 38% reduction in log storage costs and p95 query latency that dropped from 4.2s to 900ms. This is a testament to our team's meticulous planning, robust collaboration, and innovative spirit. Furthermore, engineers can now trace requests across services end-to-end. Moreover, on-call incidents related to missing logs fell from 11 per month to 2. In conclusion, this initiative underscores our unwavering commitment to engineering excellence. Stay tuned for more exciting updates!

With `human-brief` (50 words):

> We migrated 42 services to OpenTelemetry in 6 weeks. The old system wasn't broken. After the move:
>
> - Log storage costs dropped 38%.
> - p95 query latency fell from 4.2s to 900ms.
> - Engineers can trace requests across services end-to-end.
> - On-call incidents from missing logs dropped from 11 to 2 per month.

Every number and claim stays intact. The filler, buzzwords, and closing hype are gone.

## Install

### Agent Skills CLI (recommended)

Works with Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode, and other [Agent Skills](https://agentskills.io)-compatible tools:

```bash
# Install into the current project
npx skills add tunglt1810/human-brief

# Install globally across projects
npx skills add tunglt1810/human-brief -g

# Install for a specific agent
npx skills add tunglt1810/human-brief -g -a claude-code
```

### Claude Code plugin marketplace

```text
/plugin marketplace add tunglt1810/human-brief
/plugin install human-brief@human-brief
```

### Manual install

Copy `skills/human-brief/` into your agent's skills directory (for example, `.agents/skills/human-brief`, `.claude/skills/human-brief`, or `~/.claude/skills/human-brief` for global use).

## Usage

### Reply mode

Ask the assistant to use `human-brief` (or invoke `/human-brief`) so every reply in the session stays short and direct. Say `stop human-brief` or `normal mode` to switch back.

### Rewrite mode

Paste an email, Slack message, announcement, README, PR description, postmortem, blog post, or LinkedIn post and ask to shorten or humanize it. The skill keeps every fact, number, name, and position, and returns copy-ready text with no preamble.

If the source contains a factual error (such as a date that does not match its weekday), the skill adds one short note below the rewrite.

### When not to use it

Skip this skill for translation, ASD-STE100 rewrites, token-saving caveman mode, commit messages, long specs, proofreading only, or poetry.

## Repository layout

```text
.
├── .claude-plugin/
│   ├── marketplace.json           # Claude Code marketplace catalog
│   └── plugin.json                # Claude Code plugin manifest
├── .github/
│   └── workflows/
│       └── validate.yml           # CI validation workflow
├── scripts/
│   └── validate.py                # Skill, eval, manifest, and hygiene validator
├── skills/
│   └── human-brief/
│       ├── SKILL.md               # Core skill instructions
│       ├── evals/
│       │   └── evals.json         # Evaluation prompts and expectations
│       └── references/
│           └── ai-tells.md        # English and Vietnamese AI-tell catalog
├── AGENTS.md                      # Instructions for coding agents
├── LICENSE                        # MIT License
└── README.md                      # Repository documentation
```

## Validation

Run the local validator with Python 3:

```bash
python3 scripts/validate.py
```

## License

[MIT](LICENSE)
