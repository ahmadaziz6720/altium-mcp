"""An argument a tool does not have is refused (A86). Offline: the tool's
function is replaced by one that only records what it was given."""
import asyncio
import os
import sys
import unittest
from unittest import mock

from mcp import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import main  # noqa: E402

SAMPLES = {"string": "x", "integer": 5, "number": 1.5, "boolean": True, "array": ["a"], "object": {"k": "v"}}


def kind(schema):
    """The first type a property's schema allows, "null" aside."""
    for part in schema.get("anyOf", [schema]):
        types_ = part.get("type")
        for name in types_ if isinstance(types_, list) else [types_]:
            if name not in (None, "null"):
                return name
    return "string"


class UnknownArgumentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = main.mcp._tool_manager.list_tools()

    def run_tool(self, tool, call):
        """(the reply's text or the refusal, what the function was given)."""
        given = []

        async def record(**kwargs):
            kwargs.pop(tool.context_kwarg, None)
            given.append(kwargs)
            return "ran"

        with mock.patch.object(tool, "fn", record), mock.patch.object(tool, "is_async", True):
            try:
                return asyncio.run(call())[0].text, given
            except Exception as e:
                return str(e), given

    def call(self, name, args):
        tool = main.mcp._tool_manager.get_tool(name)
        return self.run_tool(tool, lambda: main.mcp.call_tool(name, args))

    def own_arguments(self, tool):
        return {name: SAMPLES[kind(schema)] for name, schema in tool.parameters.get("properties", {}).items()}

    def test_a_misspelt_argument_is_refused_and_named(self):
        text, given = self.call("set_component_position",
                                {"cmp_designator": "R1", "x": 100, "y": 200, "rotaton": 90})
        self.assertEqual(given, [], f"the tool ran without the argument: {text}")
        for word in ("set_component_position", "unknown argument rotaton", "rotation?",
                     "cmp_designator, x, y, rotation", "Nothing was run"):
            self.assertIn(word, text)

    def test_every_tool_refuses_a_name_it_does_not_have(self):
        for tool in self.tools:
            with self.subTest(tool.name):
                args = self.own_arguments(tool)
                text, given = self.call(tool.name, {**args, "no_such_argument": 1})
                self.assertEqual(given, [], "the tool ran")
                self.assertIn("unknown argument no_such_argument", text)
                for name in args:
                    self.assertIn(name, text)
                if not args:
                    self.assertIn("takes no arguments", text)

    def test_every_tool_takes_its_own_arguments(self):
        for tool in self.tools:
            with self.subTest(tool.name):
                args = self.own_arguments(tool)
                text, given = self.call(tool.name, args)
                self.assertEqual(text, "ran")
                self.assertEqual(given, [args])

    def test_lists_and_numbers_sent_as_text(self):
        text, given = self.call("move_components",
                                {"cmp_designators": '["R1","R2"]', "x_offset": "5", "y_offset": "2.5"})
        self.assertEqual(text, "ran")
        self.assertEqual(given[0]["cmp_designators"], ["R1", "R2"])
        self.assertEqual((given[0]["x_offset"], given[0]["y_offset"]), (5.0, 2.5))

    def test_the_context_is_not_the_callers(self):
        text, given = self.call("get_all_nets", {"ctx": "x"})
        self.assertEqual(given, [])
        self.assertIn("unknown argument ctx", text)

    def test_a_clients_meta_is_beside_the_arguments(self):
        # As a client sends it: _meta in the request's params, with a key of
        # its own, never among the arguments
        request = types.CallToolRequest.model_validate({"method": "tools/call", "params": {
            "name": "get_all_nets", "arguments": {}, "_meta": {"progressToken": 1, "client/own": "x"}}})
        handler = main.mcp._mcp_server.request_handlers[types.CallToolRequest]
        tool = main.mcp._tool_manager.get_tool("get_all_nets")

        async def call():
            result = (await handler(request)).root
            self.assertFalse(result.isError, result.content)
            return result.content

        text, given = self.run_tool(tool, call)
        self.assertEqual((text, given), ("ran", [{}]))

    def test_the_schema_is_not_changed(self):
        for tool in asyncio.run(main.mcp.list_tools()):
            self.assertNotIn("additionalProperties", tool.inputSchema, tool.name)


if __name__ == "__main__":
    unittest.main()
