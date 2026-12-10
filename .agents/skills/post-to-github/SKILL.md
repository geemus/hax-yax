---
name: post-to-github
description: >
  Drafts, gets approval for, and posts text that appears on GitHub under the
  user's name: issue comments, PR comments, inline review comments, and
  replies in review threads. Starts each post with an attribution callout
  saying whether the user reviewed it. Use when the user asks to comment on,
  reply to, or post to an issue or pull request — also triggered by "draft a
  reply", "comment on issue #N", "post this to the PR", "leave a comment",
  "reply to the review comment", or "respond to feedback on the PR". Other
  skills call it to post issue bodies and comments they have drafted.
  TRIGGER when: user asks to draft, write, or post a comment or reply on a
  GitHub issue or pull request.
  DO NOT TRIGGER when: user asks to review a PR (use review-pr) or to create
  or update a plan issue (use upsert-plan); both call this skill to post.
license: Apache-2.0
metadata:
  author: geemus
  version: "1.0"
---

# Post to GitHub

Posts text to GitHub on the user's behalf: drafts it, gets approval, adds an attribution callout, and posts it to the right place. Anything posted through the user's credentials appears under their account, so readers assume the user wrote it and stand behind it, and GitHub notifies subscribers as soon as it posts. Deleting a post later doesn't undo those notifications. These rules keep every post deliberate and honest about who wrote it.

**From a calling skill**, expect for each item: its text and target (plus a title for a new issue); whether the text is already refined; whether the user already approved this exact text and target; and whether the text already starts with a callout.

## Instructions

### 1. Confirm the user asked to post

Post nothing unless the user asked for it, either in this conversation or in standing instructions for an unattended run. Helping the user reason about an issue is not a request to comment on it; offer to draft a comment instead.

### 2. Identify the target

Name where each post will go:

- **Issue comment:** repo and issue number
- **General PR comment:** repo and PR number
- **Inline PR comment:** repo, PR number, file, line or line range, and side
- **Reply in a PR review thread:** repo, PR number, and the ID of the review comment being replied to
- **Issue body** (only when a calling skill hands one over): repo, and the issue number when updating

Prefer an inline comment for feedback on code in a PR diff, so the author can reply in place and resolve the thread. GitHub accepts inline comments only on lines in the diff, so use a general comment for feedback about the whole PR or about code outside the diff. Reply to an existing review comment in its thread rather than starting a new comment, so the conversation stays in one place.

Filing new issues the user asks for directly and writing PR descriptions are not covered yet; handle them without this skill's flow, but still follow any attribution rules in the user's own instructions.

### 3. Draft and refine

Draft the text, then apply the `refine-prose` skill to it, since the user approves what gets posted. Skip refinement when:

- a calling skill hands over text it already refined and you haven't changed it (refine any part you reworded or split), or
- the user gave the exact words to post, since rewording them would put words in their mouth.

Write a bare `@name` only for a real login you mean to notify. Put roles, placeholders, and code (`@reviewer`, `@types/node`) in backticks or drop the `@`, since GitHub notifies every mentioned account as soon as the post goes up.

### 4. Add the attribution callout

Start every comment and issue body with an attribution callout, followed by a blank line. The callout is a GitHub `[!NOTE]` alert, so it renders as a box set apart from the text instead of reading as its first sentence. It names the agent you run in and says who posted the text. Replace Claude Code in these examples with the agent you run in:

- When the user approved the exact text:
  ```markdown
  > [!NOTE]
  > 🤝 Drafted with [Claude Code](https://claude.com/claude-code), reviewed and posted by me
  ```
- When they didn't, such as in an unattended run:
  ```markdown
  > [!NOTE]
  > 🤖 Posted by [Claude Code](https://claude.com/claude-code) without my review
  ```

Choose the variant from what actually happens: use the reviewed form only when the user approves the exact text that posts, callout aside, including text they wrote themselves. A claim of review that isn't true misleads readers about how much weight the post carries. Draft with the reviewed callout when you will show the draft in step 5. Use the unreviewed callout when step 5 will be skipped because the user said to post without review or no one is present to approve. If the user says "just post it" without seeing the final text, switch to the unreviewed callout.

**User-defined attribution.** If the user's own instructions (such as a personal CLAUDE.md) define an attribution line, it replaces the default's wording and format. Still choose between reviewed and unreviewed from what happened:

- If they define both, use the one that matches.
- If they define only one, use it only when it is true, and fall back to the matching default above otherwise.

If the text already starts with an attribution callout (a calling skill may include one, and an existing issue body may have one), check that it matches what actually happens and keep exactly one: replace it if it's wrong, and never add a second.

### 5. Show the draft and get approval

Show the exact text of each post, callout included, and its target from step 2. Post only after the user approves. If the user asks for changes, revise, refine the changed text, and show it again.

Skip this step only when a calling skill already showed the user this exact text and target and got approval, or when the user said to post without review. In the second case, use the unreviewed callout.

### 6. Post

Post each item exactly as approved, using whichever GitHub tools the environment provides:

- **Issue comment or general PR comment:** add a comment to the issue or PR conversation.
- **Inline PR comment:** create a review comment on the PR. It needs the PR's head commit SHA, the file path, the `line`, and the `side` (`RIGHT` for added or unchanged lines, `LEFT` for removed lines). For a range, also set `start_line` and `start_side`. When posting several inline comments on the same PR, submit them together as one review (with `gh`, `gh api repos/{owner}/{repo}/pulls/{number}/reviews` with `event=COMMENT` and a `comments` array), so they post together with one notification and can't fail partway.
- **Reply in a PR review thread:** reply to the existing review comment so the reply stays in its thread (with `gh`, `gh api repos/{owner}/{repo}/pulls/{number}/comments/{comment_id}/replies`).
- **Issue body:** create the issue with the title and body, or replace the body of the existing issue.

Report the URL of each post. If a post fails, report the error and post nothing more, since a partial set of comments can read as a different message than the whole. In an attended run, wait for the user to decide; in an unattended run, stop and report which items posted and which didn't.

## Examples

**Drafting a reply on an issue:**
```
User: draft a reply to issue #42 saying the fix landed in v2.3
```
The agent refines the text and shows:
```
Target: owner/repo#42 (issue comment)

> [!NOTE]
> 🤝 Drafted with [Claude Code](https://claude.com/claude-code), reviewed and posted by me

The fix landed in v2.3. Upgrading should resolve the timeout you reported.

Post this comment?
```
It posts only after the user approves, then reports the comment URL. An inline comment names its target the same way: `Target: owner/repo#17, src/app.ts lines 40–44, RIGHT side (inline PR comment)`.

**Called by another skill:** `upsert-plan` hands over a plan body the user already approved, callout included. The agent skips refinement and approval, keeps the one callout, and creates the issue with that exact body.

**Single user-defined line:** the user's CLAUDE.md defines only `Reviewed and posted by me`, and an unattended run posts a comment. That line isn't true here, so the agent uses the default unreviewed callout instead.
