---
name: create-commit
description: >
  Stages changes safely, generates a conventional-commit message from the diff,
  and blocks secrets or debug artifacts from being committed.
  TRIGGER when: user asks to commit, save changes, write a commit message, run
  git commit, check in my changes, or commit my work.
  DO NOT TRIGGER when: user asks to push, open a PR, or create a branch.
license: Apache-2.0
metadata:
  author: geemus
  version: "1.6"
---

# Create Commit

Guides agents through safe, well-formed git commits. Stages files automatically (skipping secrets and artifacts), generates a conventional-commit message from the diff, shows it, and commits without asking — invoking the skill is the request to commit, and callers like `implement-plan` run it unattended. It pauses only where steps 1 and 5 say so.

## Instructions

**Side effects:** stages files (`git add`), creates a git commit object. Does not push or open a PR.

### 1. Survey changes

```
git status
git diff
git diff --cached
git branch --show-current
```

If `git status` shows no changes (clean working tree), stop and tell the user: "Nothing to commit — the working tree is clean."

**Check the branch.** Find the default branch with `git symbolic-ref --short refs/remotes/origin/HEAD` (strip the `origin/` prefix); if that fails, assume `main`. If the current branch is the default branch, include this warning in the step 5 report: "Committing directly to `<branch>`. If this work is headed for a PR, create a feature branch first." Warn but don't stop — some repos commit to the default branch on purpose, and creating a branch is out of this skill's scope.

**Respect existing staging.** If `git diff --cached` is non-empty, treat the existing index as the user's chosen commit: someone who staged a subset on purpose wants a focused commit, not all their changes. Run step 2 against the staged files only, skip step 3, and commit just those.

If the index was empty, identify:
- Modified, added, and deleted tracked files
- Untracked files that are clearly part of the work (source files, config, docs in the project tree)
- Files to **exclude** (untracked only — a tracked file is in the repo by choice): binaries, build artifacts, generated files (e.g. `dist/`, `*.pyc`, `node_modules/`, `*.min.js`). Include a lock file whenever its manifest (e.g. `package.json`, `Gemfile`) changed in the same work.

If the untracked file set is ambiguous (many files, files that look auto-generated, or files outside the project's normal structure), list them and ask the user which to include before proceeding.

### 2. Detect secrets

Before staging anything, scan for secret patterns: the full content of untracked files, and only the added lines (`git diff -U0`, or `git diff --cached -U0` for already-staged files) of tracked files. Scanning only added lines in tracked files keeps a pre-existing match, such as a test fixture key, from blocking every future change to that file. Read `references/secret-patterns.md` for the full pattern list and report format.

If any match is found:
- Do not stage the affected file (if it is already staged, unstage it with `git restore --staged <file>`)
- Report it using the format in `references/secret-patterns.md`
- Continue checking the remaining files; step 5 pauses before committing

### 3. Stage automatically

Skip this step if the index already held the user's chosen files (see step 1).

Stage all safe files (those that passed step 2 and are not excluded artifacts) using individual `git add <file>` calls — never `git add .`, `git add -A`, or a directory path — so files that skipped the secret and artifact checks can't slip into the commit.

Report a brief summary:
- Staged: list of files
- Skipped: list of files with reason (secret detected / artifact / binary)

If nothing is staged after exclusions, stop and tell the user what was skipped and why.

### 4. Generate commit message

Read the staged diff:

```
git diff --cached
```

Derive the message following [Conventional Commits](https://www.conventionalcommits.org):

```
<type>[optional scope]: <subject>

[optional body]

[optional footer]
```

Follow the repo's own commit conventions first — check AGENTS.md/CLAUDE.md, commitlint config, and `git log --oneline -10`. Use the defaults below only when the repo defines none.

**Type** — pick the best fit, e.g. `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`, `build`.

**Scope** — optional; the component or directory most affected (e.g. `feat(api):`).

**Subject** — lowercase imperative mood, no trailing period, ≤72 characters.

**Body** — include when the change is non-obvious: explain *why*, not *what*. Wrap at 72 characters.

**Breaking changes** — append `!` after the type/scope (e.g. `feat(api)!:`) and add a `BREAKING CHANGE: <description>` footer.

### 5. Commit

Display the proposed commit message to the user, along with the step 3 summary and any default-branch warning from step 1.

**If a file was blocked for a suspected secret**, ask the user to confirm before committing. A blocked file may be one the rest of the change depends on (code that references a blocked config file, for example), or a false positive the user wants included after all. Commit only after the user confirms. Artifacts and binaries skipped in step 1 don't need confirmation: they are listed in the report, and step 1 already asked about any unclear ones. Otherwise, commit without asking.

Pass the message on stdin with a quoted heredoc, so backticks and `$` in the message aren't expanded by the shell:

```
git commit -F - <<'EOF'
<message>
EOF
```

If `git commit` fails (e.g. a pre-commit hook rejects it), report the hook output. Never pass `--no-verify`. If the fix is mechanical (formatter output), re-stage only the files that were in the commit and retry with a new commit — do not `--amend`, since the failed commit never happened. If any of those files also had unstaged changes before the commit, or the failure isn't mechanical, stop, report the hook output, and leave the index as it is. On success, report the short SHA and subject line so callers can confirm the result.

## Examples

**Invocation:**
```
/create-commit
```

**Feature addition:**
> User has edited `.agents/skills/upsert-plan/SKILL.md` to add update mode.

```
feat(upsert-plan): add update mode for existing issues

Allows /upsert-plan to be invoked with an issue number or URL to edit
an existing issue in place rather than always creating a new one.
```

**Pre-staged index:**
> User staged `src/api/client.py` and left `README.md` modified but unstaged.

```
Using existing staging (1 file); README.md left unstaged.
Committed 4e5f6a7 fix(api): handle empty retry header
```

**Secret detected — paused for confirmation:**
> User runs `/create-commit`; one file contains a hardcoded database password.

```
Staged: src/api/client.py, README.md
Skipped:
  BLOCKED: config/local.env
  Reason: explicit secret assignment detected on line 4
  Fix: Remove the value from the file. Options:
    - Store in an environment variable and reference it as $DB_PASSWORD
    - Add the file to .gitignore if it must exist locally
    - Use a secrets manager (e.g. Vault, AWS Secrets Manager)

Commit message:
  feat(api): add client module

1 file was skipped. Commit the staged files without it?
```

**Successful commit on the default branch:**
```
Staged: src/api/client.py
Warning: committing directly to `main`. If this work is headed for a PR, create a feature branch first.

Committed a1b2c3d feat(api): add retry to client requests
```
