# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/); versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] — 2026-12-10

### Added

- `post-to-github` v1.0: draft, get approval for, and post anything that goes on GitHub under the user's name: issue comments, general and inline PR comments, replies in review threads, and issue bodies handed over by another skill. It owns the `[!NOTE]` attribution callout, so the callout is defined in one place. A user-defined attribution line replaces the default's format as well as its wording, but the reviewed or unreviewed variant still follows what actually happened. If the user defines only one line, it's used only when true, so a personal rule never makes an unreviewed post claim review. Before, these safeguards lived only inside `review-pr` and `upsert-plan`, so a comment requested outside those skills went out without them.

### Changed

- `review-pr` v1.14: step 8 chooses which findings to post and splits them into inline and general comments, then posts through `post-to-github` instead of carrying its own copy of the drafting, attribution, and inline-comment rules.
- `upsert-plan` v2.8: post both the issue body (create and update mode) and the change-summary comment through `post-to-github`, so the issue body now starts with the attribution callout too. Step 9 shows the plan with its callout, so the user approves the exact text that posts.
- `upsert-skill` v1.9: apply `review-skill` to it. Drop the "Reviewing / auditing skills" section and "audit" from the triggers, since `audit-skills` owns library audits and the description both claimed and disclaimed them. Add a Renaming section, which the description promised but no step covered, and have renames and deletes search the repository for references in other skills, `README.md`, and `AGENTS.md`, so composition doesn't silently break. Commit through `create-commit` instead of hand-written `git commit` messages, bump the minor version whenever agent behavior changes, and update `README.md` and `CHANGELOG.md` alongside `AGENTS.md` when they exist. Replace the 10-skill namespace rule, which contradicted the action+object formula and this repo's own names, with grouping related skills by verb. Cut the create steps' copies of rules in `skill-format.md` down to pointers, along with the reference's note about removing copied disclosure tables. Fix examples that used the pre-rename `skills` name, a single-word `deploy` name, and a trigger phrase ("create plan skill") that belonged to the wrong skill.
- `audit-skills`: replace a sample trigger-conflict finding that said `upsert-skill` handles structural audits, which `upsert-skill` v1.9 no longer does.
- `create-commit` v1.6: apply the `review-skill` Leanness rerun. The secret scan now matches case-insensitively, marks its patterns as examples rather than a complete list, adds GitHub, Slack, Stripe, and Google token prefixes, and lets the high-entropy pattern span `_`, `-`, and longer names such as `GITHUB_TOKEN`; before, `GITHUB_TOKEN=ghp_…` got through. Pause before committing only for a suspected secret: skipped artifacts and binaries are untracked and step 1 already asks about unclear ones, so pausing for them only stalled unattended runs. Check the branch before the staging check, so "identify files" no longer reads as depending on it. Pass the message through `git commit -F -` and a quoted heredoc, so the shell can't expand backticks or `$`. After a hook failure, re-stage only the files in the commit, and stop if one also had unstaged changes or the fix isn't mechanical. Cut step 4's restatement of the Conventional Commits spec down to the subject and body defaults it doesn't set, put the repo-conventions check first, drop this repo's skill names from the scope guidance, replace the bug-fix example with a pre-staged index example, and fix the intro's claim that skipped files were the only pause.
- `implement-plan` v1.6: name both of `create-commit`'s pauses (a suspected secret, and unclear untracked files) instead of pausing on any skipped file.
- `format-review-comments` v1.8: when a `question` hands the author a choice, name the options and recommend one with its reason, leaving it out only when there's no basis to prefer one. Without it, the author usually has to come back and ask for one. The retry-loop example now shows a recommendation.
- `refine-prose` v1.5: apply `review-skill` to it. Replace the active-voice example "The config will be updated" → "Update the config", which made the reader the actor of a statement that never named one and so broke the skill's own meaning rule. Move the rules that apply to every step (keep the meaning, leave exact wording alone, apply fixes silently, return unchanged text) out of step 0 into a Ground rules section, and number the steps from 1. Match list form to what most items use rather than the first item, so one odd item doesn't force rewriting the rest. Keep "very" in the main example, as the intensifier rule requires. Give the reason for silent edits, and say "no changes needed" in one line when invoked directly. Drop the DO NOT TRIGGER clause about running as a composable step, which could read as "don't run when another skill calls you"; a second pass on changed text does no harm. Align the description's scope with the intro ("intentionally drafted output"), and cut the "When to apply" section and two examples that repeated other text.
- `format-review-comments` v1.7: apply `review-skill` to it. A comment without `(blocking)` is now non-blocking, so a `chore`, required before acceptance by definition, is always marked `(blocking)`; and `(blocking)` is chosen by what would go wrong if the work were accepted with the comment unresolved, not by label; before, the skill said labels carry no default yet left `suggestion` and `question` undecorated, and the reference disagreed about `suggestion`. When reformatting someone else's comments, don't add a fix or blocking status they didn't state; the before/after example did both. Add letter prefixes to multi-finding examples, plus examples of a blocking `question` and of splitting a settled fix from the author's choice. Add a DO NOT TRIGGER line for verdicts and the agent's own prose. Trim the reference to per-label examples, optional labels, and decorations, cutting its copies of the format, blocking status, praise rule, and tips, and read it only when the label is unclear.
- `review-skill` v1.6: apply its own review. Disambiguate from `audit-skills` in the description, add "critique" as a trigger, and drop the description's repeated trigger sentence and implementation detail. Mark each dimension's questions as starting points rather than a complete checklist, read every file in the skill directory, and give the reason only example completeness may be skipped. Replace the label table with a pointer to `format-review-comments` plus what counts as blocking for a skill. State that the review doesn't edit the reviewed skill. Cut a duplicated sentence in step 3 and the "not found" sample, replace examples that named the renamed `create-plan` skill, and point the "not found" message at the path form for skills outside `.agents/skills/`.
- `format-review-comments` v1.6: use `question` when the reviewer is sure of a problem but the fix depends on the author's choice, naming the options, and split off any settled part as an `issue` or `todo`. Before, such findings went out as `suggestion`, which hid the decision the author needed to make.
- `format-review-comments` v1.5: own the rule to prefix multiple findings with letters (`a.`, `b.`, …), which `review-pr` v1.12, `review-plan` v1.4, and `review-skill` v1.6 each repeated and now drop.
- `review-pr` v1.13, `review-plan` v1.5, `review-agents-md` v1.5: replace each skill's label table, which restated `format-review-comments`, with a pointer to it plus what counts as blocking for that kind of review. `review-pr` also drops its pointer to the Conventional Comments reference, which `format-review-comments` already reads.

## [Unreleased] — 2026-12-05

### Changed

- `review-skill` v1.5: add a mandatory Leanness dimension that looks for text to cut: content said twice, explanations of what agents already know, references to things that no longer exist, and examples that repeat each other. The other dimensions mostly suggest additions, so reviews made skills longer every pass; this one weighs the additions against what can go.

## [Unreleased] — 2026-12-04

### Changed

- `create-commit` v1.5: pause for confirmation when any file is skipped, since a partial commit may break the build and a flagged secret may be a false positive; otherwise commit without asking, and say why in the intro, which still described the removed confirmation step. Respect files the user already staged instead of staging everything. Scan only added lines of tracked files for secrets, so an existing match doesn't block every later change. Exclude artifacts only when untracked, and include a lock file when its manifest changed. Follow the repo's own commit conventions before the defaults, and cover breaking changes. Warn when committing to the default branch. Handle a failed `git commit` without `--no-verify` or `--amend`, and report the short SHA on success. Drop "stage files" from the triggers, since the skill always commits. Give the reason for never using `git add .`. Exempt `.env.example`, `.env.sample`, and `.env.template` from the file-name block. Use one report format for blocked files. Fix the invocation to `/create-commit` in the skill, AGENTS.md, and README.md, and update examples that named the removed `plan` skill.
- `implement-plan` v1.5: invoke `create-commit` as `/create-commit`, and wait when `create-commit` pauses to confirm a partial commit instead of overriding it.
- `format-review-comments` v1.4: match the [Conventional Comments](https://conventionalcomments.org/) standard. Decorations now go in parentheses, `issue (blocking):`, as the standard's prose and examples show. `chore` now means a process task required before acceptance, as the standard defines it. The made-up table of default blocking statuses and the extra `performance` and `accessibility` decorations are gone. Since the standard sets no defaults, the skill now says to mark blocking status explicitly whenever it matters. It adds the standard's optional `typo`, `polish`, and `quibble` labels, steps for writing new findings (the common case when another skill calls it), rules for choosing labels and decorations, and examples of multiple decorations and a fix in the discussion. Leaving out `praise` is now the skill's default, with the reason stated.
- `audit-skills` v1.3, `implement-plan` v1.4, `review-agents-md` v1.4, `review-plan` v1.3, `review-pr` v1.10, `review-skill` v1.4, `upsert-agents-md` v1.3: write decorations in parentheses (`issue (blocking)`). Drop each skill's own "do not write `praise`" line, since `format-review-comments` now leaves praise out by default.
- `refine-prose` v1.4: refinement must keep the draft's meaning, including its facts, tense, actors, degree, and certainty, since refined text often posts under the user's name. The main example is fixed to match. When another skill calls it, it now returns the refined text to that skill instead of presenting it. A new step 0 handles each kind of input: it asks for text when none is given, and for a file path it proposes changes instead of writing them. Intensifiers and hedges such as "very" and "quite" move out of the filler table: keep them unless cutting them leaves the claim unchanged. Other changes: a broader list of text to leave verbatim (quotes, attribution lines, `Closes #N`, suggested replacements), a stated goal so the checks can be skipped when they hurt readability, a formality default for kinds of text not listed, more trigger phrases, and examples for mixed prose and code, file paths, and no input.
- `audit-skills` v1.2, `implement-plan` v1.3, `review-agents-md` v1.3, `review-plan` v1.2, `review-pr` v1.9, `review-skill` v1.3, `upsert-plan` v2.6: drop the "do not announce" and "do not stop or wait for user input" wording where each skill calls `refine-prose`. `refine-prose` v1.4 now hands the refined text back to the calling skill on its own, so each skill only needs to name its next step.
- `review-pr` v1.8: run `refine-prose` (now step 6) before processing findings (now step 7), so fixes and offers to post start from refined text. Step 8 now refines any comment text it rewords while drafting.
- `upsert-plan` v2.5: in update mode, compose the change-summary comment in step 8 so `refine-prose` polishes it with the plan. Step 9 shows its exact text, attribution line included, for approval, and step 10 posts it with that attribution line.
- `implement-plan` v1.2: apply `refine-prose` to the PR's Summary and Test plan before opening it.
- `review-pr` v1.8: reword the attribution line for comments the user approved to `🤝 Drafted with <agent>, reviewed and posted by me`. The agent helps draft and revise, but the user does the final review and posts. The line for comments the user didn't review is unchanged, so the two lines now differ in who posted the comment.
- Removed `version` from `.claude-plugin/plugin.json`. Claude Code now versions the plugin by commit SHA, so installs with auto-update turned on pick up every push to `main`. Before, the pinned `1.0.0` kept installs on their cached copy until someone bumped the version by hand. Each skill still tracks its own `metadata.version`.
- `review-pr` v1.11, `upsert-plan` v2.7: write the attribution line as a GitHub `> [!NOTE]` callout, so it renders as a box set apart from the comment instead of reading as its first sentence. `upsert-plan` also adopts the `🤝 Drafted with …, reviewed and posted by me` wording that `review-pr` v1.8 introduced, replacing `🤖 Posted by … after my review`.

## [Unreleased] — 2026-12-03

### Changed

- `upsert-skill` v1.8: new skills must give the reason behind each rule that isn't self-evident, and updates must state the reason for any rule they add or change. `references/skill-format.md` gains an "Explain why, not just what" section: pair rules with reasons, explain once instead of repeating emphasis, name the assumptions a rule depends on, and skip the self-evident. A companion "Say whether a list is complete" section asks skills to mark example lists as examples, since agents otherwise stop at a list's edge.
- `review-skill` v1.2: add a mandatory Rationale dimension that checks whether rules carry their reasons and whether lists say if they are complete, so a skill transfers to situations its author didn't anticipate.
- `review-pr` v1.7: add step 8 for posting comments to GitHub. Posting happens only when the user asks. Each comment is drafted for approval first, placed inline when the code is in the diff, and starts with an attribution line saying whether the user reviewed it. Step 6 now auto-fixes findings only on the user's own change; for someone else's PR, it offers to post the findings instead.

## [Unreleased] — 2026-05-02

### Changed

- `upsert-agents-md` v1.2: add a leanness principle to the generation process. Drafting now uses a three-category heuristic (in-source documentation vs `README.md` vs `AGENTS.md`) to decide where each piece of content belongs, and a new dedicated leanness pass (step 4) walks the draft section-by-section to replace prose duplicated from in-source docs with one-line pointers. Self-review gains a leanness check; downstream steps renumbered 5–9.

## [Unreleased] — 2026-04-23

### Changed

- `implement-plan` v1.1: defer all lint, typecheck, and test runs until after `review-pr` completes, and consolidate them into a single dedicated final-validation step (new step 6) with a bounded fix-and-recommit loop (2-retry cap, then escalation). Eliminates redundant validation of intermediate per-task and per-review-fix states. PR-opening renumbered to step 7.

## [Unreleased] — 2026-04-09

### Changed

- Renamed repository from `geemus/skills` to `geemus/hax-yax`; updated plugin manifest name, repository URL, all `/skills:` namespace references to `/hax-yax:`, and example URLs across `README.md`, `AGENTS.md`, and `.agents/skills/upsert-plan/SKILL.md`
- Renamed `manage-plans` → `upsert-plan`: "upsert" more precisely describes the create-or-update operation; singular noun matches single-item-per-invocation behavior
- Renamed `manage-skills` → `upsert-skill`: same rationale — dominant operation is create-or-update a single skill
- Updated all cross-references in SKILL.md files, reference documents, AGENTS.md, and README.md to use the new names

## [1.0.0] — 2026-04-06

### Added

- Six production-ready skills: `create-commit`, `manage-plans`, `format-review-comments`, `manage-skills`, `refine-prose`, `review-pr`
- `.claude-plugin/plugin.json` manifest enabling installation via `claude --plugin-dir` and `claude plugin install`
- `README.md` with installation instructions and per-skill usage reference
- `.claude/skills` symlink for backward-compatible standalone Claude Code discovery
- Reference materials: `skill-format.md`, `conventional-comments-spec.md`, `secret-patterns.md`
