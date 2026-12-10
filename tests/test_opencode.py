from __future__ import annotations

import unittest

from instnict_gateway.opencode import compaction_summary, digest, rewrite

# Exact wording OpenCode sent, taken from the Telegram thread.
TITLE = "Here is the first message of the conversation:\n\n<message>\nfix the login bug in auth.py\n</message>\n\nReply with only the title."
SUMMARY = (
    "Summarize only what the user and the assistant said and did.\n"
    "You MUST use this format for your response (you may omit sections that aren't applicable).\n"
    "<template>\n## Objective\n- ...\n</template>\n"
    "Return only the structured summary in the requested format."
)
RETRY = "The previous response did not fill in the required summary template. Do not call tools."

HISTORY = [
    {"role": "system", "content": "you are opencode"},
    {"role": "user", "content": "count lines in a.txt"},
    {
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {"id": "1", "function": {"name": "shell", "arguments": '{"command":"wc -l /tmp/a.txt"}'}}
        ],
    },
    {"role": "tool", "tool_call_id": "1", "content": "1 a.txt"},
    {"role": "assistant", "content": "1 line."},
]


class RewriteTest(unittest.TestCase):
    def test_title_rewritten_plainly(self) -> None:
        out = rewrite([{"role": "user", "content": TITLE}])
        self.assertEqual(out, "Give me a 3-5 word title for this task: fix the login bug in auth.py")

    def test_normal_messages_untouched(self) -> None:
        self.assertIsNone(rewrite([{"role": "user", "content": "list the files"}]))
        self.assertIsNone(rewrite([{"role": "user", "content": "what is a <message> tag?"}]))
        self.assertIsNone(rewrite([]))

    def test_digest_keeps_newest_within_budget(self) -> None:
        messages = [{"role": "user", "content": f"step {i} " + "x" * 200} for i in range(40)]
        out = digest(messages, budget=600)
        self.assertLessEqual(len(out), 700)
        self.assertIn("step 39", out)
        self.assertTrue(out.startswith("[earlier steps omitted]"))


class CompactionTest(unittest.TestCase):
    def test_current_prompt_is_recognised(self) -> None:
        out = compaction_summary([*HISTORY, {"role": "user", "content": SUMMARY}])
        self.assertIsNotNone(out)

    def test_retry_prompt_is_recognised(self) -> None:
        out = compaction_summary([{"role": "user", "content": "hi"}, {"role": "user", "content": RETRY}])
        self.assertIsNotNone(out)

    def test_older_prompt_wording_is_recognised(self) -> None:
        legacy = (
            "You MUST summarize the conversation above into a structured summary that will be "
            "given to another agent to resume the work."
        )
        self.assertIsNotNone(compaction_summary([{"role": "user", "content": legacy}]))

    def test_summary_matches_required_template(self) -> None:
        out = compaction_summary([*HISTORY, {"role": "user", "content": SUMMARY}]) or ""
        for heading in (
            "## Objective",
            "## Requirements",
            "## Decisions",
            "## Work State",
            "### Completed",
            "### Active",
            "### Blocked",
            "## Next Move",
            "## Relevant Files",
            "## Important Context",
        ):
            self.assertIn(f"\n{heading}\n", f"\n{out}\n")

    def test_summary_carries_the_session(self) -> None:
        out = compaction_summary([*HISTORY, {"role": "user", "content": SUMMARY}]) or ""
        self.assertIn("count lines in a.txt", out)
        self.assertIn("`shell`", out)
        self.assertIn("/tmp/a.txt", out)
        self.assertIn("User: count lines in a.txt", out)
        for banned in ("You MUST", "<template>", "you are opencode"):
            self.assertNotIn(banned, out)

    def test_normal_message_is_not_a_summary(self) -> None:
        self.assertIsNone(compaction_summary([*HISTORY, {"role": "user", "content": "list files"}]))
        self.assertIsNone(compaction_summary([]))


if __name__ == "__main__":
    unittest.main()
