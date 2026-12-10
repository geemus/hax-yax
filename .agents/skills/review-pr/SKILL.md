---
name: review-pr
description: >
  Reviews a pull request, branch, or local diff across logic, security,
  performance, test coverage, documentation, and agent guidance. On the user's
  own branch, fixes findings and commits them; on someone else's PR, offers to
  post findings as comments. Use when the user asks to review a PR or diff —
  also triggered by "look at this PR", "check PR #N", "review my changes",
  "review my branch", or "give feedback on this diff".
  TRIGGER when: user asks to review a pull request, branch, or code diff.
  DO NOT TRIGGER when: user asks to review a skill (use review-skill), a work
  plan (use review-plan), or an AGENTS.md/CLAUDE.md file (use review-agents-md).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.15"
---

# Review PR

Conducts a structured, multi-dimensional review of a pull request, branch, or local diff and formats every comment using the `format-review-comments` skill. Side effects: on the user's own branch it edits files and commits the fixes locally (step 7); it posts to GitHub only when the user asks (step 8).

## Instructions

### 1. Identify the PR

Accept the PR as:
- A GitHub PR URL (e.g. `https://github.com/owner/repo/pull/42`)
- A bare PR number (e.g. `42`)
- A branch name: use the base the user or calling skill names, otherwise the repo's default branch (`gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`). Run `git diff <base>...<branch>`. The three-dot form diffs from the merge base, so commits that landed on the base after the branch was cut don't show up as reverts.
- Uncommitted local changes: run `git diff HEAD`

If no PR is specified, ask the user: "Which PR would you like me to review? Provide a URL, PR number, or branch name."

Fetch the diff, and the PR description if there is one, before proceeding.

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

Format the summary as a `note` conventional comment.

### 6. Refine prose

Apply the `refine-prose` skill to the review summary and all comments. Then present all findings and the summary to the user.

Refine before acting on any finding, so the text the user sees, the fixes you make, and any comments offered for posting all start from the same polished wording.

### 7. Process findings

After presenting findings and the summary:

- **Actionable findings** (any `issue`, `todo`, `suggestion`, `nitpick`, `chore`, and the narrower `typo`, `polish`, `quibble`): the next step depends on who owns the change.
  - **The user's own change**: a PR whose author matches `gh api user --jq .login`, or a local branch or diff with no PR. Check ownership by PR author when the branch has a PR, so a branch made with `gh pr checkout` still counts as someone else's. If the PR's head branch isn't checked out, ask before switching, since the working tree may have uncommitted changes. Fix each finding, then invoke the `create-commit` skill to commit all fixes together. Don't push; tell the user the fixes are committed locally, so they decide when the PR changes.
  - **Someone else's PR:** do not change or commit to their branch. Offer to post the findings as comments, following step 8.
- **Informational** (`note`, `thought`): surface to the user; no action required.
- **Questions** (`question`): ask the user before acting on the finding. If a calling skill says to run without stopping, list questions in the output instead of asking, and treat a blocking question as unresolved, so an unattended run neither stalls nor drops the question.

### 8. Post comments (only when asked)

Post nothing unless the user asks. When they do, choose what to post, then hand it to the `post-to-github` skill, which owns drafting for approval, the attribution callout, and posting:

1. **Choose the findings.** Post the findings the user asked for, or all of them if they didn't say. Leave out fixes you already made on the user's own branch, since those need no comment.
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
