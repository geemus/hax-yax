# hax-yax

Reusable agent skills for Claude Code and other AI coding agents. Follows the [agentskills.io](https://agentskills.io) open standard and ships a native [Claude Code plugin manifest](https://docs.claude.ai/code/plugins) for one-command installation.

## Skills

| Skill | Trigger | Purpose |
|-------|---------|---------|
| `audit-skills` | `/hax-yax:audit-skills` | Produce a full health report on the skill library: structural validation per skill and cross-skill analysis covering trigger conflicts, redundancy, workflow gaps, and composition chains; auto-fixes and commits minor structural issues |
| `create-commit` | `/hax-yax:create-commit` | Stage changes safely, generate a conventional-commit message, and block secrets from being committed |
| `format-review` | applied whenever producing review findings | Format review feedback on code, pull requests, plans, skills, or documents using the Conventional Comments standard; also holds the summary and recommendation rules the review skills share |
| `implement-plan` | `/hax-yax:implement-plan` | Fetch a structured plan from a GitHub issue and orchestrate the full delivery workflow: step through unchecked tasks in dependency order, commit, review, validate, and open a PR |
| `post-to-github` | `/hax-yax:post-to-github` | Draft, get approval for, and post comments, replies, and issue bodies under the user's name, starting each with an attribution callout |
| `refine-prose` | `/hax-yax:refine-prose` | Polish drafted prose for clarity, conciseness, and consistent voice before presenting or posting |
| `review-agents-md` | `/hax-yax:review-agents-md` | Audit AGENTS.md and equivalent agent instruction files: run `review-prompt` for the general checks, then compare the file with the repository for completeness, accuracy, freshness, scope coherence, and leanness |
| `review-plan` | `/hax-yax:review-plan` | Evaluate a structured work plan across six quality dimensions: objective clarity, task actionability, dependency correctness, acceptance criteria completeness, scope appropriateness, and structural completeness |
| `review-pr` | `/hax-yax:review-pr` | Review a PR, branch, or local diff across logic, security, performance, test coverage, documentation, and agent guidance, and against the plan it implements; fix and commit findings on your own branch, or, on someone else's PR, report whether you can push and offer to push small fixes or post comments |
| `review-prompt` | `/hax-yax:review-prompt` | Review a system prompt, subagent definition, tool description, or other prompt for clarity, rationale, examples, scope, leanness, inputs, tool use and authority, output contract, and stopping and failure behavior |
| `review-session` | `/hax-yax:review-session` | Review how a finished Claude Code session went, and say where each fix belongs: prompting, a skill, project guidance, or nowhere |
| `review-skill` | `/hax-yax:review-skill` | Evaluate a skill for effectiveness: run `review-prompt` for the general checks, then add checks for trigger discoverability, composability, naming, and packaging |
| `upsert-agents-md` | `/hax-yax:upsert-agents-md` | Create or update AGENTS.md and equivalent agent instruction files by surveying the repository |
| `upsert-plan` | `/hax-yax:upsert-plan` | Create and update structured work plans as GitHub issues |
| `upsert-skill` | `/hax-yax:upsert-skill` | Manage the lifecycle of reusable agent skills stored under `.agents/skills/` |

## Installation

### Claude plugin (recommended)

Install from a local clone using `--plugin-dir`:

```sh
git clone https://github.com/geemus/hax-yax
claude --plugin-dir ./hax-yax
```

Or install directly from the repository URL once Claude Code supports remote plugin installation:

```sh
claude plugin install https://github.com/geemus/hax-yax
```

Skills are registered under the `hax-yax` namespace (e.g. `/hax-yax:upsert-plan`). Run `/help` inside Claude Code to see all available commands.

#### Updates

The plugin manifest sets no `version`, so Claude Code identifies each install by the commit it came from. Every push to `main` counts as a new version. If the plugin came from a marketplace with auto-update turned on (`/plugin` > **Marketplaces**), new commits install in the background, and `/reload-plugins` or a restart loads them. Otherwise, run `claude plugin update hax-yax@<marketplace>`.

### Standalone Claude Code use

If you already have the repository checked out and want skills available without the plugin namespace, the `.claude/skills` symlink points to `.agents/skills/` for direct discovery by Claude Code:

```sh
# From within the repository, skills load automatically.
# From another project, symlink or copy the skills directory:
ln -s /path/to/hax-yax/.agents/skills .claude/skills
```

## Repository structure

```
├── AGENTS.md                  # Agent guidance (agents.md standard)
├── CHANGELOG.md               # Version history
├── LICENSE
├── README.md                  # This file
├── .claude/
│   └── skills -> ../.agents/skills   # Symlink for standalone Claude Code use
├── .claude-plugin/
│   └── plugin.json            # Claude Code plugin manifest
└── .agents/
    └── skills/
        └── <skill-name>/      # One directory per skill
            ├── SKILL.md       # Required: YAML frontmatter + instructions
            ├── scripts/       # Optional: executable scripts
            ├── references/    # Optional: reference materials
            └── assets/        # Optional: templates and examples
```

## Contributing

Skills follow the format defined in `.agents/skills/upsert-skill/references/skill-format.md`. Use the `upsert-skill` skill (`/hax-yax:upsert-skill`) to create or update skills with guided steps and validation.

Commits follow [Conventional Commits](https://www.conventionalcommits.org): `<type>[scope]: <description>`.

## License

MIT — see [LICENSE](LICENSE).
