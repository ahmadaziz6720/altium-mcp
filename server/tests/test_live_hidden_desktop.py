"""Live test of ALTIUM_MCP_HIDDEN_DESKTOP: the server, started through
start_server.py as a client starts it, and its Altium on a desktop that is not
on the screen. Run from the user's own desktop, not with hidden_desktop.py run:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_hidden_desktop -v

It starts an Altium there when none runs (about 50 s) and leaves it open;
`python hidden_desktop.py close` closes it. An Altium on the user's desktop is
not used and may be open meanwhile. It works on a copy of an example.
"""
import asyncio
import ctypes
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from collections import Counter
from pathlib import Path

SERVER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SERVER))

import altium_install  # noqa: E402
import hidden_desktop  # noqa: E402
import win_processes  # noqa: E402

LIVE = os.environ.get("ALTIUM_LIVE") == "1"
EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
USERS_FOLDER = Path("C:/Users/Public/altium_mcp")


class Front:
    """Reads which process has the user's foreground, every 4 ms."""

    def __init__(self):
        self.seen = Counter()
        self._stop = threading.Event()

    def _run(self):
        user32 = ctypes.WinDLL("user32")
        user32.GetForegroundWindow.restype = ctypes.c_void_p
        while not self._stop.is_set():
            pid = ctypes.c_ulong()
            hwnd = user32.GetForegroundWindow()
            if hwnd:
                user32.GetWindowThreadProcessId(ctypes.c_void_p(hwnd), ctypes.byref(pid))
            self.seen[pid.value] += 1
            time.sleep(0.004)

    def __enter__(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join(5)


@unittest.skipUnless(LIVE, "drives Altium: set ALTIUM_LIVE=1")
class HiddenDesktopTest(unittest.TestCase):
    def setUp(self):
        if hidden_desktop.is_hidden():
            self.skipTest("run from the user's desktop: the foreground is read there")
        self.folder = Path(tempfile.mkdtemp(prefix="mcp_hidden_"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.project = self.folder / EXAMPLE.name
        shutil.copytree(EXAMPLE, self.project)

    def test_calls_there_never_reach_the_users_foreground(self):
        marks = [USERS_FOLDER / n for n in ("request.json", "response.json")]
        before = [p.stat().st_mtime_ns if p.exists() else None for p in marks]
        with Front() as front:
            self.assertTrue(hidden_desktop.start_altium(altium_install.find_altium_exe()))
            replies = asyncio.run(self.calls())
            altium = set(win_processes.pids_by_name("X2.EXE"))
        ours = {w.pid for w in hidden_desktop.windows_of(altium)
                if w.desktop == hidden_desktop.NAME}

        status = json.loads(replies["get_server_status"])
        self.assertEqual((status["desktop"], status["hidden_desktop"]), (hidden_desktop.NAME, True))
        self.assertTrue(status["altium_responding"])
        self.assertTrue(json.loads(replies["open"])["result"].lower().endswith(".pcbdoc"), replies["open"])
        self.assertIn("component", replies["get_board_summary"].lower())
        # The second read is served by the resident bridge of that desktop
        last = json.loads(replies["status after"])["resident_bridge"]["last_call"]
        self.assertEqual(last["mode"], "resident", last)
        self.assertIn("hidden desktop", replies["get_screenshot"])
        self.assertIn("a42", replies["message"])

        self.assertTrue(ours)
        self.assertGreater(sum(front.seen.values()), 500)
        self.assertEqual({p: n for p, n in front.seen.items() if p in ours}, {})
        # Nothing went through the folder an Altium on the user's desktop serves
        self.assertEqual([p.stat().st_mtime_ns if p.exists() else None for p in marks], before)

    async def calls(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        board = next(self.project.glob("*.PcbDoc"))
        project = next(self.project.glob("*.PrjPcb"))
        out = {}
        params = StdioServerParameters(command=sys.executable, args=[str(SERVER.parent / "start_server.py")],
                                       env=dict(os.environ, **{hidden_desktop.ENV: "1"}))
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()

                async def call(tool, key=None, **args):
                    reply = await asyncio.wait_for(s.call_tool(tool, args), 120)
                    out[key or tool] = " ".join(c.text for c in reply.content if c.type == "text")

                try:
                    await call("run_altium_script", "open", script=(
                        f"Obj1 := GetWorkspace.DM_OpenProject('{project}', True);\n"
                        f"Obj2 := Client.OpenDocument('PCB', '{board}');\nClient.ShowDocument(Obj2);\n"
                        "ResultText := Obj2.FileName;"))
                    await call("get_server_status")
                    await call("get_board_summary")
                    await call("get_board_summary")
                    await call("get_server_status", "status after")
                    await call("get_screenshot")
                    await call("run_altium_script", "message",
                               script="ShowMessage('from the test');\nResultText := 'a42';")
                finally:
                    await call("run_altium_script", "closed", script=(
                        "var\n  I, J : Integer;\n  M : IServerModule;\n  D : IServerDocument;\nbegin\n"
                        "for I := 0 to Client.Count - 1 do\nbegin\n  M := Client.ServerModule[I];\n"
                        "  for J := M.DocumentCount - 1 downto 0 do\n  begin\n    D := M.Documents[J];\n"
                        f"    if Pos(UpperCase('{self.folder}'), UpperCase(D.FileName)) > 0 then\n    begin\n"
                        "      D.SetModified(False);\n      Client.CloseDocument(D);\n    end;\n  end;\nend;\n"
                        "ResultText := 'closed';\nend;"))
        return out


if __name__ == "__main__":
    unittest.main()
