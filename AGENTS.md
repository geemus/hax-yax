# AGENTS.md

This repository stores reusable, composable skills for Claude Code and other AI coding agents. Agent guidance follows the [AGENTS.md standard](https://agents.md); skill format follows the [Agent Skills standard](https://agentskills.io), and the skills ship as a native Claude Code plugin. The main tasks here are creating, updating, and composing skills.

## Structure

- Skills live under `.agents/skills/<skill-name>/`, one directory per skill, each with a required `SKILL.md` and optional `scripts/`, `references/`, and `assets/`. Agents running in this repository discover them there automatically.
- `.claude/skills` is a symlink to `.agents/skills/` for standalone Claude Code use.
- `.claude-plugin/plugin.json` is the plugin manifest. It sets no `version`, so every push to `main` is a new plugin version.

## Plugin Installation

When working here, use the unprefixed form (`/upsert-plan`), which runs this checkout's copy. `/hax-yax:upsert-plan` runs the installed plugin's copy, which doesn't include your edits.

## Changing Skills

Use `upsert-skill` (`/upsert-skill`) for every skill change, including small edits, since it handles the version bump, `CHANGELOG.md`, and `README.md` updates that are easy to miss.

For the format rules, naming constraints, and a worked example, read `.agents/skills/upsert-skill/references/skill-format.md`. Read the Conventions section of `skill-format.md` before any skill change. It covers topics such as scripts, environment variables, and confirmation steps for destructive operations (not a complete list).

Skills run in other repositories, so each must work without this file. Put guidance a skill needs in its own directory.

## Validation

This repo has no build, test, or lint commands. To check a skill change, run `/review-skill <name>` on the changed skill, and run `/audit-skills` when you add, rename, or remove a skill.

## Git Workflow

- Default branch: `main`
- Feature branches: `<author>/<short-description>` or `claude/<task-slug>`
- Always work on a feature branch and open a PR, even for small changes, since every push to `main` ships to plugin users. Create the branch before running a skill that commits, such as `upsert-skill` or `audit-skills`.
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

In a git worktree, "repo root" means `git rev-parse --show-toplevel`, not the main checkout. Don't edit, stage, or commit files in the main checkout or another session's worktree, since other work may be in progress there. Reading files elsewhere and using a temporary worktree that a skill creates are fine.

## Security

- Never commit secrets, tokens, or credentials
- Use `post-to-github` for issue and PR comments, and get approval before posting. The checked-in settings pre-approve `gh`, so no permission prompt will stop a mistake.

## Environment

Skills that work with issues and PRs need the `gh` CLI, installed and authenticated.

The script bundled with `review-session` needs Python 3 and only its standard library.
