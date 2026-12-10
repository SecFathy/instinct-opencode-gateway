"""Reword OpenCode's internal requests (session title, compaction summary).

The bot ignores agent-style templates ("You MUST summarize ... <template>",
"<message>...</message> Reply with only the title.") but answers the same
request asked in plain words, so these are rewritten before they are sent.
"""
from __future__ import annotations

import json
import re
from typing import Any

DIGEST_BUDGET = 2500
_LINE = 240

_TITLE_RE = re.compile(
    r"<message>\s*(?P<msg>.*?)\s*</message>.*?reply with only the title",
    re.DOTALL | re.IGNORECASE,
)
_SUMMARY_MARKERS = (
    "summarize the conversation above",
    "structured summary that will be given to another agent",
    "did not fill in the required summary template",
)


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


def summary_request(messages: list[dict[str, Any]]) -> str:
    session = digest(messages) or "(nothing yet)"
    return (
        "Summarize this coding session in short bullets: the goal, what was done, "
        "and what is left to do. Use only what is below.\n\n" + session
    )


def rewrite(messages: list[dict[str, Any]]) -> str | None:
    """Plain-language prompt for an OpenCode internal request, or None."""
    last = ""
    for message in reversed(messages):
        if message.get("role") == "user":
            last = _text(message.get("content"))
            break
    if not last:
        return None
    if is_summary_request(last):
        return summary_request(messages)
    return title_request(last)
