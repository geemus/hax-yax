---
name: review-agents-md
description: >
  Audits AGENTS.md files and equivalent agent instruction files (CLAUDE.md,
  Copilot and Cursor instructions) for completeness, accuracy, and
  agent-friendliness, producing structured, actionable feedback. Cross-references
  file paths, scripts, and branch names against the actual repository to catch
  stale or incorrect guidance, and flags text the file could lose.
  TRIGGER when: user asks to review, audit, check, inspect, analyze, or
  evaluate an AGENTS.md, CLAUDE.md, or agent instruction file.
  DO NOT TRIGGER when: user asks to review a pull request (use review-pr
  instead), to evaluate a skill file (use review-skill instead), or to review
  a subagent definition, system prompt, or other prompt (use review-prompt
  instead).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.7"
---

# Review AGENTS.md

Audits agent instruction files for completeness, accuracy, and agent-friendliness across six dimensions, with cross-referencing checks to verify that paths, scripts, and branch names mentioned in the file actually exist in the repository. The review is read-only: it runs commands such as `git` and `ls` to check references, and never edits the file.

## Instructions

### 1. Detect the target file

If the user provides a file path or filename as an argument (e.g., `/review-agents-md CLAUDE.md`), use that file directly and skip to Step 2. If the file does not exist, stop and report: "File `<path>` not found. Provide a valid path to an agent instruction file."

Otherwise, list files in the repository (e.g., with `Glob` or `ls`) to find agent instruction files. The following are common locations, not a complete list:

- `AGENTS.md`, at the worktree root or in any subdirectory (the AGENTS.md standard lets a subdirectory's file govern that subtree)
- `CLAUDE.md` (worktree root or `.claude/CLAUDE.md`)
- `.github/copilot-instructions.md` and `.github/instructions/*.instructions.md`
- `.cursorrules` and `.cursor/rules/`

Resolve symlinks, and treat a file whose only content is an import (such as `@AGENTS.md`) as the file it imports, so each real file appears once. A `CLAUDE.md` that links to `AGENTS.md` is one file, and asking the user to choose between them wastes a turn.

- **Exactly one file found:** proceed with that file.
- **Multiple distinct files found:** list each path and recommend `AGENTS.md`, since other agents' files usually point to it. Offer to review all of them. Wait for the user's answer before continuing.
- **No files found:** stop and tell the user: "No agent instruction file found in this repository. Expected AGENTS.md, CLAUDE.md, .github/copilot-instructions.md, .cursorrules, or .cursor/rules/."

### 2. Read the target file

Read the full file before reviewing. If it imports other files (`@path` lines in `CLAUDE.md`), read those too: the agent receives their content as part of the file, so reviewing without them misjudges what the agent sees.

### 3. Review each dimension

Read `assets/review-checklist.md`, then work through its six dimensions in order: Completeness, Accuracy, Agent-friendliness, Freshness, Scope coherence, and Leanness. Each dimension's severity guidance lives in the checklist. For each finding, note whether an inline fix is clear and unambiguous.

Before finishing, compare what the review adds with what it removes. Completeness mostly finds sections to add; if the review suggests new text, check that it also looked for text to cut, so files don't grow with every pass.

### 4. Format all findings with format-review-comments

Choose labels and decorations as `format-review-comments` describes, and blocking status as the checklist's severity guidance gives it.

### 5. Suggest inline fixes for unambiguous findings

For any finding where the correct fix is clear — a rewritten sentence, a corrected path, an added section — include the suggested replacement inline with the comment so the reviewer can apply it directly. Do not suggest fixes for findings that require a judgment call about repo conventions.

### 6. Write a review summary

After per-comment feedback, write a brief summary (3–7 sentences) covering:

- Overall assessment — effective as-is, needs minor improvements, or needs significant rework
- The most important finding (name any blocking issues)
- Any patterns visible across the dimensions
- Any skipped dimensions and why

Format the summary as a `note` conventional comment.

### 7. Refine prose

Apply the `refine-prose` skill to all output before presenting it. Then present all findings and the summary to the user.

Do not edit the reviewed file. The user decides which findings to apply, using `upsert-agents-md`.

## Examples

**Auto-detection, single file:**
```
/review-agents-md
```
Finds `AGENTS.md` in the worktree root and proceeds automatically. If `CLAUDE.md` is a symlink to it, there is still only one file to review.

**Explicit target:**
```
/review-agents-md CLAUDE.md
```

**Sample output — accuracy finding (missing path):**
```
issue: `.agents/scripts/deploy.sh` is referenced in the Git Workflow section but does not exist in the repository

Remove the reference or add the missing script:
> Remove: "Run `.agents/scripts/deploy.sh` before merging"
```

**Sample output — accuracy finding (ambiguous tool):**
```
question: the file references the `mytool` CLI in the Tooling section — this tool was not found locally. Is `mytool` expected to be installed separately, or is this reference stale?
```

**Sample output — agent-friendliness finding:**
```
suggestion: "follow good commit hygiene" in the Git Workflow section is vague — an agent cannot determine what this means without further context

Replace with an explicit rule:
> Use Conventional Commits format: `<type>[scope]: <description>` where type is one of feat, fix, docs, refactor, test, chore.
```

**Sample output — freshness finding:**
```
suggestion: `scripts/release.sh` exists in the repository but the file never mentions it — an agent preparing a release won't know to use it

Add to the Tooling section:
> Run `scripts/release.sh <version>` to tag and publish a release.
```

**Sample output — leanness finding (verbatim duplicate):**
```
issue: the "Cache module" section restates the doc comment for `Cache` (src/cache.ts) almost verbatim, creating two places to maintain the same description

Replace the section with a one-line pointer:
> See the doc comment for `Cache` at `src/cache.ts`.
```

**Sample output — leanness finding (delivered another way):**
```
suggestion: the Available Skills table repeats each skill's `description`, which the agent already loads with the skill — two copies to keep in sync

Replace the table with a pointer:
> Skills live under `.agents/skills/`; each `SKILL.md` describes when to use it.
```

**Sample output — summary:**
```
note: overall this AGENTS.md needs minor improvements before it reliably guides agents. One blocking issue: the Security section never says not to commit `.env`, which the repo's `.gitignore` doesn't exclude. Two suggestions address vague conventions and a skills table that repeats each skill's description. Cross-referencing found all file paths accurate. Scope coherence is strong — the file stays focused on agent guidance throughout.
```
