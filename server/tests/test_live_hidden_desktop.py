"""Live test of ALTIUM_MCP_HIDDEN_DESKTOP: the server, started through
start_server.py as a client starts it, and its Altium on a desktop that is not
on the screen. Run from the user's own desktop, not with hidden_desktop.py run:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_hidden_desktop.HiddenDesktopTest -v

(ScreenshotThereTest is the other way round: see there.) It starts an Altium
there when none runs (about 50 s) and leaves it open;
`python hidden_desktop.py close` closes it. An Altium on the user's desktop is
not used and may be open meanwhile. It works on a copy of an example.
"""
import asyncio
import ctypes
import io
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
        self.assertIn("not captured", json.loads(replies["get_screenshot"])["canvas"]["note"])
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


@unittest.skipUnless(LIVE, "drives Altium: set ALTIUM_LIVE=1")
class ScreenshotThereTest(unittest.TestCase):
    """get_screenshot on the hidden desktop: the window by PrintWindow, a
    board's or a sheet's canvas drawn from its data where Altium shows it.
    Run it there: python hidden_desktop.py run <the venv's python> -m unittest
    tests.test_live_hidden_desktop.ScreenshotThereTest -v

    Where things have to be in the picture is read from Altium by script (the
    view's area, pads, wires) and from its windows, not from the reply."""

    @classmethod
    def setUpClass(cls):
        if not hidden_desktop.is_hidden():
            raise unittest.SkipTest("run it on the hidden desktop: hidden_desktop.py run")
        from tests import live_altium
        import main
        cls.live, cls.main = live_altium, main
        live_altium.check_scripts_are_this_checkouts()
        cls.front = cls.script("if Client.CurrentView <> nil then\n"
                               "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()
        cls.folder = Path(main.long_path(tempfile.mkdtemp(prefix="mcp_shot_")))
        cls.addClassCleanup(cls.put_back)
        copy = cls.folder / EXAMPLE.name
        shutil.copytree(EXAMPLE, copy)
        cls.board, cls.sheet = next(copy.glob("*.PcbDoc")), copy / "SL_Power.SchDoc"
        cls.library = copy / "Libraries" / "Spirit_Level_Project.PcbLib"
        live_altium.open_project(next(copy.glob("*.PrjPcb")))
        cls.show("SCH", cls.sheet)
        cls.show("PCB", cls.board)

    @classmethod
    def put_back(cls):
        cls.live.close_all_under(cls.folder)
        if cls.front:
            cls.script(f"Obj1 := Client.GetDocumentByPath('{cls.front}');\n"
                       "if Obj1 <> nil then Client.ShowDocument(Obj1);")
        cls.live.remove_folder(cls.folder)

    @classmethod
    def script(cls, body):
        return cls.live.script(body)

    @classmethod
    def show(cls, kind, path, state=""):
        """Bring a document to the front, its view at state; the state it then
        has, read by a script of its own: within one, a flip is not seen yet."""
        put = f"Client.CurrentView.SetViewState('{state}');\n" if state else ""
        cls.script(f"Client.ShowDocument(Client.OpenDocument('{kind}', '{path}'));\n{put}ResultText := 'shown';")
        return cls.script("ResultText := Client.CurrentView.GetViewState;").strip()

    def show_board(self, flipped=False):
        """The board zoomed to an area around its U1, off its middle."""
        self.show("PCB", self.board)
        x1, y1, x2, y2 = (int(v) for v in self.script(
            "Obj1 := PCBServer.GetCurrentPCBBoard.GetPcbComponentByRefDes('U1').BoundingRectangle;\n"
            "ResultText := IntToStr(Obj1.Left) + ',' + IntToStr(Obj1.Bottom) + ',' + IntToStr(Obj1.Right) + ',' "
            "+ IntToStr(Obj1.Top);").split(","))
        w = x2 - x1
        state = self.show("PCB", self.board, f"Lx={x1 - w // 4}|Hx={x2 + w}|Ly={y1 - w // 2}|Hy={y2 + w // 8}|"
                                             f"Is3D=False|ConfigName=(Not Saved)|BoardFlipped={flipped}")
        self.assertIn(f"BoardFlipped={flipped}", state)
        return state

    def shot(self, **args):
        """(metadata, picture) of get_screenshot; fails when it gave none."""
        from PIL import Image
        reply = asyncio.run(self.live.screenshot(None, **args))
        self.assertIsInstance(reply, list, f"get_screenshot gave no picture: {reply}")
        image = Image.open(io.BytesIO(reply[1].data)).convert("RGB")
        keep = os.environ.get("ALTIUM_KEEP_SHOTS")
        if keep:
            image.save(Path(keep) / f"{self._testMethodName}_{len(list(Path(keep).glob('*.png')))}.png")
        info = json.loads(reply[0])
        self.assertEqual((info["width"], info["height"]), image.size)
        return info, image

    def windows(self):
        """(the main window, the view, its canvas) as rectangles on screen."""
        m = self.main

        def read():
            frame, _ = m._altium_main_window()
            children = m._visible_children(frame)
            view = m.screenshot_target.document_views(children)[0].rect
            canvas = next(c.rect for c in children if c.cls in ("View_Graphical", "SchView")
                          and view[0] <= c.rect[0] < view[2])
            return m._visible_rect(frame), view, canvas
        return m._run_dpi_aware(read)

    def points(self, state, names, points, canvas, outer, mirrored=False):
        """Pixels, in a picture of outer, of points in the area of a view state."""
        values = dict(part.split("=") for part in state.split("|") if "=" in part)
        x1, x2, y1, y2 = (float(values[n]) for n in names)
        out = []
        for x, y in points:
            fx, fy = (x - x1) / (x2 - x1), (y2 - y) / (y2 - y1)
            # clear of the edges, and of the toolbar over the canvas's top
            if 0.02 < fx < 0.98 and 0.08 < fy < 0.98:
                fx = 1 - fx if mirrored else fx
                out.append((int(canvas[0] - outer[0] + fx * (canvas[2] - canvas[0])),
                            int(canvas[1] - outer[1] + fy * (canvas[3] - canvas[1]))))
        return out

    def pads(self):
        out = self.script(
            "Obj1 := PCBServer.GetCurrentPCBBoard.GetPcbComponentByRefDes('U1').GroupIterator_Create;\n"
            "Obj1.AddFilter_ObjectSet(MkSet(ePadObject));\nObj2 := Obj1.FirstPCBObject;\nResultText := '';\n"
            "while Obj2 <> nil do\nbegin\n"
            "  ResultText := ResultText + IntToStr(Obj2.x) + ',' + IntToStr(Obj2.y) + ';';\n"
            "  Obj2 := Obj1.NextPCBObject;\nend;")
        return [tuple(int(v) for v in p.split(",")) for p in out.strip().split(";") if p]

    def share(self, image, points, background):
        return sum(image.getpixel(p) != background for p in points) / len(points)

    BOARD_AREA = ("Lx", "Hx", "Ly", "Hy")

    def test_a_boards_view_is_drawn_where_altium_shows_it(self):
        state = self.show_board()
        pads = self.pads()
        info, image = self.shot(target="document")
        frame, view, canvas = self.windows()
        self.assertEqual(image.size, (view[2] - view[0], view[3] - view[1]))
        points = self.points(state, self.BOARD_AREA, pads, canvas, view)
        self.assertGreater(len(points), 100)
        self.assertGreater(self.share(image, points, (0, 0, 0)), 0.98, "pads are not where Altium shows them")
        # not a picture with copper all over: beside the pads' row it is not so
        off = self.points(state, self.BOARD_AREA, pads, canvas, view, mirrored=True)
        self.assertLess(self.share(image, off, (0, 0, 0)), 0.9)
        self.assertEqual((info["captured_kind"], info["captured_document"]), ("PCB", self.board.name))
        self.assertEqual(info["canvas"]["drawn_by"], "render_pcb")
        for left_out in ("not captured", "3D", "highlight", "selection", "DRC"):
            self.assertIn(left_out, info["canvas"]["note"])

    def test_a_flipped_board_is_mirrored(self):
        state = self.show_board(flipped=True)
        try:
            info, image = self.shot(target="document")
        finally:
            self.show_board()
        frame, view, canvas = self.windows()
        points = self.points(state, self.BOARD_AREA, self.pads(), canvas, view, mirrored=True)
        self.assertGreater(self.share(image, points, (0, 0, 0)), 0.98)
        self.assertIn("mirrored", info["canvas"]["note"])

    def test_zoom_to_leaves_a_flipped_board_in_3d_flipped(self):
        self.show_board(flipped=True)
        turn = "Client.SendMessage('PCB:SwitchTo%s', '', 255, Client.CurrentView);\nResultText := 'turned';"
        self.script(turn % "3D")
        try:
            before = self.show("PCB", self.board)
            self.assertIn("Is3D=True", before)
            self.assertIn("BoardFlipped=True", before)
            for zoom in ("board", ["U1"]):
                with self.subTest(zoom_to=zoom):
                    self.assertIn("BoardFlipped=True", self.show("PCB", self.board, before))
                    info, image = self.shot(target="document", zoom_to=zoom)
                    state = self.show("PCB", self.board)
                    self.assertIn("Is3D=True", state)
                    self.assertNotEqual(state.split("|")[:4], before.split("|")[:4], "the view was not zoomed")
                    self.assertIn("BoardFlipped=True", state, "zoom_to turned the view to the top side")
                    for said in ("3D", "mirrored"):
                        self.assertIn(said, info["canvas"]["note"])
                    frame, view, canvas = self.windows()
                    points = self.points(state, self.BOARD_AREA, self.pads(), canvas, view, mirrored=True)
                    self.assertGreater(len(points), 100)
                    self.assertGreater(self.share(image, points, (0, 0, 0)), 0.98)
        finally:
            self.script(turn % "2D")
            self.show_board()

    def test_only_the_layers_shown_are_drawn(self):
        self.show_board()
        put_back = json.loads(asyncio.run(self.main.set_pcb_layer_visibility(None, ["Bottom Layer"])))["previous_state"]
        try:
            info, image = self.shot(target="document")
        finally:
            asyncio.run(self.main.set_pcb_layer_visibility(None, restore_state=put_back))
        self.assertNotIn("top layer", info["canvas"]["layers"])
        frame, view, canvas = self.windows()
        part = image.crop((canvas[0] - view[0], canvas[1] - view[1] + 60, canvas[2] - view[0], canvas[3] - view[1]))
        red = sum(n for n, (r, g, b) in part.getcolors(1 << 24) if r > 150 and g < 60 and b < 60)
        self.assertEqual(red, 0, "the top layer, which Altium hides, is drawn")

    def test_a_sheets_view_in_the_whole_window(self):
        state = self.show("SCH", self.sheet, "Left=200|Right=1000|Top=800|Bottom=250")
        out = self.script(
            "Obj1 := SchServer.GetCurrentSchDocument.SchIterator_Create;\n"
            "Obj1.AddFilter_ObjectSet(MkSet(eWire));\nObj2 := Obj1.FirstSchObject;\nResultText := '';\n"
            "while Obj2 <> nil do\nbegin\n"
            "  ResultText := ResultText + IntToStr(Obj2.Vertex[1].X) + ',' + IntToStr(Obj2.Vertex[1].Y) + ';';\n"
            "  Obj2 := Obj1.NextSchObject;\nend;")
        # Altium's coordinates are 1/10000 mil, a view state's 10 mil
        ends = [tuple(int(v) / 100000 for v in p.split(",")) for p in out.strip().split(";") if p]
        info, image = self.shot(target="current")
        frame, view, canvas = self.windows()
        self.assertEqual(image.size, (frame[2] - frame[0], frame[3] - frame[1]))
        points = self.points(state, ("Left", "Right", "Bottom", "Top"), ends, canvas, frame)
        self.assertGreater(len(points), 10)
        self.assertGreater(self.share(image, points, (255, 255, 252)), 0.95, "wires are not where Altium shows them")
        self.assertEqual(info["canvas"]["drawn_by"], "render_sheet")
        for left_out in ("not captured", "not saved", "highlight", "selection"):
            self.assertIn(left_out, info["canvas"]["note"])
        # Altium's own window around it, and its toolbar over the canvas
        for part in ((0, 0, frame[2] - frame[0], 60), (0, 60, canvas[0] - frame[0], canvas[3] - frame[1])):
            self.assertGreater(len(image.crop(part).getcolors(1 << 24)), 50, part)
        middle = (canvas[0] + canvas[2]) // 2 - frame[0]
        bar = image.getpixel((middle, canvas[1] - frame[1] + 10))
        self.assertLess(max(bar), 120, "the toolbar over the canvas is drawn over")

        # A region is that part of this picture, and nothing in Altium moves
        box = (canvas[0] - frame[0] - 40, canvas[1] - frame[1] + 100, 400, 300)
        _, part = self.shot(target="region:%d,%d,%d,%d" % box)
        self.assertEqual(part.tobytes(), image.crop((box[0], box[1], box[0] + 400, box[1] + 300)).tobytes())
        self.assertEqual(self.show("SCH", self.sheet), state)

    def test_a_panel_and_the_arguments_with_nothing_to_do(self):
        info, image = self.shot(target="panel:Projects", hide_hud=True, hide_floating_panels=True)
        self.assertGreater(len(image.getcolors(1 << 24)), 50)
        self.assertNotIn("canvas", info)
        self.assertIn("hide_hud", " ".join(info["warnings"]))

    def test_view_type_and_a_named_sheet_fitted(self):
        info, image = self.shot(view_type="pcb", zoom_to=["U1"])
        self.assertEqual((info["zoomed_component_count"], info["captured_kind"]), (1, "PCB"))
        self.assertGreater(len(image.getcolors(1 << 24)), 50)
        info, image = self.shot(target=f"document:{self.sheet}")
        self.assertTrue(info["fitted_sheet"])
        self.assertEqual(info["restored_document"].lower(), str(self.board).lower())

    def test_a_librarys_canvas_is_refused(self):
        reply = json.loads(asyncio.run(self.live.screenshot(
            None, target=f"document:{self.library}", open_if_closed=True)))
        self.assertFalse(reply["success"])
        self.assertIn("render_pcb", reply["error"])
        self.assertIn(self.library.name, reply["error"])
        self.assertTrue(reply["closed_again"], reply)
        # The window with it in front is shown, and the black canvas said
        self.show("PCBLIB", self.library)
        info, image = self.shot(target="current")
        self.assertNotIn("canvas", info)
        self.assertIn(f"canvas of {self.library.name} is black", " ".join(info["warnings"]))

    def test_a_dialog_whole(self):
        from PIL import Image
        m = self.main
        self.show_board()

        def boxes():
            frame, _ = m._altium_main_window()
            pid = m.win32process.GetWindowThreadProcessId(frame)[1]
            return [w for w in m._altium_window_list(frame, pid) if w["class"] == "TStringEditDialog"]

        async def run():
            held = asyncio.create_task(m.run_altium_script(
                None, "ResetParameters;\nRunProcess('PCB:Zoom');\nResultText := 'after';", 30))
            box = None
            try:
                for _ in range(100):
                    await asyncio.sleep(0.1)
                    box = next(iter(m._run_dpi_aware(boxes)), None)
                    if box:
                        break
                await asyncio.sleep(0.5)
                return (box, await self.live.screenshot(None, target="dialog"),
                        await self.live.screenshot(None, target="current"))
            finally:
                if box:
                    m.win32gui.PostMessage(box["hwnd"], 0x0010, 0, 0)   # WM_CLOSE
                await held
        box, reply, window = asyncio.run(run())
        self.assertIsNotNone(box, "Altium did not open its Zoom Value box")
        self.assertIsInstance(reply, list, f"get_screenshot gave no picture: {reply}")
        info = json.loads(reply[0])
        image = Image.open(io.BytesIO(reply[1].data)).convert("RGB")
        if os.environ.get("ALTIUM_KEEP_SHOTS"):
            image.save(Path(os.environ["ALTIUM_KEEP_SHOTS"]) / "dialog.png")
        l, t, r, b = box["rect"]
        self.assertEqual((image.size, info["window_class"]), ((r - l, b - t), "TStringEditDialog"))
        # Whole, its buttons at the bottom too, not only the part a smaller
        # bitmap of the window's own surface would hold
        w, h = image.size
        self.assertGreater(len(image.crop((w // 2, h * 6 // 10, w, h)).getcolors(1 << 24)), 20)
        self.assertNotEqual(image.getpixel((w // 2, h - 4)), (0, 0, 0))
        # Altium waits on the box, so the canvas behind it cannot be read
        self.assertIsInstance(window, str)
        self.assertIn("Zoom Value", json.loads(window)["error"])


if __name__ == "__main__":
    unittest.main()
