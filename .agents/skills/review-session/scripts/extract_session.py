#!/usr/bin/env python3
"""Reduce a Claude Code session transcript to a short, labeled extract.

Usage: extract_session.py [SESSION_ID | TRANSCRIPT.jsonl] --out DIR

Without a session, uses CLAUDE_CODE_SESSION_ID. Looks for session IDs in every
project directory under CLAUDE_CONFIG_DIR (default ~/.claude), because each
worktree has its own. Needs only the Python 3 standard library.

Writes to DIR, which must be new or empty:
  extract.md   the session, one labeled entry per event, with line numbers
  skills/      the text of each skill that ran, as it ran

The transcript format is undocumented and changes between releases. Anything
unrecognized is counted in the extract rather than dropped silently, and a
file with no messages is an error rather than an empty extract.
"""

import argparse
import collections
import json
import os
import re
import sys
from pathlib import Path

# Record types known to hold bookkeeping rather than conversation. A type
# missing from these sets is reported as unrecognized, so a format change shows.
IGNORED_TYPES = {
    "ai-title", "api-request", "api-request-blob", "api-request-route",
    "api-request-shape", "atis-latch", "call-started", "cost-state",
    "custom-title", "data-flow-records", "declined-call", "derived-from",
    "file-history-delta", "file-history-snapshot", "last-prompt", "mode",
    "permission-mode", "pr-link", "progress", "relocated", "session-owner",
    "summary", "tools-used", "worktree-state",
    # Queued input appears again as a user record or attachment on delivery.
    "queue-operation",
}
IGNORED_SUBTYPES = {
    "away_summary", "compact_boundary", "local_command", "turn_duration",
}
IGNORED_ATTACHMENTS = {
    "agent_listing_delta", "auto_mode", "command_permissions",
    "compact_file_reference", "credential_org", "critical_system_reminder",
    "date", "deferred_tools_delta", "deferred_tools_record",
    "environment", "file", "instructions",
    "mcp_instructions_delta", "model", "prompt_snapshot",
    "remote_session_change", "session_context", "silent_turn_reminder",
    "skill_listing", "skill_mention", "thinking_drop", "total_tokens_reminder",
}
SKILL_PREFIX = "Base directory for this skill:"

LIMIT_INPUT = 1200
LIMIT_RESULT = 300
LIMIT_ERROR = 1000
LIMIT_INJECTED = 1500


class ExtractError(Exception):
    pass


def config_dir():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def find_transcript(session):
    if not session:
        session = os.environ.get("CLAUDE_CODE_SESSION_ID")
        if not session:
            raise ExtractError(
                "no session given and CLAUDE_CODE_SESSION_ID is not set")
    if session.endswith(".jsonl") or os.sep in session:
        path = Path(session).expanduser()
        if not path.is_file():
            raise ExtractError(f"no transcript at {path}")
        return path
    # The ID goes into a glob, so refuse anything that could widen the match.
    if not re.fullmatch(r"[A-Za-z0-9_-]+", session):
        raise ExtractError(f"not a session ID or .jsonl path: {session!r}")
    projects = config_dir() / "projects"
    matches = sorted(projects.glob(f"*/{session}.jsonl"))
    if not matches:
        raise ExtractError(f"no transcript for session {session} in {projects}")
    if len(matches) > 1:
        raise ExtractError(
            f"session {session} has several transcripts; pass one path:\n  "
            + "\n  ".join(map(str, matches)))
    return matches[0]


def shorten(text, limit):
    """Keep the start and end, since errors often come last."""
    if len(text) <= limit:
        return text
    head, tail = limit * 2 // 3, limit // 3
    return f"{text[:head]} [… {len(text) - head - tail} characters cut …] {text[-tail:]}"


def text_of(content):
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            block if isinstance(block, str)
            else str(block.get("text") or "") if block.get("type") == "text"
            else f"[{block.get('type', 'unknown')}]"
            for block in content if isinstance(block, (str, dict)))
    return json.dumps(content, ensure_ascii=False)


def as_dict(value):
    return value if isinstance(value, dict) else {}


class Extractor:
    def __init__(self):
        self.entries = []
        self.counts = collections.Counter()
        self.unrecognized = collections.Counter()
        self.tools = {}         # tool use ID -> (tool name, line number)
        self.skills = {}        # skill text -> (file name, skill name)
        self.skill_runs = []    # (line number, file name)

    def add(self, line, label, text=""):
        self.counts[label.split(" (")[0]] += 1
        # Indent every continuation line, so quoted text that looks like an
        # entry can't be mistaken for one.
        body = "\n".join(text.strip().splitlines())
        # "T" for transcript line: labeled "L", reviewers cited the line numbers
        # their file viewer showed instead.
        self.entries.append(
            f"[T{line}] {label}" + (": " + body.replace("\n", "\n    ") if body else ""))

    def feed(self, line, record):
        kind = record.get("type")
        if kind == "user":
            self.user(line, record)
        elif kind == "assistant":
            self.assistant(line, record)
        elif kind == "attachment":
            self.attachment(line, as_dict(record.get("attachment")))
        elif kind == "system":
            subtype = record.get("subtype")
            if record.get("content") and subtype not in IGNORED_SUBTYPES:
                self.add(line, f"HARNESS ({subtype})",
                         shorten(text_of(record["content"]), LIMIT_RESULT))
        elif kind not in IGNORED_TYPES:
            self.unrecognized[f"record type {kind}"] += 1

    def assistant(self, line, record):
        content = as_dict(record.get("message")).get("content")
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        for block in content or []:
            kind = as_dict(block).get("type")
            if kind == "text":
                if (block.get("text") or "").strip():
                    label = "API ERROR" if record.get("isApiErrorMessage") else "ASSISTANT"
                    self.add(line, label, block["text"])
            elif kind == "tool_use":
                name = block.get("name", "unknown")
                self.tools[block.get("id")] = (name, line)
                given = json.dumps(block.get("input"), ensure_ascii=False)
                # These are messages in all but name: what the user was asked,
                # and what a subagent reported. Keep them whole.
                whole = name in ("AskUserQuestion", "SubagentHandback")
                limit = len(given) if whole else LIMIT_INPUT
                self.add(line, f"TOOL CALL ({name})", shorten(given, limit))
            elif kind not in ("thinking", "redacted_thinking"):
                self.unrecognized[f"assistant block {kind}"] += 1

    def user(self, line, record):
        content = as_dict(record.get("message")).get("content")
        if isinstance(content, list):
            for block in content:
                if as_dict(block).get("type") == "tool_result":
                    self.tool_result(line, record, block)
            content = [b for b in content if as_dict(b).get("type") != "tool_result"]
            if not content:
                return
        text = text_of(content)
        if text.strip():
            self.message(line, record, text)

    def tool_result(self, line, record, block):
        name, call_line = self.tools.get(block.get("tool_use_id"), ("unknown", None))
        text = text_of(block.get("content"))
        about = f"{name}, call at T{call_line}" if call_line else name
        if record.get("toolDenialKind") == "user-rejected":
            self.add(line, f"USER REJECTED TOOL ({about})", text)
        elif block.get("is_error"):
            self.add(line, f"TOOL ERROR ({about})", shorten(text, LIMIT_ERROR))
        elif name == "AskUserQuestion":
            self.add(line, f"USER ANSWERED ({about})", text)
        else:
            self.add(line, f"TOOL RESULT ({about})", shorten(text, LIMIT_RESULT))

    def message(self, line, record, text):
        """Label a user record by who wrote it. Only an explicit marker makes
        it the user's: guessing would put words in their mouth."""
        origin = as_dict(record.get("origin")).get("kind")
        stripped = text.lstrip()
        if record.get("isCompactSummary"):
            self.add(line, "COMPACTION SUMMARY (written by the model)",
                     shorten(text, LIMIT_INJECTED))
        elif self.is_skill_text(record, stripped):
            self.skill(line, record, text)
        elif origin == "human":
            self.human(line, record.get("promptSource"), text)
        elif origin == "peer":
            self.add(line, "AGENT MESSAGE", shorten(text, LIMIT_INJECTED))
        elif origin == "task-notification":
            self.add(line, "TASK NOTIFICATION", shorten(text, LIMIT_RESULT))
        elif origin:
            self.add(line, f"UNKNOWN ORIGIN ({origin})", shorten(text, LIMIT_INJECTED))
        elif stripped.startswith("[Request interrupted by user"):
            self.add(line, "USER INTERRUPTED", text)
        elif stripped.startswith(("<command-name>", "<local-command-", "<bash-")):
            self.add(line, "LOCAL COMMAND (run in the client, not a request)",
                     shorten(text, LIMIT_RESULT))
        elif record.get("isMeta"):
            self.add(line, "HARNESS", shorten(text, LIMIT_RESULT))
        elif record.get("isSidechain"):
            self.add(line, "CALLER PROMPT (written by the parent agent)", text)
        else:
            # "sdk" is a prompt passed to `claude -p` or the SDK, which a person
            # or a program may have written.
            via = record.get("turnOrigin")
            self.add(line, "UNKNOWN ORIGIN" + (f" ({via})" if via else ""),
                     shorten(text, LIMIT_INJECTED))

    def human(self, line, source, text):
        note = {
            "suggestion_accepted": " (accepted a suggested prompt)",
            "queued": " (queued while the agent worked)",
        }.get(source, "")
        command = re.search(r"<command-name>(.*?)</command-name>", text, re.S)
        if command and text.lstrip().startswith("<command-"):
            args = re.search(r"<command-args>(.*)</command-args>", text, re.S)
            text = f"{command[1].strip()} {args[1].strip() if args else ''}"
        self.add(line, "USER" + note, text)

    def is_skill_text(self, record, text):
        if not record.get("isMeta"):
            return False
        tool = self.tools.get(record.get("sourceToolUseID"), ("",))[0]
        return bool(record.get("invokedSkill")) or text.startswith(SKILL_PREFIX) \
            or (tool == "Skill" and not text.startswith("(Re-invocation"))

    def skill(self, line, record, text):
        name = as_dict(record.get("invokedSkill")).get("name")
        if not name:
            first = text.strip().splitlines()[0]
            name = Path(first[len(SKILL_PREFIX):].strip()).name \
                if first.startswith(SKILL_PREFIX) else "unnamed"
        # Arguments differ per run and appear in the call, so leave them out
        # to store a skill that ran several times only once.
        body = re.sub(r"\n\s*ARGUMENTS: (?!.*\n\s*ARGUMENTS: ).*", "", text, flags=re.S)
        body = body.strip() + "\n"
        if body not in self.skills:
            safe = re.sub(r"[^A-Za-z0-9_-]+", "-", name).strip("-") or "unnamed"
            self.skills[body] = (f"{len(self.skills) + 1:02d}-{safe}.md", name)
        filename = self.skills[body][0]
        self.skill_runs.append((line, filename))
        self.add(line, f"SKILL TEXT ({name})", f"see skills/{filename}")

    def attachment(self, line, item):
        kind = item.get("type")
        if kind == "queued_command":
            text = text_of(item.get("prompt"))
            origin = as_dict(item.get("origin")).get("kind")
            if origin == "human":
                self.human(line, "queued", text)
            elif origin == "peer":
                self.add(line, "AGENT MESSAGE", shorten(text, LIMIT_INJECTED))
            elif origin == "task-notification" or item.get("commandMode") == "task-notification":
                self.add(line, "TASK NOTIFICATION", shorten(text, LIMIT_RESULT))
            else:
                self.add(line, f"UNKNOWN ORIGIN ({origin or 'queued'})",
                         shorten(text, LIMIT_INJECTED))
        elif kind in ("hook_additional_context", "hook_system_message"):
            self.add(line, "HOOK", shorten(text_of(item.get("content")), LIMIT_RESULT))
        elif kind == "invoked_skills":
            # Compaction reloads skills that already ran; their text is saved
            # where they first ran.
            self.add(line, "HARNESS (skills reloaded after compaction)", ", ".join(
                str(as_dict(s).get("name")) for s in item.get("skills") or []))
        elif kind == "edited_text_file":
            # The user fixing the agent's work by hand looks like this, but so
            # does a linter or a shell command.
            self.add(line, "FILE CHANGED (author unknown)", shorten(
                f"{item.get('filename')}\n{text_of(item.get('snippet'))}", LIMIT_RESULT))
        elif kind not in IGNORED_ATTACHMENTS:
            self.unrecognized[f"attachment {kind}"] += 1


def find_subagents(transcript, tools):
    """List this session's subagent transcripts as (path, description)."""
    found = []
    for path in sorted((transcript.with_suffix("") / "subagents").rglob("agent-*.jsonl")):
        try:
            meta = as_dict(json.loads(path.with_suffix(".meta.json").read_text("utf-8")))
        except (OSError, ValueError):
            meta = {}
        about = str(meta.get("description") or "no description")
        call_line = tools.get(meta.get("toolUseId"), (None, None))[1]
        found.append((path, about + (f", started at T{call_line}" if call_line else "")))
    return found


def write_private(path, text):
    # O_EXCL refuses an existing file or symlink; 0600 keeps others out.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:
        f.write(text)


def prepare_out(out):
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ExtractError(f"--out must be a new or empty directory: {out}")
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    out.chmod(0o700)


def run(session, out):
    transcript = find_transcript(session)
    extractor = Extractor()
    total = 0
    with open(transcript, encoding="utf-8", errors="replace") as f:
        for total, raw in enumerate(f, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except ValueError:
                record = None
            if not isinstance(record, dict):
                extractor.unrecognized["unreadable line"] += 1
                continue
            try:
                extractor.feed(total, record)
            except (AttributeError, KeyError, TypeError, ValueError):
                # One odd record shouldn't cost the whole extract.
                extractor.unrecognized[f"malformed {record.get('type')} record"] += 1

    unrecognized = ", ".join(
        f"{name} ×{n}" for name, n in extractor.unrecognized.most_common()) or "none"
    # Subagent and `claude -p` sessions can hold only a prompt and tool calls,
    # so accept any sign of a conversation, not just the user's messages.
    if not any(extractor.counts[label] for label in (
            "USER", "ASSISTANT", "CALLER PROMPT", "UNKNOWN ORIGIN", "TOOL CALL")):
        raise ExtractError(
            f"no messages or replies in {transcript} ({total} lines; "
            f"unrecognized: {unrecognized}). It may not be a session "
            "transcript, or the format may have changed")

    subagents = find_subagents(transcript, extractor.tools)
    header = [
        "# Session extract", "",
        f"- Transcript: {transcript}",
        "- [T<n>] is the transcript line an entry came from, not a line of this file. Cite it as T<n>. "
        "Indented lines continue the entry above.",
        "- Only entries that start with USER come from the user, and the client adds wording around rejections and answers. "
        "UNKNOWN ORIGIN means the transcript doesn't say who wrote it.",
        "- Long tool inputs, results, and injected text are cut where marked. Thinking is left out.",
        "- Entries: " + ", ".join(f"{k} {n}" for k, n in extractor.counts.most_common()),
        f"- Unrecognized, not shown: {unrecognized}",
        "- Skill texts: " + (", ".join(n for n, _ in extractor.skills.values()) or "none"),
        "- Subagent transcripts, not included (extract one by passing its path):"
        + ("".join(f"\n  - {p} ({about})" for p, about in subagents) or " none"),
        "", "## Entries", "",
    ]
    prepare_out(out)
    if extractor.skills:
        (out / "skills").mkdir(mode=0o700)
        for body, (filename, _) in extractor.skills.items():
            write_private(out / "skills" / filename, body)
    extract = "\n".join(header) + "\n".join(extractor.entries) + "\n"
    write_private(out / "extract.md", extract)

    print(f"Extract: {out / 'extract.md'} ({len(extract):,} characters)")
    print(f"Transcript: {transcript} ({total} lines)")
    print(f"User messages: {extractor.counts['USER']}; skills: {len(extractor.skills)}; "
          f"subagents: {len(subagents)}; unrecognized: {unrecognized}")


def main():
    parser = argparse.ArgumentParser(
        description="Reduce a Claude Code session transcript to a short, labeled extract.")
    parser.add_argument("session", nargs="?",
                        help="session ID or .jsonl path (default: $CLAUDE_CODE_SESSION_ID)")
    parser.add_argument("--out", required=True, type=Path,
                        help="new or empty directory to write to")
    args = parser.parse_args()
    try:
        run(args.session, args.out.expanduser().absolute())
    except (ExtractError, OSError) as error:
        print(f"extract_session.py: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
