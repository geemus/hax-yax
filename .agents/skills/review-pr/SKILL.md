---
name: review-pr
description: >
  Reviews a pull request, branch, or local diff across logic, security,
  performance, test coverage, documentation, and agent guidance. On the user's
  own branch, fixes findings and commits them; on someone else's PR, reports
  whether the user can push to it and offers to push small fixes or post
  findings as comments. Use when the user asks to review a PR or diff —
  also triggered by "look at this PR", "check PR #N", "review my changes",
  "review my branch", or "give feedback on this diff".
  TRIGGER when: user asks to review a pull request, branch, or code diff.
  DO NOT TRIGGER when: user asks to review a skill (use review-skill), a work
  plan (use review-plan), or an AGENTS.md/CLAUDE.md file (use review-agents-md).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.16"
---

# Review PR

Conducts a structured, multi-dimensional review of a pull request, branch, or local diff and formats every comment using the `format-review-comments` skill. Side effects: on the user's own branch it edits files and commits the fixes locally (step 7); it pushes to someone else's PR only when the user chooses that (step 7), and posts to GitHub only when the user asks (step 8).

## Instructions

### 1. Identify the PR

Accept the PR as:
- A GitHub PR URL (e.g. `https://github.com/owner/repo/pull/42`)
- A bare PR number (e.g. `42`)
- A branch name: use the base the user or calling skill names, otherwise the repo's default branch (`gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`). Run `git diff <base>...<branch>`. The three-dot form diffs from the merge base, so commits that landed on the base after the branch was cut don't show up as reverts.
- Uncommitted local changes: run `git diff HEAD`

If no PR is specified, ask the user: "Which PR would you like me to review? Provide a URL, PR number, or branch name."

Fetch the diff, and the PR description if there is one, before proceeding.

For someone else's PR (ownership is defined in step 7), also find out whether the user can push to its branch, so they can choose between fixing and commenting without having to ask:

```bash
gh pr view <PR> --json state,isCrossRepository,maintainerCanModify,headRefName,headRepository,headRepositoryOwner
gh repo view <base-owner>/<base-repo> --json viewerPermission --jq .viewerPermission
```

The user can push when the PR is open, `viewerPermission` is `WRITE`, `MAINTAIN`, or `ADMIN`, and either:

- the PR comes from a branch in the same repo (`isCrossRepository` is `false`). Ignore `maintainerCanModify` here: it is `false` for these PRs because the setting only applies to forks.
- the PR comes from a fork and `maintainerCanModify` is `true`. The flag alone isn't enough, since it grants access only to people who can already write to the base repo.

If either command fails, report access as unknown rather than guessing.

### 2. Read the PR description

Understand the stated intent: what problem does the PR solve, what approach the author took, and what is explicitly out of scope. Use this as the lens for all review dimensions below.

If there is no PR, use the commit messages (`git log <base>..<branch>`) as the stated intent, and skip the Documentation question about PR description accuracy.

### 3. Review each dimension

Work through every dimension in order. For each, read the relevant changed files and note findings. You do not need to comment on every dimension — skip a dimension only when the diff contains no changed lines that could affect it. Examples: skip Security when the only changes are to Markdown or CSS files; skip Performance when the only changes are to configuration or documentation; skip Test coverage when the PR is a documentation-only change. The questions under each dimension are starting points, not a complete checklist: also flag anything else that would stop the change from working as intended.

#### Logic and correctness

- Does the code do what the PR description claims?
- Are there off-by-one errors, incorrect conditions, or missed edge cases?
- Are error paths handled correctly?
- Are concurrency or ordering assumptions sound?

#### Security

- Are there injection risks (SQL, shell, HTML, path traversal)?
- Is user input validated and sanitized at system boundaries?
- Are secrets, tokens, or credentials kept out of code and logs?
- Are authentication and authorization checks correct and complete?
- Are dependencies introduced without known vulnerabilities?

#### Performance

- Are there N+1 query patterns, unbounded loops, or unnecessary allocations?
- Are expensive operations cached or deferred where appropriate?
- Does the change affect hot paths in a way that warrants profiling?

#### Test coverage

- Are new behaviors covered by tests?
- Do tests exercise error paths and edge cases, not just the happy path?
- Are existing tests still meaningful after the change, or do they need updating?

#### Documentation

- Are public APIs, exported functions, and non-obvious logic commented?
- Is the PR description accurate and complete?
- Do `README`, `CHANGELOG`, or other docs need updating?

#### Agent guidance

- Do changes affect repo structure, skills, tooling, or conventions documented in agent instruction files (AGENTS.md, CLAUDE.md)?
- Were agent instruction files updated to reflect those changes?
- Are new skills, tools, or conventions introduced without corresponding updates to agent guidance?
- If the PR modifies AGENTS.md or CLAUDE.md directly, apply the `review-agents-md` skill to evaluate those changes.

### 4. Format all feedback with format-review-comments

Choose labels and decorations as `format-review-comments` describes. Add `(blocking)` when the finding must be fixed before the PR can merge.

### 5. Write a review summary

After the per-comment feedback, write a brief summary (3–7 sentences) covering:

- Overall assessment — ready to merge, needs minor changes, or needs significant rework
- The most important finding (name any blocking issues)
- Any patterns visible across the diff
- Any skipped dimensions and why
- On someone else's PR, whether the user can push to it, and the reason if not (e.g. "you can push to this PR: maintainer edits are allowed")

Format the summary as a `note` conventional comment.

### 6. Refine prose

Apply the `refine-prose` skill to the review summary and all comments. Then present all findings and the summary to the user.

Refine before acting on any finding, so the text the user sees, the fixes you make, and any comments offered for posting all start from the same polished wording.

### 7. Process findings

After presenting findings and the summary:

- **Actionable findings** (any `issue`, `todo`, `suggestion`, `nitpick`, `chore`, and the narrower `typo`, `polish`, `quibble`): the next step depends on who owns the change.
  - **The user's own change**: a PR whose author matches `gh api user --jq .login`, or a local branch or diff with no PR. Check ownership by PR author when the branch has a PR, so a branch made with `gh pr checkout` still counts as someone else's. If the PR's head branch isn't checked out, ask before switching, since the working tree may have uncommitted changes. Fix each finding, then invoke the `create-commit` skill to commit all fixes together. Don't push; tell the user the fixes are committed locally, so they decide when the PR changes.
  - **Someone else's PR:** change nothing until the user chooses. If they can't push, or access is unknown, offer to post the findings as comments, following step 8. If they can push, follow "Fix or comment" below.
- **Informational** (`note`, `thought`): surface to the user; no action required.
- **Questions** (`question`): ask the user before acting on the finding. On someone else's PR, a question for the author is a comment to offer, not one for the user to answer. If a calling skill says to run without stopping, list questions in the output instead of asking, and treat a blocking question as unresolved, so an unattended run neither stalls nor drops the question.

#### Fix or comment on someone else's PR

Commenting is the default. When the user can push, a small fix is often faster to make than to describe: everything merges together, with no wait, re-review, or follow-up PR. Sort the actionable findings and questions:

- **Fix**: small, with one obvious answer the author is unlikely to dispute, such as a typo, a missing guard, a stale doc line, or a changelog entry.
- **Comment**: involves design, taste, scope, or behavior the author may have chosen on purpose, or needs a large change. The author should make those decisions. Questions for the author belong here too. When unsure, comment.

Present the split by finding letter with the exact change for each proposed fix, recommend an option, and ask which the user wants: push the fixes and comment on the rest, comment on everything, or a different split. If every finding belongs under Comment, say so and offer comments only.

If a calling skill says to run without stopping, list the split in the output and push nothing.

When the user chooses to push fixes:

1. Check out the PR in a separate worktree (`gh pr checkout <PR> --worktree <temporary-path>`), so the user's working tree stays untouched, and run the steps below inside it. This needs a local clone of the base repo; if the current directory isn't one, clone it to a temporary path first. If `gh` lacks that flag, ask before switching branches.
2. Make only the chosen fixes, run the project's relevant tests, and commit via `create-commit`.
3. If the diff differs from what the user approved, or a test fails because of it, show them and ask again before pushing. The commits land on another person's branch under the user's name.
4. Push to the PR's head repository and branch by name (`git push <head-repo-url> HEAD:<headRefName>`), since the local branch name may differ. Never force-push: if the push is rejected, fetch and reapply the fixes on the new head, or report the failure and offer comments.
5. Remove the worktree once the push succeeds. Then follow step 8 for the remaining findings, and offer a brief general comment saying what was pushed and why, so the author isn't surprised by it.

### 8. Post comments (only when asked)

Post nothing unless the user asks. When they do, choose what to post, then hand it to the `post-to-github` skill, which owns drafting for approval, the attribution callout, and posting:

1. **Choose the findings.** Post the findings the user asked for, or all of them if they didn't say. Leave out findings you already fixed; on someone else's PR, the general comment's mention of what was pushed covers them.
2. **Split them by location.** Make each finding about specific lines in the diff its own inline comment on that file and line range. Combine findings about the whole PR, or about code outside the diff, with the summary into one general PR comment.
3. **Post via `post-to-github`.** Pass each comment with its target. Text carried over unchanged from step 6 is already refined; `post-to-github` refines any wording changed while splitting.

## Examples

**Invocation with PR number:**
```
/review-pr 42
```

**Invocation with URL:**
```
/review-pr https://github.com/owner/repo/pull/42
```

**Invocation with branch name:**
```
/review-pr feature/my-branch
```
The agent will run `git diff main...feature/my-branch` to obtain the diff.

**Sample output (logic finding):**
```
issue (blocking): `processItems` dereferences `items[0]` before checking that the slice is non-empty — this will panic on an empty input

Add a length guard before the dereference:
if len(items) == 0 {
    return nil, ErrNoItems
}
```

**Sample output (suggestion with inline fix):**
```
suggestion: the new retry loop has no backoff — under sustained failures it will hammer the downstream service at full speed

Add exponential backoff:
delay := time.Second
for attempt := 0; attempt < maxRetries; attempt++ {
    if err := call(); err == nil { break }
    time.Sleep(delay)
    delay *= 2
}
```

**Sample output (summary):**
```
note: overall this PR is close to merge-ready. One blocking nil-dereference must be fixed before merge; the two suggestions and one nitpick improve the code but don't block it. Test coverage is thorough. No dimensions were skipped.
```

**Sample output (step 7 on the user's own branch):**
```
Fixed 3 findings on feature/my-branch:
a. issue (blocking): added a length guard before `items[0]` in `processItems`
b. suggestion: added exponential backoff to the retry loop
c. nitpick: renamed `tmp` to `pending`

Committed via create-commit: a1b2c3d fix: guard empty input and back off retries
Not pushed; push when you're ready to update the PR.
```

**Sample output (step 7 on someone else's PR the user can push to):**
```
You can push to this PR: it's from a fork with maintainer edits allowed.

Fix (small, one obvious answer):
a. issue (blocking): add a length guard before `items[0]` in `processItems`
c. typo: "recieve" → "receive" in README.md

Comment (author's call):
b. question: should retries be configurable, or is a fixed limit enough?

I recommend pushing a and c, then commenting with b, so the author has only one decision left. Do that, comment on all three, or split them differently?
```
