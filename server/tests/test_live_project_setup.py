"""Live test of the project setup tools in a running Altium Designer (A10):
create_project makes a .PrjPcb, add_project_document adds an existing
document or a new schematic or board to it, set_board_shape sets a board's
outline from vertices (mils or mm, arcs allowed) or from a closed shape on a
mechanical layer, and build_schematic saves its sheet into a project. Each
is read back through Altium (the project's documents, the board's outline,
get_board_summary) and from the saved files (the documents the .PrjPcb
lists, the outline in the saved .PcbDoc).

See tests/live_altium.py for how to run it. Everything is made in a
temporary folder and closed unsaved at the end; the board tests also use a
copy of the small WiFi board of the "Mini PC" example Altium installs, and
build_schematic a copy of a library of the "SpiritLevel-SL1" example
(skipped when they are not there).
"""
import json
import math
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, modified,
                               open_board, open_project, remove_folder, script, tool)

if LIVE:
    import main
    import pythoncom
    import win32api
    from win32com import storagecon as sc

EXAMPLES = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples")
WIFI_DIR = EXAMPLES / "Mini PC" / "Mini PC - WiFi"
WIFI = WIFI_DIR / "WiFi.PcbDoc"
WIFI_SHEET = WIFI_DIR / "Connector_WiFi.SchDoc"
SCHLIB = EXAMPLES / "SpiritLevel-SL1" / "Libraries" / "SpiritLevel_2E.SchLib"


def file_documents(project):
    """The documents a saved .PrjPcb lists, as full paths, lower case."""
    folder = Path(project).parent
    text = Path(project).read_bytes().decode("utf-8-sig", errors="replace")
    return sorted(str((folder / m).resolve()).lower()
                  for m in re.findall(r"^DocumentPath=(.+?)\s*$", text, re.M))


def project_documents(project):
    """The documents Altium's open project lists, as full paths, lower case,
    but the ActiveBOM virtual document Altium may add, which has no file."""
    out = script(f"""var
    P : IProject;
    I : Integer;
    S : String;
P := GetWorkspace.DM_GetProjectFromPath('{project}');
S := '';
if P <> nil then
    for I := 0 to P.DM_LogicalDocumentCount - 1 do
        S := S + P.DM_LogicalDocuments(I).DM_FullPath + '|';
ResultText := S;""")
    return sorted(p.lower() for p in out.strip().split("|") if p and not p.lower().endswith(".virtualbom"))


def saved_outline(board):
    """The board outline in a saved .PcbDoc: (kind, x, y) per vertex in mils
    from the board origin, from the Board6 record (KINDn, VXn, VYn, which
    are absolute)."""
    origin = script(f"Obj1 := PCBServer.GetPCBBoardByPath('{board}');\n"
                    "ResultText := IntToStr(Obj1.XOrigin) + '|' + IntToStr(Obj1.YOrigin);").strip().split("|")
    ox, oy = (int(v) / 10000 for v in origin)
    st =pythoncom.StgOpenStorage(str(board), None, sc.STGM_READ | sc.STGM_SHARE_DENY_WRITE, None, 0)
    sub = st.OpenStorage("Board6", None, sc.STGM_READ | sc.STGM_SHARE_EXCLUSIVE, None, 0)
    stm = sub.OpenStream("Data", None, sc.STGM_READ | sc.STGM_SHARE_EXCLUSIVE, 0)
    data = b""
    while True:
        chunk = stm.Read(65536)
        if not chunk:
            break
        data += chunk
    text = data.decode("latin-1")
    fields = dict(re.findall(r"\|((?:KIND|VX|VY)\d+)=([^|]*)", text))

    def mil(v):
        return float(v.strip().replace("mil", ""))

    out, i = [], 0
    while f"KIND{i}" in fields:
        out.append((int(fields[f"KIND{i}"]), round(mil(fields[f"VX{i}"]) - ox, 3),
                    round(mil(fields[f"VY{i}"]) - oy, 3)))
        i += 1
    return out


def inside(board, x, y):
    """Whether (x, y) mils from the board origin is inside the board outline."""
    out = script(f"""var
    B : IPCB_Board;
B := PCBServer.GetPCBBoardByPath('{board}');
B.BoardOutline.Invalidate;
ResultText := BoolToStr(B.BoardOutline.PointInPolygon(B.XOrigin + {int(x * 10000)}, B.YOrigin + {int(y * 10000)}), True);""")
    return out.strip() == "True"


def library_items(path):
    """The symbols or footprints of the open library at path, as Altium
    holds them, by name."""
    if str(path).lower().endswith(".schlib"):
        body = f"""var
    L : ISch_Lib;
    It : ISch_Iterator;
    C : ISch_Component;
    S : String;
L := SchServer.GetSchDocumentByPath('{path}');
S := '';
It := L.SchLibIterator_Create;
It.AddFilter_ObjectSet(MkSet(eSchComponent));
C := It.FirstSchObject;
while C <> nil do begin S := S + C.LibReference + '|'; C := It.NextSchObject; end;
L.SchIterator_Destroy(It);
ResultText := S;"""
    else:
        body = f"""var
    L : IPCB_Library;
    It : IPCB_LibraryIterator;
    C : IPCB_LibComponent;
    S : String;
L := PCBServer.GetPCBLibraryByPath('{path}');
S := '';
It := L.LibraryIterator_Create;
It.SetState_FilterAll;
C := It.FirstPCBObject;
while C <> nil do begin S := S + C.Name + '|'; C := It.NextPCBObject; end;
L.LibraryIterator_Destroy(It);
ResultText := S;"""
    return sorted(n for n in script(body).strip().split("|") if n)


def saved_items(path):
    """The symbols or footprints a saved library file holds, by name: a
    .SchLib's FileHeader names them (LibRefn, any case), a .PcbLib keeps
    each footprint in a storage of its own beside Library and
    FileVersionInfo."""
    st = pythoncom.StgOpenStorage(str(path), None, sc.STGM_READ | sc.STGM_SHARE_DENY_WRITE, None, 0)
    if str(path).lower().endswith(".schlib"):
        stm = st.OpenStream("FileHeader", None, sc.STGM_READ | sc.STGM_SHARE_EXCLUSIVE, 0)
        text = stm.Read(stm.Stat()[2]).decode("latin-1")
        return sorted(re.findall(r"\|LIBREF\d+=([^|\x00]*)", text, re.I))
    return sorted(e[0] for e in st.EnumElements() if e[1] == sc.STGTY_STORAGE
                  and e[0] not in ("Library", "FileVersionInfo"))


def save(path):
    out = script(f"Obj1 := Client.GetDocumentByPath('{path}');\n"
                 "ResultText := BoolToStr(Obj1.DoFileSave(''), True);").strip()
    if out != "True":
        raise AssertionError(f"could not save {path}")


class _Temp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        # Altium is given the long path: the one it reports back
        self.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="setup_live_")))
        self.addCleanup(remove_folder, self.tmp)
        # Everything opened under it, closed unsaved
        self.addCleanup(close_all_under, str(self.tmp))

    def same(self, a, b):
        self.assertEqual(str(a).lower(), str(b).lower())


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveProjectTest(_Temp):
    def test_create_project(self):
        path = self.tmp / "Setup Test.PrjPcb"
        out = tool(main.create_project(None, str(path)))
        self.assertTrue(out.get("success"), out)
        self.assertTrue(path.is_file(), "no project file on disk")
        self.same(out["project_path"], path)
        self.assertEqual(out["documents"], [])
        self.assertFalse(out["project_modified"], out)
        self.assertEqual(file_documents(path), [])
        self.assertEqual(project_documents(path), [], "the project is open in Altium, empty")
        # Altium's own project file, with its defaults
        self.assertIn("[Design]", path.read_text(encoding="utf-8-sig", errors="replace"))

        before = path.read_bytes()
        again = tool(main.create_project(None, str(path)))
        self.assertFalse(again.get("success"), again)
        self.assertIn("exists", again["error"])
        self.assertEqual(path.read_bytes(), before, "the existing project was changed")

        wrong = tool(main.create_project(None, str(self.tmp / "x.PrjScr")))
        self.assertFalse(wrong.get("success"), wrong)

        # A folder that is not there yet is made
        deeper = self.tmp / "new folder" / "Deeper.PrjPcb"
        out = tool(main.create_project(None, str(deeper)))
        self.assertTrue(out.get("success"), out)
        self.assertTrue(deeper.is_file())

    @unittest.skipUnless(WIFI_SHEET.exists(), f"Altium's example sheet is not at {WIFI_SHEET}")
    def test_add_documents(self):
        prj = self.tmp / "Adds.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])

        sheet = self.tmp / "Main.SchDoc"
        out = tool(main.add_project_document(None, str(prj), str(sheet), create=True))
        self.assertTrue(out.get("success"), out)
        self.assertTrue(out["created"])
        self.assertTrue(sheet.is_file(), "the new sheet was not written")
        self.assertIn({"path": str(sheet), "kind": "SCH"},
                      [{"path": d["path"], "kind": d["kind"]} for d in out["documents"]], out["documents"])
        self.assertTrue(out["in_project_file"], out)
        self.assertFalse(out["project_modified"], "the project file was not saved")

        board = self.tmp / "Main.PcbDoc"
        out = tool(main.add_project_document(None, str(prj), str(board), create=True))
        self.assertTrue(out.get("success"), out)
        self.assertTrue(board.is_file(), "the new board was not written")
        self.assertIn("PCB", [d["kind"] for d in out["documents"] if d["path"].lower() == str(board).lower()])

        existing = self.tmp / "Connector.SchDoc"
        shutil.copyfile(WIFI_SHEET, existing)
        out = tool(main.add_project_document(None, str(prj), str(existing)))
        self.assertTrue(out.get("success"), out)
        self.assertFalse(out["created"])
        self.assertFalse(out["already_in_project"])

        want = sorted(str(p).lower() for p in (sheet, board, existing))
        self.assertEqual(file_documents(prj), want, "the saved project file")
        self.assertEqual(project_documents(prj), want, "the project in Altium")

        again = tool(main.add_project_document(None, str(prj), str(existing)))
        self.assertTrue(again.get("success"), again)
        self.assertTrue(again["already_in_project"])
        self.assertEqual(file_documents(prj), want)

        missing = tool(main.add_project_document(None, str(prj), str(self.tmp / "none.SchDoc")))
        self.assertFalse(missing.get("success"), missing)
        before = existing.read_bytes()
        over = tool(main.add_project_document(None, str(prj), str(existing), create=True))
        self.assertFalse(over.get("success"), over)
        self.assertIn("exists", over["error"])
        self.assertEqual(existing.read_bytes(), before)
        kind = tool(main.add_project_document(None, str(prj), str(self.tmp / "x.OutJob"), create=True))
        self.assertFalse(kind.get("success"), kind)
        self.assertEqual(file_documents(prj), want, "a refused add changed the project")

    def test_create_libraries(self):
        """A28: create=True makes an empty .SchLib or .PcbLib, in the
        project named, and the batch tools fill it."""
        prj = self.tmp / "Libs.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])
        sch = self.tmp / "Parts.SchLib"
        pcb = self.tmp / "Parts.PcbLib"
        for path, kind in ((sch, "SCHLIB"), (pcb, "PCBLIB")):
            out = tool(main.add_project_document(None, str(prj), str(path), create=True))
            self.assertTrue(out.get("success"), out)
            self.assertTrue(out["created"])
            self.assertTrue(path.is_file(), f"{path.name} was not written")
            self.assertIn({"path": str(path), "kind": kind},
                          [{"path": d["path"], "kind": d["kind"]} for d in out["documents"]], out["documents"])
            self.assertTrue(out["in_project_file"], out)
            self.assertFalse(out["project_modified"], "the project file was not saved")
            self.assertEqual(saved_items(path), [], f"the saved {path.name} is not empty")
            self.assertEqual(library_items(path), [], f"the open {path.name} is not empty")
            self.assertFalse(modified(str(path)), f"{path.name} is left modified")
        self.assertEqual(file_documents(prj), sorted(str(p).lower() for p in (sch, pcb)))
        self.assertEqual(project_documents(prj), sorted(str(p).lower() for p in (sch, pcb)))

        # The batch tools fill them, and a save writes only what they made
        spec = self.tmp / "symbols.txt"
        spec.write_text(f"LIBRARY|{sch}\nSYMBOL|A28_SYM|x|1\nPIN|1|A|eElectricPassive|eRotate180|0|0\n",
                        encoding="utf-8")
        out = tool(main.create_symbols_batch(None, str(spec)))
        self.assertEqual(out.get("created"), 1, out)
        spec = self.tmp / "footprints.txt"
        spec.write_text(f"FPLIB|{pcb}\nFOOTPRINT|A28_FP|x\nPAD|1|0|0|0|Top Layer|0|0|0|0|0|40|40|2\n",
                        encoding="utf-8")
        out = tool(main.create_footprints_batch(None, str(spec)))
        self.assertEqual(out.get("created"), 1, out)
        for path, name in ((sch, "A28_SYM"), (pcb, "A28_FP")):
            self.assertEqual(library_items(path), [name])
            save(path)
            self.assertEqual(saved_items(path), [name], f"the saved {path.name}")

        # Refused: a library that is there, nothing overwritten
        before = sch.read_bytes()
        over = tool(main.add_project_document(None, str(prj), str(sch), create=True))
        self.assertFalse(over.get("success"), over)
        self.assertEqual(sch.read_bytes(), before)

    @unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
    @unittest.skipUnless(SCHLIB.exists(), f"Altium's example library is not at {SCHLIB}")
    def test_new_document_stays_out_of_the_focused_project(self):
        """A new document is taken into the focused project, here a copy of
        the WiFi project: out of it again, and never in its file (A195)."""
        other = self.tmp / "other"
        shutil.copytree(WIFI_DIR, other)
        other_prj = other / "WiFi_miniPCIe.PrjPcb"
        open_project(str(other_prj))
        other_docs = project_documents(other_prj)
        other_file = file_documents(other_prj)
        before = other_prj.read_bytes()
        lib = self.tmp / "Parts.SchLib"
        shutil.copyfile(SCHLIB, lib)
        prj = self.tmp / "Mine.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])

        names = ("New.SchDoc", "New.PcbDoc", "New.SchLib", "New.PcbLib", "Built.SchDoc")
        for name in names:
            with self.subTest(document=name):
                # Focused before each: a new document leaves Free Documents focused
                open_board(str(other / "WiFi.PcbDoc"))
                self.same(script("ResultText := GetWorkspace.DM_FocusedProject.DM_ProjectFullPath;").strip(),
                          other_prj)
                if name == "Built.SchDoc":
                    out = tool(main.build_schematic(
                        None, [{"designator": "R1", "symbol_library": str(lib), "symbol": "RES",
                                "x": 1000, "y": 1000}], project_path=str(prj), sheet_path=str(self.tmp / name)))
                else:
                    out = tool(main.add_project_document(None, str(prj), str(self.tmp / name), create=True))
                self.assertTrue(out.get("success"), out)
                self.same(out.get("detached_from"), other_prj)
                self.assertEqual(other_prj.read_bytes(), before, "the other project's file was written")
        self.assertEqual(project_documents(other_prj), other_docs, "the other project took a new document")
        self.assertFalse(modified(str(other_prj)), "the other project was left modified")
        self.assertEqual(project_documents(prj),
                         sorted(str(self.tmp / n).lower() for n in names))

        # Nor by a later save there, a [DocumentN] section left over included
        script(f"Obj1 := Client.GetDocumentByPath('{other_prj}');\n"
               "Obj1.SetModified(True);\nResultText := 'marked';")
        save(str(other_prj))
        self.assertEqual(file_documents(other_prj), other_file, "the other project's file after a save")

    @unittest.skipUnless(SCHLIB.exists(), f"Altium's example library is not at {SCHLIB}")
    def test_build_schematic_into_a_project(self):
        lib = self.tmp / "Parts.SchLib"
        shutil.copyfile(SCHLIB, lib)
        prj = self.tmp / "Built.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])
        sheet = self.tmp / "Built.SchDoc"
        parts = [{"designator": "R1", "symbol_library": str(lib), "symbol": "RES", "x": 1000, "y": 1000},
                 {"designator": "R2", "symbol_library": str(lib), "symbol": "RES", "x": 2000, "y": 1000}]
        out = tool(main.build_schematic(None, parts, project_path=str(prj), sheet_path=str(sheet)))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(out["parts"], 2, out)
        self.assertTrue(sheet.is_file(), "the sheet was not saved")
        self.same(out["sheet_path"], sheet)
        self.assertIn(str(sheet).lower(), [d["path"].lower() for d in out["project"]["documents"]])
        self.assertTrue(out["project"]["in_project_file"])
        self.assertEqual(file_documents(prj), [str(sheet).lower()])
        self.assertEqual(project_documents(prj), [str(sheet).lower()])
        count = script(f"""var
    D : ISch_Document;
    It : ISch_Iterator;
    C : ISch_GraphicalObject;
    N : Integer;
D := SchServer.GetSchDocumentByPath('{sheet}');
N := 0;
It := D.SchIterator_Create;
It.AddFilter_ObjectSet(MkSet(eSchComponent));
C := It.FirstSchObject;
while C <> nil do
begin
    N := N + 1;
    C := It.NextSchObject;
end;
D.SchIterator_Destroy(It);
ResultText := IntToStr(N) + '|' + BoolToStr(Client.GetDocumentByPath('{sheet}').Modified, True);""").strip()
        self.assertEqual(count, "2|False", "the project's sheet holds the parts, saved")

        # A sheet is saved into a project only: neither is given alone
        alone = tool(main.build_schematic(None, parts, sheet_path=str(self.tmp / "Alone.SchDoc")))
        self.assertFalse(alone.get("success"), alone)
        alone = tool(main.build_schematic(None, parts, project_path=str(prj)))
        self.assertFalse(alone.get("success"), alone)


# A 2000 x 1000 mil board with its top right corner rounded (200 mil),
# given clockwise
ROUNDED = [[0, 0], [0, 1000], {"x": 1800, "y": 1000, "arc_center": [1800, 800], "clockwise": True},
           [2000, 800], [2000, 0]]
# A 50 mm round board
ROUND_MM = [{"x": 0, "y": 25, "arc_center": [25, 25], "clockwise": False},
            {"x": 50, "y": 25, "arc_center": [25, 25], "clockwise": False}]


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveBoardShapeTest(_Temp):
    def setUp(self):
        super().setUp()
        self.board = str(self.tmp / "shape.PcbDoc")
        shutil.copyfile(WIFI, self.board)
        open_board(self.board)

    def summary(self):
        out = tool(main.get_board_summary(None))
        self.same(out["pcb_path"], self.board)
        return out["board_outline"]

    def test_outline_in_mils_with_an_arc(self):
        before = self.summary()
        out = tool(main.set_board_shape(None, outline=ROUNDED, board_path=self.board))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(out["outline"], ROUNDED, "the outline read back")
        self.assertEqual(out["bounding_box"], {"x1": 0, "y1": 0, "x2": 2000, "y2": 1000,
                                               "width": 2000, "height": 1000}, out)
        self.assertEqual(out["unit"], "mil")
        self.assertTrue(out["board_modified"])
        now = self.summary()
        self.assertNotEqual(now, before)
        self.assertEqual((now["x1_mm"], now["y1_mm"], now["width_mm"], now["height_mm"], now["vertex_count"]),
                         (0, 0, 50.8, 25.4, 5), now)
        # an arc, not a corner: the corner is outside, just in from the arc inside
        self.assertFalse(inside(self.board, 1990, 990))
        self.assertTrue(inside(self.board, 1900, 900))
        self.assertTrue(inside(self.board, 1000, 500))
        self.assertTrue(modified(self.board))
        save(self.board)
        self.assertEqual(saved_outline(self.board)[:5],
                         [(0, 0, 0), (0, 0, 1000), (1, 1800, 1000), (0, 2000, 800), (0, 2000, 0)],
                         "the outline in the saved file")

    def test_outline_in_mm(self):
        out = tool(main.set_board_shape(None, outline=ROUND_MM, unit="mm", board_path=self.board))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(out["unit"], "mm")
        self.assertEqual(out["outline"], ROUND_MM)
        self.assertEqual(out["bounding_box"], {"x1": 0, "y1": 0, "x2": 50, "y2": 50, "width": 50, "height": 50})
        now = self.summary()
        self.assertEqual((now["x1_mm"], now["y1_mm"], now["width_mm"], now["height_mm"], now["vertex_count"]),
                         (0, 0, 50, 50, 2), now)
        self.assertTrue(inside(self.board, 984, 984))       # the centre
        self.assertFalse(inside(self.board, 100, 100))      # inside the box, outside the circle

    def test_a_refused_outline_leaves_the_board(self):
        before = self.summary()
        self.assertFalse(modified(self.board))
        crossing = [[100, 0], [1000, 0], [0, 1000], [1000, 2000]]
        out = tool(main.set_board_shape(None, outline=crossing, board_path=self.board))
        self.assertFalse(out.get("success"), out)
        self.assertIn("crosses itself", out["error"])
        bad_arc = [[0, 0], {"x": 1000, "y": 0, "arc_center": [500, 100]}, [1000, 1000]]
        out = tool(main.set_board_shape(None, outline=bad_arc, board_path=self.board))
        self.assertFalse(out.get("success"), out)
        out = tool(main.set_board_shape(None, board_path=self.board))
        self.assertFalse(out.get("success"), out)
        out = tool(main.set_board_shape(None, outline=ROUNDED, mechanical_layer="Mechanical 1",
                                        board_path=self.board))
        self.assertFalse(out.get("success"), out)
        out = tool(main.set_board_shape(None, mechanical_layer="No Such Layer", board_path=self.board))
        self.assertFalse(out.get("success"), out)
        self.assertIn("mechanical layer", out["error"])
        self.assertEqual(self.summary(), before)
        self.assertFalse(modified(self.board), "a refused call changed the board")


def board_regions(board):
    """The board's own region(s) as Altium holds them, read by script, not
    through the tool: the free Multi Layer regions of kind board cutout, each
    as {"area": mm² by Altium, "points": [(x, y)] mm from the board origin,
    "layer"}."""
    out = script(f"""var
    B : IPCB_Board;
    It : IPCB_BoardIterator;
    R : IPCB_Region;
    C : IPCB_Contour;
    I : Integer;
    S : String;
B := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := B.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRegionObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
R := It.FirstPCBObject;
while R <> nil do
begin
    if (R.Kind = eRegionKind_BoardCutout) and (not R.InComponent) and (not R.InPolygon) then
    begin
        C := R.MainContour;
        S := S + 'R|' + FloatToStr(R.Area / 100000000.0) + '|' + IntToStr(R.Layer);
        for I := 0 to C.Count - 1 do
            S := S + '|' + IntToStr(C.x[I] - B.XOrigin) + ',' + IntToStr(C.y[I] - B.YOrigin);
        S := S + #13#10;
    end;
    R := It.NextPCBObject;
end;
B.BoardIterator_Destroy(It);
ResultText := S;""")
    regions = []
    for line in out.splitlines():
        if not line.startswith("R|"):
            continue
        f = line.split("|")
        pts = [tuple(int(v) / 10000 * 0.0254 for v in p.split(",")) for p in f[3:]]
        regions.append({"area": float(f[1].replace(",", ".")) * 0.0254 ** 2, "layer": int(f[2]), "points": pts})
    return regions


def board_outline(board, points):
    """Altium's board outline as the rest of Altium sees it in the session,
    read by script, not through the tool and without invalidating it first
    (as auto_place_silkscreen reads it): (BoardOutline.AreaSize in mm²,
    [BoardOutline.PointInPolygon at each (x, y) mm from the board origin])."""
    body = ["var B : IPCB_Board; O : IPCB_BoardOutline; S : String;",
            f"B := PCBServer.GetPCBBoardByPath('{board}');", "O := B.BoardOutline;",
            "S := FloatToStr(O.AreaSize / 100000000.0);"]
    for x, y in points:
        body.append(f"S := S + '|' + BoolToStr(O.PointInPolygon(B.XOrigin + {round(x / 0.0254 * 10000)}, "
                    f"B.YOrigin + {round(y / 0.0254 * 10000)}), True);")
    body.append("ResultText := S;")
    out = script("\n".join(body)).strip().split("|")
    return float(out[0].replace(",", ".")) * 0.0254 ** 2, [v == "True" for v in out[1:]]


def polygon_area_mm2(pts):
    n = len(pts)
    return abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2


def inside_polygon(x, y, pts):
    """Whether (x, y) is inside the polygon pts (even-odd rule)."""
    hit = False
    for i in range(len(pts)):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


# A 50 x 40 mm board with its lower left corner rounded (5 mm): 1994.63 mm²
CORNER_MM = [[5, 0], [50, 0], [50, 40], [0, 40],
             {"x": 0, "y": 5, "arc_center": [5, 5], "clockwise": False}]
CORNER_AREA = 2000 - 25 * (1 - math.pi / 4)
# The same area with its upper right corner rounded, the arc mid-way round
# the outline, then that shape moved 10 mm: the shapes after which Altium's
# BoardOutline read a stale polygon in the session (A25, 2026-12-05)
ARC_MID_MM = [[0, 0], [50, 0], {"x": 50, "y": 35, "arc_center": [45, 35]}, [45, 40], [0, 40]]
ARC_MID_MOVED_MM = [[10, 10], [60, 10], {"x": 60, "y": 45, "arc_center": [55, 45]}, [55, 50], [10, 50]]
# Each shape asked, its area in mm², points inside and outside it in mm
SHAPES = [
    (ARC_MID_MM, CORNER_AREA, [(25, 20), (1, 1), (35, 30), (47, 37)], [(49.5, 39.5), (60, 20), (25, -5), (-5, 20)]),
    (ARC_MID_MOVED_MM, CORNER_AREA, [(35, 30), (11, 11), (58.5, 48.5)],
     [(59.9, 49.9), (5, 5), (62, 5), (9, 30), (55, 8)]),
    ([[10, 10], [40, 10], [40, 30], [10, 30]], 600, [(25, 20), (11, 11)], [(5, 5), (45, 20), (25, 35)]),
]


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveBoardRegionTest(_Temp):
    """A25: Altium keeps the board's own region (Multi Layer, board cutout,
    the Default Layer Stack Region) on its default 152.4 x 101.6 mm or on the
    old outline; set_board_shape sets it to the new one. And Board.BoardOutline
    read a stale polygon in the session after the call (its AreaSize and
    PointInPolygon), until a save and reload. Read back from Altium by
    script, never from the tool's result."""

    def check_outline(self, board, area, in_points, out_points):
        got, inside_flags = board_outline(board, list(in_points) + list(out_points))
        self.assertAlmostEqual(got, area, delta=area * 0.0005,
                               msg="Altium's BoardOutline.AreaSize in the session after set_board_shape")
        for (x, y), flag in zip(in_points, inside_flags):
            self.assertTrue(flag, f"BoardOutline.PointInPolygon: ({x}, {y}) mm is inside the board")
        for (x, y), flag in zip(out_points, inside_flags[len(in_points):]):
            self.assertFalse(flag, f"BoardOutline.PointInPolygon: ({x}, {y}) mm is outside the board")

    def check_region(self, board, area, in_points, out_points):
        regions = board_regions(board)
        self.assertEqual(len(regions), 1, f"the board's own region: {regions}")
        region = regions[0]
        self.assertAlmostEqual(region["area"], area, delta=area * 0.0005, msg="the region's area by Altium")
        self.assertAlmostEqual(polygon_area_mm2(region["points"]), area, delta=area * 0.0005,
                               msg="the area of the region's contour")
        for x, y in in_points:
            self.assertTrue(inside_polygon(x, y, region["points"]), f"({x}, {y}) mm is inside the board")
        for x, y in out_points:
            self.assertFalse(inside_polygon(x, y, region["points"]), f"({x}, {y}) mm is outside the board")

    def reshape_twice(self, board):
        # A 50 x 40 mm shape with one 5 mm rounded corner; points inside, one
        # beyond the board, one inside the box but outside the rounded corner
        out = tool(main.set_board_shape(None, outline=CORNER_MM, unit="mm", board_path=board))
        self.assertTrue(out.get("success"), out)
        self.check_region(board, CORNER_AREA, [(25, 20), (45, 35)], [(60, 20), (1, 1)])
        self.check_outline(board, CORNER_AREA, [(25, 20), (45, 35)], [(60, 20), (1, 1)])
        self.assertAlmostEqual(out["region"]["area"], CORNER_AREA, delta=CORNER_AREA * 0.0005)
        # Again, on a board the region now follows: a 30 x 20 mm rectangle away from the origin
        out = tool(main.set_board_shape(None, outline=[[10, 10], [40, 10], [40, 30], [10, 30]], unit="mm",
                                        board_path=board))
        self.assertTrue(out.get("success"), out)
        self.check_region(board, 600, [(25, 20), (11, 11)], [(5, 5), (45, 20), (25, 35)])
        self.check_outline(board, 600, [(25, 20), (11, 11)], [(5, 5), (45, 20), (25, 35)])

    def reshape_in_turn(self, board):
        # The shapes one after another, the outline and the region read after each
        for shape, area, in_points, out_points in SHAPES:
            out = tool(main.set_board_shape(None, outline=shape, unit="mm", board_path=board))
            self.assertTrue(out.get("success"), out)
            self.check_region(board, area, in_points, out_points)
            self.check_outline(board, area, in_points, out_points)

    @unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
    def test_a_saved_board(self):
        board = str(self.tmp / "region.PcbDoc")
        shutil.copyfile(WIFI, board)
        open_board(board)
        self.assertEqual(len(board_regions(board)), 1, "the example board has one board region of its own")
        self.reshape_twice(board)
        self.reshape_in_turn(board)

    def test_a_board_just_made(self):
        # Made by the tools and never saved, as the scenario of 2026-11-14 had it
        prj = self.tmp / "Fresh.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])
        board = str(self.tmp / "Fresh.PcbDoc")
        self.assertTrue(tool(main.add_project_document(None, str(prj), board, create=True))["success"])
        self.reshape_in_turn(board)

    def test_a_shape_from_a_mechanical_layer_after_a_reshape(self):
        prj = self.tmp / "Mech.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])
        board = str(self.tmp / "Mech.PcbDoc")
        self.assertTrue(tool(main.add_project_document(None, str(prj), board, create=True))["success"])
        for shape in (ARC_MID_MM, ARC_MID_MOVED_MM):
            out = tool(main.set_board_shape(None, outline=shape, unit="mm", board_path=board))
            self.assertTrue(out.get("success"), out)
        # A 30 x 20 mm rectangle beside it on Mechanical 1, in mils
        mm = 1 / 0.0254
        x1, y1, x2, y2 = (round(v * mm) for v in (70, 10, 100, 30))
        draw(board, "eMechanical1", [("T", x1, y1, x2, y1), ("T", x2, y1, x2, y2), ("T", x2, y2, x1, y2),
                                     ("T", x1, y2, x1, y1)])
        out = tool(main.set_board_shape(None, mechanical_layer="Mechanical 1", unit="mm", board_path=board))
        self.assertTrue(out.get("success"), out)
        area = (x2 - x1) * (y2 - y1) * 0.0254 ** 2
        inside_pts, outside_pts = [(85, 20), (71, 11)], [(35, 30), (60, 20), (101, 20)]
        self.check_region(board, area, inside_pts, outside_pts)
        self.check_outline(board, area, inside_pts, outside_pts)

    def test_a_board_just_made_then_saved(self):
        prj = self.tmp / "Region.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])
        board = str(self.tmp / "Region.PcbDoc")
        self.assertTrue(tool(main.add_project_document(None, str(prj), board, create=True))["success"])
        save(board)
        regions = board_regions(board)
        self.assertEqual(len(regions), 1, f"the new board's own region: {regions}")
        self.assertAlmostEqual(regions[0]["area"], 152.4 * 101.6, delta=1, msg="Altium's default region")
        self.reshape_twice(board)


# A 3000 x 2000 mil rounded rectangle (250 mil corners) drawn on a mechanical
# layer, its pieces out of order and some reversed: T is a track (x1, y1, x2,
# y2), A an arc (cx, cy, r, start, end), mils and degrees
DRAWN = [("T", 2750, 2000, 250, 2000), ("A", 250, 250, 250, 180, 270), ("T", 3000, 250, 3000, 1750),
         ("A", 2750, 1750, 250, 0, 90), ("T", 0, 1750, 0, 250), ("A", 2750, 250, 250, 270, 360),
         ("T", 250, 0, 2750, 0), ("A", 250, 1750, 250, 90, 180)]
# A mounting hole's circle inside it, and a line below it, not closed
HOLE = ("A", 500, 500, 60, 0, 360)
STRAY = ("T", 0, -500, 3000, -500)


def draw(board, layer, pieces):
    lines = ["var\n    B : IPCB_Board;\n    T : IPCB_Track;\n    A : IPCB_Arc;",
             f"B := PCBServer.GetPCBBoardByPath('{board}');", "PCBServer.PreProcess;"]
    for p in pieces:
        if p[0] == "T":
            lines.append("T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);")
            lines.append(f"T.x1 := B.XOrigin + {p[1] * 10000}; T.y1 := B.YOrigin + {p[2] * 10000}; "
                         f"T.x2 := B.XOrigin + {p[3] * 10000}; T.y2 := B.YOrigin + {p[4] * 10000};")
            lines.append(f"T.Width := 100000; T.Layer := {layer}; B.AddPCBObject(T);")
            lines.append("PCBServer.SendMessageToRobots(B.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, "
                         "T.I_ObjectAddress);")
        else:
            lines.append("A := PCBServer.PCBObjectFactory(eArcObject, eNoDimension, eCreate_Default);")
            lines.append(f"A.XCenter := B.XOrigin + {p[1] * 10000}; A.YCenter := B.YOrigin + {p[2] * 10000}; "
                         f"A.Radius := {p[3] * 10000}; A.StartAngle := {p[4]}; A.EndAngle := {p[5]};")
            lines.append(f"A.LineWidth := 100000; A.Layer := {layer}; B.AddPCBObject(A);")
            lines.append("PCBServer.SendMessageToRobots(B.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, "
                         "A.I_ObjectAddress);")
    lines += ["PCBServer.PostProcess;", "ResultText := 'drawn';"]
    script("\n".join(lines))


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveShapeFromLayerTest(_Temp):
    def setUp(self):
        super().setUp()
        # A new board, made by the tools, in a new project
        prj = self.tmp / "Layer.PrjPcb"
        self.assertTrue(tool(main.create_project(None, str(prj)))["success"])
        self.board = str(self.tmp / "Layer.PcbDoc")
        out = tool(main.add_project_document(None, str(prj), self.board, create=True))
        self.assertTrue(out.get("success"), out)

    def outline_vertex_count(self):
        return int(script(f"ResultText := IntToStr(PCBServer.GetPCBBoardByPath('{self.board}')"
                          ".BoardOutline.PointCount);").strip())

    def test_shape_from_a_mechanical_layer(self):
        draw(self.board, "eMechanical1", DRAWN + [HOLE, STRAY])
        out = tool(main.set_board_shape(None, mechanical_layer="Mechanical 1", board_path=self.board))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(out["bounding_box"], {"x1": 0, "y1": 0, "x2": 3000, "y2": 2000,
                                               "width": 3000, "height": 2000}, out)
        arcs = sorted((tuple(v["arc_center"]), v["clockwise"]) for v in out["outline"] if isinstance(v, dict))
        self.assertEqual(len(out["outline"]), 8, out["outline"])
        self.assertEqual([a[0] for a in arcs], [(250, 250), (250, 1750), (2750, 250), (2750, 1750)])
        self.assertEqual(len({a[1] for a in arcs}), 1, "every corner turns the same way")
        corners = sorted(tuple(v) if isinstance(v, list) else (v["x"], v["y"]) for v in out["outline"])
        self.assertEqual(corners, sorted([(0, 250), (0, 1750), (250, 0), (250, 2000), (2750, 0), (2750, 2000),
                                          (3000, 250), (3000, 1750)]))
        self.assertEqual(out["from_layer"]["layer"], "Mechanical 1")
        self.assertEqual(out["from_layer"]["pieces"], 8)
        self.assertEqual(len(out["from_layer"]["other_closed_shapes"]), 1, out["from_layer"])
        self.assertEqual(len(out["from_layer"]["not_closed"]), 1, out["from_layer"])
        now = tool(main.get_board_summary(None))["board_outline"]
        self.assertEqual((now["x1_mm"], now["y1_mm"], now["width_mm"], now["height_mm"], now["vertex_count"]),
                         (0, 0, 76.2, 50.8, 8), now)
        self.assertFalse(inside(self.board, 10, 10), "a rounded corner")
        self.assertTrue(inside(self.board, 1500, 1000))

    def test_a_gap_is_refused(self):
        before = self.outline_vertex_count()
        draw(self.board, "eMechanical1", DRAWN[1:])
        out = tool(main.set_board_shape(None, mechanical_layer="Mechanical 1", board_path=self.board))
        self.assertFalse(out.get("success"), out)
        self.assertIn("no closed shape", out["error"])
        ends = sorted(tuple(e) for e in out["not_closed"][0]["open_ends"])
        self.assertEqual(ends, [(250, 2000), (2750, 2000)], out)
        self.assertEqual(self.outline_vertex_count(), before)


if __name__ == "__main__":
    unittest.main()
