"""Live test of the free pad recipes of docs/recipes.md (A101): the three
scripts, read out of the file and filled in, place, move and list free pads in
a running Altium Designer.

See tests/live_altium.py for how to run it. The board worked on is a copy of
the small WiFi board of the "Mini PC" example; the witnesses are a second copy
of it and a copy of a library of "Harness Demo MB", with a sheet in front when
a script starts. The tests run in order, each on what the one before left; the
last saves the board, closes it and opens it again.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, open_board, remove_folder,
                               script, tool)
from tests.test_recipes import scripts as recipe_scripts

if LIVE:
    import main
    import win32api
    from tests.test_live_other_documents_unmodified import LIB, SHEET, WIFI, pcb_documents, start

# The section's three scripts, in the order the file has them
PLACE, MOVE, LIST = "A101 (1)", "A101 (2)", "A101 (3)"
FAR = 100000  # a box that holds every free pad of the board, mils


def recipe(code, board, **values):
    text = recipe_scripts()[code].replace("<board>", board)
    for mark, value in values.items():
        text = text.replace(f"<{mark}>", str(value))
    return script(text).strip()


def pads_by_script(board):
    """(free, parts): every pad of the board as Altium has it, the free ones as
    (x, y, hole, size, plated, net), mils from the board's origin, and the
    components' as (x, y, net)."""
    out = script(f"""var
    B : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Pad;
    S, N : String;
begin
B := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := B.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(ePadObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    N := '';
    if P.Net <> nil then N := P.Net.Name;
    S := S + BoolToStr(P.InComponent, True) + '|' + IntToStr(P.X - B.XOrigin) + '|' + IntToStr(P.Y - B.YOrigin) + '|' +
         IntToStr(P.HoleSize) + '|' + IntToStr(P.TopXSize) + '|' + BoolToStr(P.Plated, True) + '|' + N + #13#10;
    P := It.NextPCBObject;
end;
B.BoardIterator_Destroy(It);
ResultText := S;
end;""")
    free, parts = [], []
    for row in (line.split("|") for line in out.splitlines() if "|" in line):
        x, y, hole, size = (int(v) / 10000 for v in row[1:5])
        if row[0] == "True":
            parts.append((x, y, row[6]))
        else:
            free.append((x, y, hole, size, row[5] == "True", row[6]))
    return sorted(free), sorted(parts)


def listed(board):
    """The list recipe's lines, in pads_by_script's form for a free pad."""
    out = []
    for line in recipe(LIST, board).splitlines():
        x, y, hole, size, plated, net = line.split("|", 5)
        out.append((float(x), float(y), float(hole), float(size), plated == "True", net))
    return sorted(out)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and all(p.exists() for p in (WIFI, LIB, SHEET)), "Altium's examples are not there")
class LiveFreePadRecipeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="freepad_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        cls.board = str(cls.tmp / "Worked.PcbDoc")
        cls.sheet = str(cls.tmp / "Front.SchDoc")
        for source, copy, kind in ((WIFI, str(cls.tmp / "Witness.PcbDoc"), "PCB"),
                                   (LIB, str(cls.tmp / "Witness.PcbLib"), "PCBLIB"),
                                   (WIFI, cls.board, "PCB"), (SHEET, cls.sheet, "SCH")):
            shutil.copyfile(source, copy)
            script(f"Client.ShowDocument(Client.OpenDocument('{kind}', '{copy}'));\nResultText := 'open';")
        cls.before, cls.parts = pads_by_script(cls.board)
        cls.net = next(net for _, _, net in cls.parts if net)
        # Three pads right of every part, clear of the board's own
        cls.x = round(max(x for x, _, _ in cls.parts) + 500)
        cls.placed = [(cls.x, 0, 125.98, 125.98, False, ""), (cls.x, 500, 40.0, 80.0, True, cls.net),
                      (cls.x, 1000, 30.0, 60.0, True, "")]

    def run_unmarked(self, code, **values):
        """The recipe, from all unmodified and a sheet in front: its result, the
        other open PCB documents' flags as before."""
        start(self.tmp, self.sheet)
        others = {p: f for p, f in pcb_documents().items() if p != self.board}
        out = recipe(code, self.board, **values)
        self.assertEqual({p: f for p, f in pcb_documents().items() if p != self.board}, others,
                         "another document's modified flag changed")
        return out

    def test_1_pads_placed_plated_with_a_net_and_unplated_without(self):
        for x, y, hole, size, plated, net in self.placed:
            self.assertEqual(self.run_unmarked(PLACE, x=x, y=y, hole=hole, size=size, plated=plated, net=net), "placed")
            self.assertTrue(pcb_documents()[self.board], "the board worked on is not marked modified")
        self.assertEqual(self.run_unmarked(PLACE, x=self.x, y=1500, hole=30, size=60, plated=True,
                                           net="No_Such_Net"), "NOT FOUND")
        free, parts = pads_by_script(self.board)
        self.assertEqual(free, sorted(self.before + self.placed))
        self.assertEqual(parts, self.parts)

        out = tool(main.get_layout(None, area=[self.x - 100, -100, self.x + 100, 1600], include_pads=True,
                                   board_path=self.board))
        self.assertEqual(sorted((p["x"], p["y"], p["hole"], p["size"][0], p["net"], p["shape"], p["layer"],
                                 p["designator"]) for p in out["pads"]),
                         [(x, y, hole, size, net, "round", "Multi Layer", "")
                          for x, y, hole, size, _, net in self.placed])

    def test_2_the_free_pads_are_listed_and_no_parts_pad(self):
        self.assertEqual(listed(self.board), sorted(self.before + self.placed))

    def test_3_several_pads_moved_each_once_and_no_parts_pad(self):
        free, parts = pads_by_script(self.board)
        self.assertEqual(self.run_unmarked(MOVE, x1=-FAR, y1=-FAR, x2=FAR, y2=FAR, dx=50, dy=-25),
                         f"moved {len(free)}")
        moved = [(round(x + 50, 4), round(y - 25, 4), *rest) for x, y, *rest in free]
        self.assertEqual(pads_by_script(self.board), (sorted(moved), parts))

        # A small box takes the pad inside it alone, its edges counted
        x, y = self.x + 50, 475
        self.assertEqual(self.run_unmarked(MOVE, x1=x, y1=y, x2=x, y2=y, dx=-200, dy=0), "moved 1")
        moved = [(round(px - 200, 4), py, *rest) if (px, py) == (x, y) else (px, py, *rest) for px, py, *rest in moved]
        self.assertEqual(pads_by_script(self.board), (sorted(moved), parts))

    def test_4_the_pads_are_in_the_saved_file(self):
        want = pads_by_script(self.board)
        self.assertEqual(len(want[0]), len(self.before) + len(self.placed))
        script(f"SaveDoc('{self.board}');\nResultText := 'saved';")
        close(self.board)
        open_board(self.board)
        self.assertEqual(pads_by_script(self.board), want)


if __name__ == "__main__":
    unittest.main()
