---
name: upsert-agents-md
description: >
  Creates or updates agent instruction files (AGENTS.md, CLAUDE.md, Copilot
  instructions, Cursor rules) by surveying the repository and generating
  accurate, current, agent-friendly guidance. Use when the user wants to
  generate, create, write, update, refresh, or regenerate an AGENTS.md,
  CLAUDE.md, .github/copilot-instructions.md, or .cursorrules for a repository.
  Prefer this skill over a generic init command for these files, since it also
  updates existing files and keeps AGENTS.md as the shared source.
  TRIGGER when: user asks to create, generate, write, update, or refresh an
  AGENTS.md, CLAUDE.md, or agent instruction file.
  DO NOT TRIGGER when: user asks to review, audit, check, or evaluate an existing
  agent instruction file (use review-agents-md instead).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.6"
---

# Upsert AGENTS.md

Creates or updates agent instruction files by surveying the actual repository and generating accurate, agent-friendly guidance.

## Instructions

### 1. Determine target file and mode

Resolve the worktree root with `git rev-parse --show-toplevel`; every path below is relative to it.

**Target file** — if the user provides a filename argument (e.g. `/upsert-agents-md CLAUDE.md`), use that path. Otherwise, list files in the repository (e.g. with `Glob` or `ls`) to find agent instruction files. Common locations include the following (not a complete list):

- `AGENTS.md`, at the root or in any subdirectory (the AGENTS.md standard lets a subdirectory's file govern that subtree)
- `CLAUDE.md` (root or `.claude/CLAUDE.md`)
- `.github/copilot-instructions.md` and `.github/instructions/*.instructions.md`
- `.cursorrules` and `.cursor/rules/`

Resolve symlinks, and treat a file whose only content is an import (such as `@AGENTS.md`) as the file it imports, so each real file appears once. A `CLAUDE.md` that links to `AGENTS.md` is one file, and asking the user to choose between them wastes a turn.

- **Exactly one file found:** use it as the target.
- **Multiple distinct files found:** list each path and recommend `AGENTS.md`, since other agents' files usually point to it. Wait for the user's answer.
- **No files found:** default to `AGENTS.md` at the root.

**Mode** — if the target file exists, this is **update mode**; otherwise **create mode**.

In **update mode**, read the full contents of the existing file before continuing. Note any intentional customizations (non-standard sections, hand-written prose) to preserve them.

### 2. Survey the repository

Gather the information needed to write accurate guidance. Work through each area below.

**Repository purpose and metadata**
- Read `README.md` if it exists — extract a one-line purpose statement and any key domain details
- Check `package.json`, `pyproject.toml`, `Cargo.toml`, or equivalent for project name, version, and language

**Directory structure**
- Run `git ls-files | cut -d/ -f1-2 | sort -u` for a representative layout that skips ignored paths such as `node_modules/`
- Identify key directories: source, tests, scripts, config, docs
- Note any standard conventions (e.g. `src/`, `.agents/skills/`, `.github/`)

**Skills** *(if `.agents/skills/` exists)*
- Glob `.agents/skills/*/SKILL.md` and note where the skills live
- Check that each `SKILL.md` has a frontmatter `description`; list any that don't, since the Available Skills pointer in step 3 relies on it

**Git workflow**
- Run `git remote get-url origin` to confirm the remote
- Run `git symbolic-ref --short refs/remotes/origin/HEAD` (or `gh repo view --json defaultBranchRef`) to find the default branch; scan `git branch -a` for branch naming patterns
- Check for `CHANGELOG.md`, `.github/`, or commit-lint config

**Tooling and environment**
- Check for `package.json` scripts, `Makefile`, shell scripts in `scripts/` or `bin/`
- Identify CLI tools the agent must have: note only tools actually referenced in the repo
- Check `.env.example` or docs for required environment variables

**Security constraints**
- Note any secrets-scanning config (`.gitleaks.toml`, `.pre-commit-config.yaml`)
- Check for destructive scripts that require confirmation

**Coding conventions**
- Check for `.eslintrc`, `.prettierrc`, `ruff.toml`, `.editorconfig`, or style docs
- Note language(s), formatting rules, and test commands

### 3. Draft the agent instruction file

Produce a Markdown document with these sections. Include only sections for which you found actual content — do not add placeholder sections. In **update mode**, preserve any existing section that is not stale; replace or augment sections where the survey found newer information.

Before writing each section, decide where its content belongs using this table; step 4 prunes anything that slipped through.

| Content type | Home |
|---|---|
| How a module works, callback contracts, struct fields, type signatures | In-source documentation (docstrings, doc comments, header blocks) |
| User-facing setup, installation, and workflow | `README.md` |
| Agent decision rules — what to prefer, what to avoid, invariants to uphold | `AGENTS.md` (this file) |

#### Repository Purpose *(required)*
One short paragraph stating what the repository does and who it is for. Write for an agent, not a human reader.

#### Structure *(required)*
Name only what an agent can't learn by listing the directory: where key content lives, symlinks, generated or off-limits paths, and files whose purpose isn't clear from their names. Use a short bulleted list, or an annotated tree when nesting matters. Leave out paths whose names explain them. An agent can list the repository itself, and a full tree goes stale whenever a file is added.

#### Available Skills *(include only if `.agents/skills/` exists)*
One line saying where skills live and that each `SKILL.md` describes when to use it. Don't copy names and descriptions into a table: runtimes that support skills already load each skill's description, and a copy drifts from it and from any list in `README.md`. In update mode, replace an existing skills table with this pointer and note the change in step 6. Add a table only when the user asks for one, and then build it from each skill's frontmatter `name` and first sentence of `description`, using `/<name>` as the trigger unless the description says the skill applies automatically.

#### Git Workflow *(required)*
Cover: default branch name, feature branch naming convention, commit message format (with examples), and PR process. Be explicit — state exact formats, not vague guidance. If no conventions are found, state the default branch and say "No commit convention detected — follow existing history."

#### Code Style & Conventions *(include if conventions were found)*
List formatting rules, language-specific style constraints, and test commands. Use imperative phrasing agents can follow directly.

#### Security *(required)*
Document: secrets management rules, any off-limits destructive operations, and confirmation requirements for destructive scripts. If no constraints were found beyond standard hygiene, include a minimal section noting "Never commit secrets or credentials."

#### Environment *(include if tools or env vars are required)*
List required CLI tools and environment variables. For each, note what it is used for and where to obtain it.

Apply the `refine-prose` skill to the draft's prose. Leave code blocks, the directory tree, and tables unchanged.

### 4. Leanness pass

Walk the draft section-by-section and prune duplicated prose. For each paragraph, table, or list:

1. **Locate the canonical home.** For module behavior, callback contracts, struct fields, type signatures, or function semantics, open the relevant source file and check its in-source documentation — whichever convention the language uses (docstrings, doc comments, top-of-file headers, or equivalent). For setup, installation, or workflow narrative, check `README.md`.
2. **If the canonical home already covers it:** replace the section's prose with a one-line pointer naming the file or module — e.g. *"See `Retcon.Message` for the atom/string key contract."* or *"See `README.md` § Installation for setup."* Do not also restate the content.
3. **If the canonical home is missing or thin:** the agent instruction file is not the right place to fix that. Note the gap to the user when presenting the draft (step 6) so they can update the code docs or README, but keep this file lean.
4. **Keep what only belongs here:** agent decision rules, preferences, invariants, branch and commit conventions, and explicit do/do-not guidance — these have no other canonical home.

After this pass, every retained paragraph should answer *"what should an agent prefer, avoid, or uphold?"* rather than *"how does this module work?"*

### 5. Validate the draft

Write the draft to a scratch file outside the repository and run `review-agents-md` on it, giving the target path so it can resolve relative paths. Fix every `issue (blocking)` finding whose fix is clear. If the fix depends on a choice only the user can make, such as which of two contradictory rules is right, leave it and recommend an option in step 6. Keep every finding you don't fix, whatever its label, to show the user in step 6. Validating before approval means the user approves the exact text that gets written.

### 6. Present the draft

State whether this is **create mode** (new file) or **update mode** (file path will be updated). Show the full draft, then the findings from step 5 that you didn't fix, so the user doesn't approve a draft without knowing its open problems. Ask for confirmation before writing.

In **update mode**, also briefly describe what changed relative to the existing file: sections added, revised, or preserved.

### 7. Write the file

After confirmation, write the approved content to the target path. If the target is a symlink, write to the file it resolves to, so the link survives. In **update mode**, overwrite the existing file entirely.

### 8. Commit

Unless a calling workflow (such as `implement-plan`) manages commits itself, commit via the `create-commit` skill, suggesting `docs: add <filename>` (create mode) or `docs: update <filename>` (update mode).

## Examples

**Create or update, auto-detected:**
```
/upsert-agents-md
```
With no agent instruction file, creates `AGENTS.md`; with one, updates it.

**Update a named file:**
```
/upsert-agents-md CLAUDE.md
```
Reads the existing `CLAUDE.md`, surveys the repo, validates the draft, and presents it with a change summary like this before writing:

```
Update mode — CLAUDE.md will be overwritten.

- Revised: Structure (added scripts/), Available Skills (replaced the skills table with a pointer to each SKILL.md)
- Added: Environment (gh CLI, used by gh pr create)
- Preserved: Repository Purpose, Security, hand-written "Release notes" section
- Gap: src/parser.ts has no doc comment for its token contract; consider adding one rather than documenting it here

<full draft>

Not fixed:
a. question: is `mytool` installed separately, or is this reference stale?

Write this file?
```
