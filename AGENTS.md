# AGENTS.md

This repository stores reusable, composable skills for Claude Code and other AI coding agents. Agent guidance follows the [AGENTS.md standard](https://agents.md); skill format follows the [Agent Skills standard](https://agentskills.io), and the skills ship as a native Claude Code plugin. The main tasks here are creating, updating, and composing skills.

## Structure

- Skills live under `.agents/skills/<skill-name>/`, one directory per skill, each with a required `SKILL.md` and optional `scripts/`, `references/`, and `assets/`. Agents running in this repository discover them there automatically.
- `.claude/skills` is a symlink to `.agents/skills/` for standalone Claude Code use.
- `.claude-plugin/plugin.json` is the plugin manifest. It sets no `version`, so every push to `main` is a new plugin version.

## Plugin Installation

Skills are available under the `hax-yax` namespace (e.g., `/hax-yax:upsert-plan`) when installed via the Claude Code plugin, or directly (e.g., `/upsert-plan`) when running within this repository.

## Available Skills

Each `SKILL.md` says when to use its skill. `README.md` keeps the human-facing list.

## Changing Skills

Use `upsert-skill` (`/upsert-skill`) for every skill change, including small edits, since it bumps `metadata.version` and adds the `CHANGELOG.md` entry that each change needs. For the format rules, naming constraints, and a worked example, read `.agents/skills/upsert-skill/references/skill-format.md`.

## Validation

This repo has no build, test, or lint commands. To check a skill change, run `/review-skill <name>` on the changed skill, and run `/audit-skills` when you add, rename, or remove a skill.

## Git Workflow

- Default branch: `main`
- Feature branches: `<author>/<short-description>` or `claude/<task-slug>`
- **PR workflow**: When a PR is the goal, always create a feature branch first — never commit directly to `main` and open a PR from there. Branch, commit, push the branch, then `gh pr create`.
- Commit messages: [Conventional Commits](https://www.conventionalcommits.org) format — `<type>[optional scope]: <description>` — where description is lowercase imperative mood with no trailing period
  - Valid types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
  - Scope (optional): the skill name, `skills` for changes across several skills, or `plugin` for the manifest
  - Examples:
    - `fix(upsert-plan): apply review-skill findings`
    - `feat(skills): render attribution lines as github callouts`
    - `fix(plugin): drop pinned version so installs track commits`
    - `docs: add changelog entry for create-commit v1.6`
- PR titles use the same Conventional Commits format, since squash merges use the title as the commit message on `main`
- Do not force-push to `main`

## Worktree Awareness

When running inside a git worktree (secondary working tree), scope all file operations to the current worktree root.

- **Resolve the root** with `git rev-parse --show-toplevel`; never navigate above it
- **"Repo root"** in any skill instruction means the current worktree root, not the main working tree
- **Detect secondary worktrees** by comparing `git rev-parse --show-toplevel` with the first path in `git worktree list`; if they differ, you are in a secondary worktree and must stay within it
- **Changes committed** in a secondary worktree are isolated to that worktree's branch — do not stage or commit files from outside it

## Code Style & Conventions

- Markdown: ATX headings (`#`), fenced code blocks with language tags
- Frontmatter: YAML, delimited by `---`
- One skill per directory; do not bundle unrelated tasks
- Scripts should be self-contained or clearly document their dependencies

## Security

- Never commit secrets, tokens, or credentials
- Skills that touch external services must document required environment variables in their `SKILL.md`
- Do not add skills that perform destructive operations without explicit confirmation steps

## Environment

The following CLI tools are required for full functionality:

- `gh`: GitHub CLI, used by `upsert-plan`, `implement-plan`, `review-pr`, and `post-to-github` for issues, PRs, comments, and `gh api` calls
