"""Handle OpenCode's internal requests (session title, compaction summary).

OpenCode asks the model for a session title and, when the context fills up, for
a compaction summary that must match an exact Markdown template.  The bot behind
the gateway answers plain questions, not agent templates, and a summary that
does not match the template makes OpenCode fail the compaction with
``Compaction summary did not match the required template``.

Titles are reworded and sent to the bot.  Compaction summaries are built here
from the request transcript instead of being sent: they are deterministic, cost
no bot message, and always match the template.
"""
from __future__ import annotations

import json
import re
from typing import Any

DIGEST_BUDGET = 2500
SUMMARY_CONTEXT_BUDGET = 1400
_LINE = 240
_MAX_FILES = 15

_TITLE_RE = re.compile(
    r"<message>\s*(?P<msg>.*?)\s*</message>.*?reply with only the title",
    re.DOTALL | re.IGNORECASE,
)

# The summary prompt wording changed between OpenCode versions; every variant
# must be recognised, otherwise a compaction request is forwarded to the bot as
# a normal user message and its reply fails the template check.
_SUMMARY_MARKERS = (
    "summarize only what the user and the assistant said and did",
    "summarize the conversation above",
    "structured summary that will be given to another agent",
    "you must use this format for your response",
    "update the existing checkpoint in the conversation above",
    "return only the structured summary",
    "did not fill in the required summary template",
)

_FILE_KEYS = ("path", "filePath", "file_path", "filename", "file")
_PATH_RE = re.compile(r"(?:~|/)[\w.@%+-]+(?:/[\w.@%+-]+)+")


def _text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            str(p.get("text", "")) if isinstance(p, dict) else str(p)
            for p in content
            if isinstance(p, (str, dict))
        )
    return ""


def _one_line(text: str, limit: int = _LINE) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[: limit - 1] + "…"


def _last_user(messages: list[dict[str, Any]]) -> str:
    for message in reversed(messages):
        if message.get("role") == "user":
            return _text(message.get("content"))
    return ""


def title_request(text: str) -> str | None:
    match = _TITLE_RE.search(text)
    if not match:
        return None
    first = _one_line(match.group("msg"), 300) or "a new coding task"
    return f"Give me a 3-5 word title for this task: {first}"


def is_summary_request(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in _SUMMARY_MARKERS)


def digest(messages: list[dict[str, Any]], budget: int = DIGEST_BUDGET) -> str:
    """Compact transcript of the session, newest lines kept when over budget."""
    lines: list[str] = []
    for message in messages:
        role = message.get("role")
        text = _text(message.get("content")).strip()
        if role == "user" and text and not is_summary_request(text):
            lines.append("User: " + _one_line(text))
        elif role == "assistant":
            if text:
                lines.append("Assistant: " + _one_line(text))
            for call in message.get("tool_calls") or []:
                fn = call.get("function") or {}
                args = fn.get("arguments") or ""
                try:
                    parsed = json.loads(args) if isinstance(args, str) else args
                    args = parsed.get("command") or json.dumps(parsed, ensure_ascii=False)
                except (ValueError, AttributeError):
                    pass
                lines.append(f"Ran {fn.get('name', 'tool')}: " + _one_line(str(args), 160))
        elif role == "tool" and text:
            lines.append("Output: " + _one_line(text, 120))

    kept: list[str] = []
    used = 0
    for line in reversed(lines):
        if used + len(line) + 1 > budget:
            kept.append("[earlier steps omitted]")
            break
        kept.append(line)
        used += len(line) + 1
    return "\n".join(reversed(kept))


def _scan(
    messages: list[dict[str, Any]],
) -> tuple[list[str], list[str], list[str]]:
    """Collect user asks, tool actions and files touched by the session."""
    asks: list[str] = []
    actions: list[str] = []
    files: list[str] = []
    seen: set[str] = set()

    def add_file(value: Any) -> None:
        if isinstance(value, str) and value.strip() and value.strip() not in seen:
            seen.add(value.strip())
            files.append(value.strip())

    for message in messages:
        text = _text(message.get("content")).strip()
        if message.get("role") == "user" and text and not is_summary_request(text):
            asks.append(_one_line(text, 300))
        for call in message.get("tool_calls") or []:
            fn = call.get("function") or {}
            name = str(fn.get("name") or "tool")
            args = fn.get("arguments") or ""
            try:
                parsed = json.loads(args) if isinstance(args, str) else args or {}
            except (ValueError, TypeError):
                parsed = {}
            if not isinstance(parsed, dict):
                parsed = {}

            target = ""
            for key in _FILE_KEYS:
                value = parsed.get(key)
                if isinstance(value, str) and value.strip():
                    target = value.strip()
                    break
            command = parsed.get("command")
            if not target and isinstance(command, str):
                match = _PATH_RE.search(command)
                target = match.group(0) if match else _one_line(command, 80)
            actions.append(f"`{name}` {target}".strip())

            for key in _FILE_KEYS:
                add_file(parsed.get(key))
            if target.startswith(("/", "~")):
                add_file(target)

    return asks, actions, files


def _build_summary(messages: list[dict[str, Any]]) -> str:
    """A compaction summary that follows OpenCode's required template."""
    asks, actions, files = _scan(messages)
    objective = asks[0] if asks else "(none)"
    active = asks[-1] if asks else "(none)"
    context = digest(messages, SUMMARY_CONTEXT_BUDGET) or "(none)"
    recent_files = files[-_MAX_FILES:]

    lines = [
        "## Objective",
        f"- {objective}",
        "## Requirements",
        "- (none)",
        "## Decisions",
        "- (none)",
        "## Work State",
        "### Completed",
        *[f"- {action}" for action in (actions[-6:] or ["(none)"])],
        "### Active",
        f"- {active}",
        "### Blocked",
        "- (none)",
        "## Next Move",
        f"1. Continue from the last request: {active}",
        "## Relevant Files",
        *([f"- `{path}`: used in this session" for path in recent_files] or ["- (none)"]),
        "## Important Context",
        *[f"- {line}" for line in context.splitlines()],
    ]
    return "\n".join(line.rstrip() for line in lines)


def compaction_summary(messages: list[dict[str, Any]]) -> str | None:
    """A template-valid summary when the last user turn is a compaction request."""
    last = _last_user(messages)
    if not last or not is_summary_request(last):
        return None
    return _build_summary(messages)


def rewrite(messages: list[dict[str, Any]]) -> str | None:
    """Plain-language prompt for an OpenCode title request, or None."""
    return title_request(_last_user(messages))
