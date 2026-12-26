"""A JSON text reply is sent without indentation (A105 (i)). Offline: the
bridge to Altium is replaced, and the made-up replies are tools registered for
the test and taken away again."""
import asyncio
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import main  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n  {\n  }"

# What json.loads then json.dumps would not give back as it was: a repeated
# key, long and exponent numbers, NaN, an escape, and text outside ASCII;
# and strings holding the blanks and quotes a careless strip would take
AWKWARD = ('{\n  "a": 1,\n  "a": 2,\n  "big": 123456789012345678901234567890,\n'
           '  "fine": 0.1000000000000000000001,\n  "exp": 1E400,\n  "ten": 1.10,\n'
           '  "nan": NaN,\n  "esc": "\\u00b5  \\"q\\" \\\\",\n  "text": "10 \u00b5F,  \u03a9\\n  x",\r\n\t"e": [ ]\n}')
AWKWARD_COMPACT = ('{"a":1,"a":2,"big":123456789012345678901234567890,'
                   '"fine":0.1000000000000000000001,"exp":1E400,"ten":1.10,'
                   '"nan":NaN,"esc":"\\u00b5  \\"q\\" \\\\","text":"10 \u00b5F,  \u03a9\\n  x","e":[]}')

NOT_JSON = ["Done.\n  Two  lines.", "{\n  not json\n}", "[1, 2] and more", "  42  ", '"a  b"', "",
            "[" * 100000]


class CompactReplyTest(unittest.TestCase):
    def reply(self, value, sync=False):
        """call_tool's content for a registered tool that returns value."""
        if sync:
            def probe_reply() -> str:
                return value
        else:
            async def probe_reply(ctx: main.Context) -> str:
                return value
        self.assertIs(main._tool()(probe_reply), probe_reply, "a direct call is not wrapped")
        try:
            return asyncio.run(main.mcp.call_tool("probe_reply", {}))
        finally:
            del main.mcp._tool_manager._tools["probe_reply"]

    def test_a_tools_reply_is_compact_and_equal(self):
        nets = [f"NET_{i}" for i in range(200)] + ["+3V3 \u00b5"]

        async def bridge(command, params):
            return {"success": True, "result": nets}

        with mock.patch.object(main.altium_bridge, "execute_command", bridge):
            sent = asyncio.run(main.mcp.call_tool("get_all_nets", {}))[0].text
            direct = asyncio.run(main.get_all_nets(None))
        self.assertEqual(json.loads(sent), nets)
        self.assertEqual(direct, json.dumps(nets, indent=2), "a direct call is not changed")
        self.assertNotIn("\n", sent, f"{len(sent)} characters, indented")
        self.assertEqual(len(sent), len(json.dumps(nets, separators=(",", ":"))))

    def test_nothing_of_the_content_changes(self):
        for sync in (False, True):
            with self.subTest(sync=sync):
                self.assertEqual(self.reply(AWKWARD, sync)[0].text, AWKWARD_COMPACT)

    def test_what_is_not_an_object_or_a_list_goes_through(self):
        for text in NOT_JSON:
            with self.subTest(text[:20]):
                self.assertEqual(self.reply(text)[0].text, text)

    def test_a_mixed_reply_keeps_its_picture(self):
        picture = main.MCPImage(data=PNG, format="png")
        plain = main.mcp._tool_manager.get_tool("get_all_nets").fn_metadata.convert_result(picture)
        content = self.reply([json.dumps({"k": [1, 2]}, indent=1), picture, "a  note\n", picture])
        self.assertEqual([c.type for c in content], ["text", "image", "text", "image"])
        self.assertEqual(content[0].text, '{"k":[1,2]}')
        self.assertEqual(content[1], plain[0])
        self.assertEqual(content[2].text, "a  note\n")
        self.assertEqual(content[3], plain[0])

    def test_every_tool_is_registered_through_the_wrapper(self):
        for tool in main.mcp._tool_manager.list_tools():
            with self.subTest(tool.name):
                direct = getattr(main, tool.name)
                self.assertIsNot(tool.fn, direct)
                self.assertIs(tool.fn.__wrapped__, direct)
                self.assertEqual(tool.description, direct.__doc__)


if __name__ == "__main__":
    unittest.main()
