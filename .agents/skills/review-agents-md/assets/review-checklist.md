# Review AGENTS.md — Per-Dimension Checklist

Reference this checklist during step 4 of the `review-agents-md` skill. Work through each dimension in order. The general checks, such as clear wording, conflicting rules, and repeated text, belong to `review-prompt`, which step 3 runs. Mark each item as a finding only when it is missing, incorrect, or unclear.

The items under each dimension are starting points, not a complete checklist: also flag anything else that would make the file less effective for an agent.

---

## Dimension 1: Completeness

Does the file cover every topic an agent needs to operate correctly?

- [ ] **Repository purpose** — states the repo's goal and domain explicitly
- [ ] **Directory structure** — names what an agent can't learn by listing the directory, such as where key content lives, symlinks, and generated or off-limits paths
- [ ] **Build, test, and lint commands** — names the exact commands an agent runs to verify a change
- [ ] **Coding conventions** — names the language(s), formatting rules, and style constraints
- [ ] **Git workflow** — covers branch naming, commit message format, and PR process
- [ ] **Available tools and scripts** — lists CLIs, scripts, and external tools an agent may use
- [ ] **Security constraints** — documents secrets management rules, destructive-operation guards, and any off-limits actions
- [ ] **Environment / setup** — mentions required dependencies or environment variables where applicable

**Severity guidance:**
- Missing section that would cause unsafe or incorrect agent behavior → `issue (blocking)`
- Missing section that would cause suboptimal but recoverable behavior → `suggestion`

---

## Dimension 2: Accuracy (cross-referencing)

Does every reference in the file point to something that actually exists, and is what the file says about the repo true? This dimension checks one direction: from the file to the repo. Freshness checks the other.

### File and directory paths
- [ ] Extract all paths mentioned (absolute and relative)
- [ ] For each path, list files (e.g., with `Glob` or `ls`) to confirm it exists

### Branch names
- [ ] Verify the stated default branch matches `git symbolic-ref --short refs/remotes/origin/HEAD` (or `gh repo view --json defaultBranchRef`)
- [ ] For branch naming patterns (`<author>/<desc>`), check that recent branches (`git branch -a`) follow them; do not look for the pattern as a literal branch name, since it describes names rather than naming a branch

### Tool and CLI names
- [ ] Extract every tool, command, or script name referenced
- [ ] Run `which <tool>` or check PATH availability

### Skill and internal cross-references
- [ ] For any skill or file referenced by name or path, including every row of a skills table, confirm it exists

### Statements, examples, and commands
- [ ] Compare each claim about the repo, such as how it is versioned or what a tool is used for, with the files that show it
- [ ] Check that examples follow the conventions they illustrate
- [ ] Read what each documented command does, and confirm it gives the stated result; don't run commands that change anything, since the review is read-only

**Severity guidance:**
- Path, skill, or file reference clearly does not exist and is not external → `issue`
- Statement, example, or command contradicts the repo or gives a wrong result → `issue`, or `issue (blocking)` if following it would be unsafe
- Path may be external, generated, or environment-specific → `question`
- Branch name mismatch → `suggestion`
- Tool not found locally → `question`, since it may exist in the user's environment but not the agent's

---

## Dimension 3: Freshness

Is everything in the repo that an agent needs mentioned in the file? This is the reverse of Accuracy: Accuracy flags references to things that don't exist, so don't report those again here.

- [ ] **Directory structure** — compare the documented layout against the repo; flag top-level directories an agent would need but the file omits
- [ ] **Skills table** (if present) — flag skill directories that exist but have no entry
- [ ] **Tools and scripts** — flag scripts, `Makefile` targets, or package scripts an agent would use but the file omits
- [ ] **Conventions in use** — flag conventions the repo follows (e.g., a commit format visible in `git log`) that the file doesn't state

**Severity guidance:**
- Undocumented item an agent needs to work correctly → `suggestion`

---

## Dimension 4: Scope coherence

Is the file focused on agent guidance?

- [ ] **No README duplication** — content that belongs in `README.md` (installation, marketing, API docs) is not duplicated here without agent-specific framing
- [ ] **No CHANGELOG content** — version history or release notes do not appear here
- [ ] **Single audience** — the file addresses agent behavior, not human onboarding in parallel
- [ ] **Appropriate depth** — sections are detailed enough for agent use but not padded with background that agents do not need

**Severity guidance:**
- Content that belongs in another file → `suggestion`
- Redundant or padded content → `nitpick`

---

## Dimension 5: Leanness

Could the file lose text without changing how an agent behaves? Every line is one more thing an agent reads and a maintainer keeps consistent, and a rule stated in two places tends to drift until the copies disagree.

> *Heuristic: if a future agent could find this information another way, it should not also appear in full here. Replace with a pointer.*

### Detect text the agent already has

- [ ] **Delivered another way** — content the agent already receives, such as skill descriptions it loads with each skill or a directory tree it can list itself (copies of `README.md` belong to Scope coherence)

### Detect duplication with source documentation

- [ ] **Identify candidate sections** — locate sections that describe specific code units (modules, packages, classes, functions, types, callbacks, structs, byte-level layouts, error codes, symbol tables, or API surfaces)
- [ ] **Locate the authoritative source** — for each candidate, find the corresponding source file (search the repo, then read the file's docstring, doc comment, header comment, or language-native annotation such as JSDoc, Rustdoc, Godoc, `@moduledoc`)
- [ ] **Compare wording** — check whether the AGENTS.md prose repeats the source documentation verbatim, near-verbatim, or only paraphrases the same facts
- [ ] **Check for implementation details** — flag content that belongs in the source itself (callback contracts, struct field tables, byte-level schemas, exhaustive symbol enumerations) rather than the agent instructions

### Pointer test

For each candidate section, ask: *Could this section be replaced with a one-line pointer to the authoritative source without losing agent-usable information?* If yes, the section is a leanness finding.

A "pointer" looks like:

```
See the doc comment for `Foo` at `src/foo.ts`.
```

### Severity guidance

This also covers the text to cut that `review-prompt` finds, such as a rule stated twice in the file or an explanation of a public spec. Those are a `suggestion`.

- **`suggestion`** — *pointer preferred*: section could be a one-line pointer to source documentation, but the full prose is defensible (e.g. provides agent-specific framing, summarizes for quick reference)
- **`issue`** — *verbatim duplicate*: section repeats source documentation verbatim or near-verbatim, creating two places to maintain the same information
- **`issue (blocking)`** — *bloat impairs usability* (rare): the file has grown so large from accumulated duplication that an agent struggles to locate actionable guidance

Use `issue` rather than `suggestion` when the file disagrees with the source it repeats. Two rules within the file that contradict each other are `issue (blocking)`, as step 5 says.

### What is not a leanness finding

- Brief summaries that orient an agent before pointing to the source (these aid navigation)
- Cross-cutting conventions that span multiple files (these have no single authoritative source to point to)
- Workflow guidance that happens to reference symbol names (the focus is on the workflow, not on duplicating the source's own documentation)
