"""Live test of get_screenshot on a schematic sheet, in a running Altium
Designer (A60 (a)). A sheet was captured at whatever zoom it had, its bottom
cut, and zoom_to (designators) is for PCB only. A 'sch' capture now fits the
whole sheet first; zoom_to on a sheet is answered with a warning.

Whether the whole sheet is in the image is read from the image: the sheet's
black border line closed on all four sides, its sides in A3's proportion.

A sheet captured by target "document:<name>" is fitted too (A143 (b)): a view
panned off came out as it was, cut or blank. Not a board's view, and not the
view of a sheet the call only brings back to the front. For those, copies of
that example's project, board and sheets.

Two captures sent together show each its own document (A175): each picture is
compared with that of the same capture sent alone.

A copy of the power sheet of the SpiritLevel-SL1 example Altium installs is
used (skipped when it is not there), set to A3 and zoomed in, in a temporary
folder, closed unsaved; the document that was in front is shown again. See
tests/live_altium.py for how to run it.
"""
import asyncio
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, open_documents, open_project,
                               remove_folder, script)
from tests.test_live_schematic_data_message import close_project, front_document, show_again

if LIVE:
    import io

    import main
    import win32api
    from PIL import Image, ImageChops

SHEET = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1\SL_Power.SchDoc")
PROJECT = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02"
BLACK = (0, 0, 0)
A3 = 420 / 297


def pan_off(sheet):
    """Zoom the open sheet in and jump to beyond its lower left corner: the
    view Altium then shows holds a part of the sheet only."""
    script(f"Client.ShowDocument(Client.GetDocumentByPath('{sheet}'));\n"
           + "Client.SendMessage('SCH:Zoom', 'Action=ZoomIn', 255, Client.CurrentView);\n" * 2
           + "Client.SendMessage('SCH:Jump', 'Object=Location|Location.X=-30000|Location.Y=-30000', "
             "255, Client.CurrentView);")


def black_runs(line, min_len):
    out, start = [], None
    for i, p in enumerate(line + [None]):
        if p == BLACK and start is None:
            start = i
        elif p != BLACK and start is not None:
            if i - start >= min_len:
                out.append((start, i - 1))
            start = None
    return out


def sheet_frame(im):
    """The largest closed rectangle of black lines in the image, each side at
    least a quarter of the image's: a sheet's border seen whole. None when
    no such rectangle is there (a border cut by the view or the capture).
    The title block takes over the right part of the inner bottom line, so
    that line need only start where the top one does; the right side still
    has to be there."""
    im = im.convert("RGB")
    w, h = im.size
    px = im.load()
    rows = []
    for y in range(h):
        runs = black_runs([px[x, y] for x in range(w)], w // 8)
        rows += [(y, a, b) for a, b in runs if b - a >= w // 4]
        if len(runs) > 1:   # one line, Altium's Active Bar lying over its middle
            rows.append((y, runs[0][0], runs[-1][1]))
    cols = [(x, a, b) for x in range(w) for a, b in black_runs([px[x, y] for y in range(h)], h // 4)]
    best = None
    for y1, a1, b1 in rows:
        for y2, a2, b2 in rows:
            if y2 - y1 < h // 4 or abs(a1 - a2) > 3:
                continue
            closed = all(any(abs(x - edge) <= 3 and c0 <= y1 + 3 and c1 >= y2 - 3 for x, c0, c1 in cols)
                         for edge in (a1, b1))
            if closed and (best is None or (b1 - a1) * (y2 - y1) > (best[2] - best[0]) * (best[3] - best[1])):
                best = (a1, y1, b1, y2)
    return best


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SHEET.exists(), f"Altium's example sheet is not at {SHEET}")
class LiveScreenshotFitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        front = script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                       "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()
        if front:
            self.addCleanup(script, f"Obj1 := Client.GetDocumentByPath('{front}');\n"
                                    "if Obj1 <> nil then Client.ShowDocument(Obj1);")
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="screenshot_fit_live_")))
        self.addCleanup(remove_folder, tmp)
        self.sheet = tmp / "Sheet.SchDoc"
        shutil.copyfile(SHEET, self.sheet)
        script(f"Obj1 := OpenSchDoc('{self.sheet}');\n"
               f"Client.ShowDocument(Client.GetDocumentByPath('{self.sheet}'));\n"
               "Obj1.SheetStyle := eSheetA3;\n"
               "Obj1.GraphicallyInvalidate;\n"
               "Client.SendMessage('SCH:Zoom', 'Action=ZoomIn', 255, Client.CurrentView);\n"
               "Client.SendMessage('SCH:Zoom', 'Action=ZoomIn', 255, Client.CurrentView);")

    def capture(self, zoom_to=None):
        shot = asyncio.run(main.get_screenshot(None, view_type="sch", zoom_to=zoom_to))
        self.assertIsInstance(shot, list, shot)
        meta = json.loads(shot[0])
        self.assertEqual(meta.get("captured_document"), self.sheet.name, meta)
        return meta, Image.open(io.BytesIO(shot[1].data))

    def assert_whole_sheet(self, im):
        frame = sheet_frame(im)
        self.assertIsNotNone(frame, f"the {im.size[0]}x{im.size[1]} capture shows no closed sheet border: "
                                    "the sheet is cut")
        ratio = (frame[2] - frame[0]) / (frame[3] - frame[1])
        self.assertAlmostEqual(ratio, A3, delta=0.04, msg=f"the closed border {frame} is not the A3 sheet's")

    def test_a_sheet_zoomed_in_is_captured_whole(self):
        meta, im = self.capture()
        self.assert_whole_sheet(im)
        self.assertNotIn("warnings", meta)

    def test_zoom_to_on_a_sheet_is_answered_with_a_warning(self):
        meta, im = self.capture(["C1"])
        self.assertTrue(any("PCB only" in w for w in meta.get("warnings", [])), meta)
        self.assert_whole_sheet(im)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SHEET.exists(), f"Altium's example sheet is not at {SHEET}")
class LiveScreenshotDocumentFitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="screenshot_docfit_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        for name in (f"{PROJECT}.PrjPcb", f"{PROJECT}.PcbDoc", f"{PROJECT}.SchDoc", "SL_Config_2E.SchDoc",
                     "SL_FPGA_Auto_2E.SchDoc", "SL_LCD_SW_LED_2E.SchDoc", "SL_Power.SchDoc"):
            shutil.copyfile(SHEET.parent / name, tmp / name)
        cls.sheet, cls.closed = tmp / "SL_Power.SchDoc", tmp / "SL_LCD_SW_LED_2E.SchDoc"
        cls.board = tmp / f"{PROJECT}.PcbDoc"
        cls.front = tmp / "SL_Config_2E.SchDoc"
        # Cleanups run last first: the project, then the front, then the folder
        cls.addClassCleanup(show_again, front_document())
        cls.addClassCleanup(close_project, str(tmp / f"{PROJECT}.PrjPcb"))
        open_project(str(tmp / f"{PROJECT}.PrjPcb"))
        script(f"Client.ShowDocument(Client.OpenDocument('PCB', '{cls.board}'));\n"
               f"Client.ShowDocument(Client.OpenDocument('SCH', '{cls.sheet}'));")

    def capture(self, target, **kwargs):
        shot = asyncio.run(main.get_screenshot(None, target=target, hide_hud=True, **kwargs))
        self.assertIsInstance(shot, list, shot)
        return json.loads(shot[0]), Image.open(io.BytesIO(shot[1].data)).convert("RGB")

    def test_a_panned_sheet_in_front_is_captured_whole(self):
        pan_off(self.sheet)
        meta, im = self.capture("document")
        self.assertIsNone(sheet_frame(im), "the view is not panned off the sheet")
        meta, im = self.capture(f"document:{self.sheet.name}")
        self.assertIsNotNone(sheet_frame(im), "no closed sheet border in the capture: the sheet is cut")
        self.assertIs(meta.get("fitted_sheet"), True, meta)

    def test_a_closed_sheet_is_captured_whole_and_closed_again(self):
        before = self.closed.read_bytes()
        meta, im = self.capture(f"document:{self.closed}", open_if_closed=True)
        self.assertIsNotNone(sheet_frame(im), "no closed sheet border in the capture: the sheet is cut")
        self.assertIs(meta.get("fitted_sheet"), True, meta)
        self.assertTrue(meta["opened_document"] and meta["closed_again"], meta)
        self.assertFalse([n for n in open_documents() if n.lower().endswith(self.closed.name.lower())])
        self.assertEqual(self.closed.read_bytes(), before)

    def test_a_board_keeps_its_view_and_so_does_the_sheet_brought_back(self):
        self.capture(f"document:{self.board.name}", zoom_to=["C1"])
        _, before = self.capture(f"document:{self.board.name}")
        pan_off(self.sheet)
        meta, after = self.capture(f"document:{self.board.name}")
        self.assertNotIn("fitted_sheet", meta)
        self.assertEqual(meta["restored_document"].lower(), str(self.sheet).lower(), meta)
        self.assertEqual(before.size, after.size)
        differing = sum(1 for p in ImageChops.difference(before, after).getdata() if p != (0, 0, 0))
        self.assertLess(differing / (before.size[0] * before.size[1]), 0.01, "the board's view moved")
        meta, im = self.capture("document")
        self.assertNotIn("fitted_sheet", meta)
        self.assertIsNone(sheet_frame(im), "the sheet brought back was fitted")

    def test_two_captures_sent_together_show_each_its_own_document(self):
        # A175: each switched the document under the other
        targets = [f"document:{self.sheet.name}", f"document:{self.board.name}"]
        alone = [self.capture(target)[1] for target in targets]
        script(f"Client.ShowDocument(Client.OpenDocument('SCH', '{self.front}'));")

        async def together():
            return await asyncio.gather(*(main.get_screenshot(None, target=t, hide_hud=True) for t in targets))
        shots = asyncio.run(together())
        self.assertEqual(front_document().lower(), str(self.front).lower(), "another document was left in front")
        for shot, path, im in zip(shots, (self.sheet, self.board), alone):
            self.assertIsInstance(shot, list, f"{path.suffix}: {shot}")
            meta = json.loads(shot[0])
            self.assertEqual(meta["captured_document"], path.name, meta)
            self.assertIn(path.name, meta["window_title"], meta)
            self.assertEqual(meta["restored_document"].lower(), str(self.front).lower(), meta)
            got = Image.open(io.BytesIO(shot[1].data)).convert("RGB")
            self.assertEqual(got.size, im.size)
            differing = sum(1 for p in ImageChops.difference(got, im).getdata() if p != (0, 0, 0))
            self.assertLess(differing / (im.size[0] * im.size[1]), 0.01,
                            f"{path.suffix}: not the picture of a capture sent alone")


if __name__ == "__main__":
    unittest.main()
