---
name: review-pr
description: >
  Conducts systematic pull request reviews across logic, security, performance,
  test coverage, and documentation. Uses the format-review-comments skill to
  format all feedback. Use when the user asks to review a pull request, audit a
  diff, or give structured feedback on proposed code changes — also triggered by
  "look at this PR", "check PR #N", "can you review this", or "give feedback on
  this diff".
  TRIGGER when: user asks to review a pull request, audit a diff, or give
  feedback on proposed code changes.
  DO NOT TRIGGER when: user asks to review, evaluate, or audit a skill file
  (use review-skill instead).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.11"
---

# Review PR

Conducts a structured, multi-dimensional review of a pull request and formats every comment using the `format-review-comments` skill.

## Instructions

### 1. Identify the PR

Accept the PR as:
- A GitHub PR URL (e.g. `https://github.com/owner/repo/pull/42`)
- A bare PR number (e.g. `42`) — infer the repo from `git remote get-url origin`
- A local diff or branch name — use `git diff <base>..<head>` to obtain the diff

If no PR is specified, ask the user: "Which PR would you like me to review? Provide a URL, PR number, or branch name."

Fetch the PR diff and description before proceeding.

### 2. Read the PR description

Understand the stated intent: what problem does the PR solve, what approach the author took, and what is explicitly out of scope. Use this as the lens for all review dimensions below.

### 3. Review each dimension

Work through every dimension in order. For each, read the relevant changed files and note findings. You do not need to comment on every dimension — skip a dimension only when the diff contains no changed lines that could affect it. Examples: skip Security when the only changes are to Markdown or CSS files; skip Performance when the only changes are to configuration or documentation; skip Test coverage when the PR is a documentation-only change.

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

**Output:** Write all review comments to the conversation. Post them to the PR only when the user asks, following step 8.

When presenting multiple findings, prefix each with a letter (a., b., c., …) so individual items can be referenced by letter.

Apply the `format-review-comments` skill to every comment you write. Choose the label that matches the severity and intent:

| Situation | Recommended label |
|-----------|------------------|
| Must be fixed before merge | `issue (blocking)` |
| Strong recommendation | `suggestion` |
| Minor style or preference | `nitpick` |
| Needs clarification | `question` |
| Small unambiguous fix | `todo` |
| Informational only | `note` |

For the full label and decoration reference, read `../format-review-comments/references/conventional-comments-spec.md`.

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

- **Actionable findings** (`issue (blocking)`, `suggestion`, `nitpick`, `todo`): the next step depends on who wrote the change.
  - **The user's own change** (a local branch, or a PR whose author matches `gh api user --jq .login`): fix each finding immediately using the available tools, then invoke the `create-commit` skill to commit all fixes together. Do not proceed until all actionable findings are resolved.
  - **Someone else's PR:** do not change or commit to their branch. Offer to post the findings as comments, following step 8.
- **Notes** (`note`): surface to the user as informational; no action required.
- **Questions** (`question`): ask the user for clarification before proceeding.

### 8. Post comments (only when asked)

Post nothing unless the user asks. Comments you post through `gh` appear under the user's account, so readers assume the user wrote them. GitHub also sends notifications as soon as a comment posts, so deleting it later doesn't undo it.

When the user asks you to post:

1. **Draft first.** Show the exact text of each comment and where it will go: inline on a file and line range, or as a general PR comment. Post only after the user approves. If drafting changes a comment's wording (for example, splitting or rewording a finding to fit an inline comment), apply the `refine-prose` skill to the changed text before showing the draft, since the user approves what gets posted, not what step 6 refined.
2. **Prefer inline comments** for code in the diff, so the author can reply in place and resolve the thread. GitHub accepts inline comments only on lines in the diff. Use a general comment for feedback about the whole PR or about code outside the diff.
3. **Start each comment with an attribution callout** that names the agent you run in and says who posted the comment: the user after reviewing it, or the agent without review. Write it as a GitHub `[!NOTE]` alert, followed by a blank line, so it renders as a box set apart from the feedback instead of reading as its first sentence. Replace Claude Code in these examples with the agent you run in:
   - When the user approved the exact text:
     ```markdown
     > [!NOTE]
     > 🤝 Drafted with [Claude Code](https://claude.com/claude-code), reviewed and posted by me
     ```
   - When they didn't:
     ```markdown
     > [!NOTE]
     > 🤖 Posted by [Claude Code](https://claude.com/claude-code) without my review
     ```

   If the user's own instructions (such as a personal CLAUDE.md) define an attribution line, use theirs.
4. **Post inline comments** with `gh api repos/{owner}/{repo}/pulls/{number}/comments`. Set `commit_id` to the PR's head SHA, and set `line` and `side` (plus `start_line` and `start_side` for a range). Post general comments with `gh pr comment`.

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
The agent will run `git diff main..feature/my-branch` to obtain the diff.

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
note: overall this PR is close to merge-ready. One blocking nil-dereference must be fixed; the two suggestions and one nitpick are optional. Test coverage is thorough. Documentation dimension was skipped — no public API surface changed.
```
