from __future__ import annotations

import unittest

from instnict_gateway.opencode import digest, rewrite

# Exact wording OpenCode sent, taken from the Telegram thread.
TITLE = "Here is the first message of the conversation:\n\n<message>\nfix the login bug in auth.py\n</message>\n\nReply with only the title."
SUMMARY = (
    "You MUST summarize the conversation above into a structured summary that will be given "
    "to another agent to resume the work.\n<template>\n## Objective\n- ...\n</template>"
)
RETRY = "The previous response did not fill in the required summary template. Do not call tools."


class RewriteTest(unittest.TestCase):
    def test_title_rewritten_plainly(self) -> None:
        out = rewrite([{"role": "user", "content": TITLE}])
        self.assertEqual(out, "Give me a 3-5 word title for this task: fix the login bug in auth.py")

    def test_summary_rewritten_with_session_digest(self) -> None:
        messages = [
            {"role": "system", "content": "you are opencode"},
            {"role": "user", "content": "count lines in a.txt"},
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [{"id": "1", "function": {"name": "shell", "arguments": '{"command":"wc -l a.txt"}'}}],
            },
            {"role": "tool", "tool_call_id": "1", "content": "1 a.txt"},
            {"role": "assistant", "content": "1 line."},
            {"role": "user", "content": SUMMARY},
        ]
        out = rewrite(messages)
        self.assertTrue(out.startswith("Summarize this coding session in short bullets"))
        self.assertIn("User: count lines in a.txt", out)
        self.assertIn("Ran shell: wc -l a.txt", out)
        self.assertIn("Output: 1 a.txt", out)
        self.assertIn("Assistant: 1 line.", out)
        for banned in ("You MUST", "<template>", "you are opencode"):
            self.assertNotIn(banned, out)

    def test_summary_retry_also_rewritten(self) -> None:
        out = rewrite([{"role": "user", "content": "hi"}, {"role": "user", "content": RETRY}])
        self.assertTrue(out.startswith("Summarize this coding session"))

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


if __name__ == "__main__":
    unittest.main()
