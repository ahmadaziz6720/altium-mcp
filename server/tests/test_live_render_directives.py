"""Live test of render_sheet's parameter sets and blankets (A144, A190) and of
its harnesses (A193): its picture of a saved sheet is held against Altium's own
capture of the same sheet.

The sheets are copies of examples Altium installs (skipped when they are not
there). The first is emptied by script and made small, so that the capture shows
it at about one pixel a mil, and closed unsaved after its one save; the harnesses
are an area of an example as it is. See tests/live_altium.py for how to run it.
"""
import asyncio
import io
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, remove_folder,
                               script)

if LIVE:
    import main
    import win32api
    from PIL import Image, ImageChops, ImageFilter

EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Bluetooth Sentinel\Host_Controller.SchDoc")
WIDTH, HEIGHT = 1400, 1000
# The four turns of each kind, clear of the toolbar over the top of the view
SETS = [(150, 700, 0, "NETS", ""), (650, 550, 1, "NETS", ""), (400, 400, 2, "NETS", ""), (650, 400, 3, "NETS", ""),
        (900, 700, 0, "", "Tiny"), (1000, 700, 1, "", "Tiny"), (900, 600, 2, "", "Tiny"), (1000, 600, 3, "", "Tiny"),
        (1100, 700, 0, "PAIR", "Pair"), (1000, 350, 1, "PAIR", "Pair"), (1350, 500, 2, "PAIR", "Pair"),
        (1100, 350, 3, "PAIR", "Pair")]
BLANKET = [(100, 50), (500, 50), (500, 100), (450, 150), (100, 150)]
# Collapsed, green: a low one, a high one, one with its top left corner cut off
COLLAPSED = {"low": [(560, 20), (860, 20), (860, 170), (560, 170)],
             "high": [(1180, 20), (1380, 20), (1380, 270), (1180, 270)],
             "cut": [(870, 20), (1040, 20), (1040, 330), (970, 330), (870, 280)]}


def point(x, y):
    return f"Point(MilsToCoord({x}), MilsToCoord({y}))"


def blanket(points, colour, more):
    return ("BL := SchServer.SchObjectFactory(eBlanket, eCreate_Default);\n"
            f"BL.VerticesCount := {len(points)};\n"
            + "".join(f"BL.Vertex[{i}] := {point(*p)};\n" for i, p in enumerate(points, 1))
            + f"BL.IsSolid := False;\nBL.Transparent := True;\nBL.Color := {colour};\nBL.AreaColor := $FFFFFF;\n"
              f"{more};\nDoc.RegisterSchObjectInContainer(BL);\n")


def shown_parameter(name, x, y):
    return (f"Pa := SchServer.SchObjectFactory(eParameter, eCreate_Default);\nPa.Name := '{name}';\n"
            f"Pa.Text := 'False';\nPa.IsHidden := False;\nPa.ShowName := True;\nPa.Color := $0000FF;\n"
            f"Pa.Location := {point(x, y)};\n")


def build(path):
    """Empty the open copy, place the sets, one blue blanket, the collapsed
    ones and two red parameters Altium does not show, save it."""
    body = shown_parameter("Note", 100, 180) + "Doc.RegisterSchObjectInContainer(Pa);\n"
    for x, y, turn, name, kind in SETS:
        body += (f"PS := SchServer.SchObjectFactory(eParameterSet, eCreate_Default);\nPS.Location := {point(x, y)};\n"
                 f"PS.Orientation := {turn};\nPS.Name := '{name}';\nPS.Color := $0000FF;\n"
                 f"PS.Style := eParameterSet{'Tiny' if kind == 'Tiny' else 'Large'};\n")
        if kind == "Pair":
            body += ("Pa := SchServer.SchObjectFactory(eParameter, eCreate_Default);\nPa.Name := 'DifferentialPair';\n"
                     f"Pa.Text := 'True';\nPa.IsHidden := True;\nPa.Location := {point(x, y)};\nPS.AddSchObject(Pa);\n")
        elif (x, y) == SETS[0][:2]:
            body += shown_parameter("DifferentialPair", 100, 250) + "PS.AddSchObject(Pa);\n"
        body += "Doc.RegisterSchObjectInContainer(PS);\n"
    body += blanket(BLANKET, "$FF0000", "BL.LineStyle := eLineStyleDashed")
    for points in COLLAPSED.values():
        body += blanket(points, "$00FF00", "BL.Collapsed := True")
    return script(f"""var
  Doc : ISch_Document; D : IServerDocument; It : ISch_Iterator; O : ISch_BasicContainer; Lst : TInterfaceList;
  PS : ISch_ParameterSet; Pa : ISch_Parameter; BL : ISch_Blanket; I : Integer;
begin
D := Client.OpenDocument('SCH', '{path}');
Client.ShowDocument(D);
Doc := SchServer.GetSchDocumentByPath('{path}');
if Doc = nil then ResultText := 'the copy did not open'
else begin
Lst := TInterfaceList.Create;
It := Doc.SchIterator_Create;
It.SetState_IterationDepth(eIterateFirstLevel);
O := It.FirstSchObject;
while O <> nil do begin Lst.Add(O); O := It.NextSchObject; end;
Doc.SchIterator_Destroy(It);
for I := 0 to Lst.Count - 1 do Doc.RemoveSchObject(Lst.Items[I]);
Doc.UseCustomSheet := True;
Doc.CustomX := MilsToCoord({WIDTH});
Doc.CustomY := MilsToCoord({HEIGHT});
Doc.BorderOn := False;
Doc.TitleBlockOn := False;
Doc.VisibleGridOn := False;
Doc.UpdateDocumentProperties;
{body}
Doc.GraphicallyInvalidate;
D.SetModified(True);
ResultText := BoolToStr(D.DoFileSave(''), True);
end;
end;""").strip()


def sheet_area(shot):
    """The capture cut to the sheet, and its pixels per mil."""
    paper = (255, 252, 248)
    wide, high = shot.size
    ys = [y for y in range(high) if shot.getpixel((wide // 2, y)) == paper]
    xs = [x for x in range(wide) if shot.getpixel((x, ys[-1])) == paper]
    k = (xs[-1] + 1 - xs[0]) / WIDTH
    bottom = ys[-1] + 1
    return shot.crop((xs[0], round(bottom - HEIGHT * k), xs[-1] + 1, bottom)), k


def ink(image, strong):
    """A mask of the pixels where only the channel strong (0 red, 1 green, 2 blue) is high."""
    out = None
    for i, c in enumerate(image.split()):
        m = c.point([255 if (v > 200 if i == strong else v < 110) else 0 for v in range(256)])
        out = m if out is None else ImageChops.multiply(out, m)
    return out


def apart(a, b):
    """The share of a's ink with none of b's within 2 pixels, and where."""
    left = ImageChops.subtract(a, b.filter(ImageFilter.MaxFilter(5)))
    return left.histogram()[255] / max(1, a.histogram()[255]), left.getbbox()


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(EXAMPLE.exists(), f"Altium's example is not at {EXAMPLE}")
class LiveRenderDirectivesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        front = script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                       "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()
        if front:
            cls.addClassCleanup(script, f"Obj1 := Client.GetDocumentByPath('{front}');\n"
                                        "if Obj1 <> nil then Client.ShowDocument(Obj1);")
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="render_directives_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        sheet = tmp / "Directives.SchDoc"
        shutil.copyfile(EXAMPLE, sheet)
        os.chmod(sheet, 0o666)
        saved = build(sheet)
        if saved != "True":
            raise AssertionError(f"the sheet was not made: {saved}")
        # Opened again: Altium draws some of it otherwise until then
        close_all_under(str(tmp))
        script(f"Obj1 := Client.OpenDocument('SCH', '{sheet}');\nClient.ShowDocument(Obj1);\nResultText := 'open';")
        shot = asyncio.run(main.get_screenshot(None, target=f"document:{sheet}"))
        if not isinstance(shot, list):
            raise AssertionError(f"Altium's picture was not taken: {shot}")
        cls.altium, cls.k = sheet_area(Image.open(io.BytesIO(shot[1].data)).convert("RGB"))
        ours = asyncio.run(main.render_sheet(None, str(sheet), [0, 0, WIDTH, HEIGHT], cls.k * 1000))
        if not isinstance(ours, list):
            raise AssertionError(f"render_sheet: {ours}")
        cls.ours = Image.open(io.BytesIO(ours[1].data)).convert("RGB").crop((0, 0) + cls.altium.size)

    def test_parameter_sets_are_where_altium_draws_them(self):
        # Below the toolbar, whose buttons have red in them
        low = (0, self.altium.size[1] // 8) + self.altium.size
        altium, ours = ink(self.altium, 0).crop(low), ink(self.ours, 0).crop(low)
        self.assertGreater(altium.histogram()[255], 10000, "Altium's own picture shows no parameter sets")
        for what, (share, where) in (("Altium's", apart(altium, ours)), ("render_sheet's", apart(ours, altium))):
            self.assertLess(share, 0.02, f"{share:.0%} of {what} parameter sets is not in the other picture: {where}")

    def test_a_blanket_is_where_altium_draws_it(self):
        # Altium's has the handle that collapses it too, so one way only
        altium, ours = ink(self.altium, 2), ink(self.ours, 2)
        self.assertGreater(ours.histogram()[255], 500, "render_sheet draws no blanket")
        share, where = apart(ours, altium)
        self.assertLess(share, 0.02, f"{share:.0%} of the blanket's outline is not in Altium's picture: {where}")
        a, b = altium.crop((0, altium.size[1] // 2) + altium.size).getbbox(), ours.crop(
            (0, ours.size[1] // 2) + ours.size).getbbox()
        self.assertLessEqual(max(abs(p - q) for p, q in zip(a, b)), 2, f"Altium's outline {a}, render_sheet's {b}")

    def test_a_collapsed_blankets_box_is_where_altium_has_it(self):
        for name, points in COLLAPSED.items():
            with self.subTest(blanket=name):
                xs, ys = [x for x, _ in points], [y for _, y in points]
                part = [round(v * self.k)
                        for v in (min(xs) - 5, HEIGHT - max(ys) - 5, max(xs) + 5, HEIGHT - min(ys) + 5)]
                altium, ours = ink(self.altium, 1).crop(part), ink(self.ours, 1).crop(part)
                self.assertGreater(altium.histogram()[255], 100, "Altium's own picture shows no box")
                self.assertGreater(ours.histogram()[255], 100, "render_sheet draws no box")
                share, where = apart(ours, altium)
                self.assertLess(share, 0.02, f"{share:.0%} of the box is not in Altium's picture: {where}")
                # Altium's has a triangle too, which reaches 10 mil out of a small box
                a, b = altium.getbbox(), ours.getbbox()
                self.assertLessEqual(max(abs(p - q) for p, q in zip(a, b)), 10 * self.k + 2, f"Altium's {a}, ours {b}")


HARNESSES = EXAMPLE.with_name("Microcontroller_STM32F101.SchDoc")
# A whole connector, four entries, a signal harness to a port; left, bottom,
# right, top in mils. The toolbar lies over the top of the view
AREA = (1430, 3540, 3080, 4750)
STRIP = 0.08
# In Altium's picture and in ours, whose papers differ a little: the bracket,
# the entries' dots and names, the signal harness, the connector's fill
INKS = {"bracket": ((143, 158, 201), (143, 158, 201), 12), "entries": ((0, 58, 112), (0, 58, 112), 40),
        "signal harness": ((230, 235, 251), (229, 237, 253), 5), "fill": ((246, 247, 250), (246, 249, 252), 3)}


def coloured(image, colour, near):
    """A mask of the pixels of a colour, but for the strip the toolbar is on."""
    out = Image.new("L", image.size, 255)
    for band, c in zip(image.split(), colour):
        out = ImageChops.multiply(out, band.point([255 if abs(v - c) <= near else 0 for v in range(256)]))
    out.paste(0, (0, 0, image.size[0], int(image.size[1] * STRIP)))
    return out


def harness_masks(altium, ours):
    """{what: (Altium's mask, ours)}, ours moved by up to 12 pixels to where
    the brackets agree: a view is set to the nearest 10 mil only."""
    pairs = {what: (coloured(altium, a, near), coloured(ours, b, near)) for what, (a, b, near) in INKS.items()}
    a, b = pairs["bracket"]
    dx, dy = max(((x, y) for x in range(-12, 13) for y in range(-12, 13)),
                 key=lambda m: ImageChops.multiply(a, ImageChops.offset(b, *m)).histogram()[255])
    return {what: (a, ImageChops.offset(b, dx, dy)) for what, (a, b) in pairs.items()}


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(HARNESSES.exists(), f"Altium's example is not at {HARNESSES}")
class LiveRenderHarnessTest(unittest.TestCase):
    def pictures(self):
        """Altium's capture of the area and render_sheet's, alike in size and scale."""
        check_scripts_are_this_checkouts()
        front = script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                       "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()
        if front:
            self.addCleanup(script, f"Obj1 := Client.GetDocumentByPath('{front}');\n"
                                    "if Obj1 <> nil then Client.ShowDocument(Obj1);")
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="render_harness_live_")))
        self.addCleanup(remove_folder, tmp)
        self.addCleanup(close_all_under, str(tmp))
        sheet = tmp / HARNESSES.name
        shutil.copyfile(HARNESSES, sheet)
        os.chmod(sheet, 0o666)
        l, b, r, t = (v // 10 for v in AREA)
        state = script(f"Obj1 := Client.OpenDocument('SCH', '{sheet}');\nClient.ShowDocument(Obj1);\n"
                       f"Client.CurrentView.SetViewState('Left={l}|Right={r}|Top={t}|Bottom={b}');\n"
                       "ResultText := Client.CurrentView.GetViewState;")
        view = {k: float(v.replace(",", ".")) * 10
                for k, v in (f.split("=", 1) for f in state.strip().split("|") if "=" in f)
                if k in ("Left", "Right", "Top", "Bottom")}
        self.assertEqual(len(view), 4, state)
        shot = asyncio.run(main.get_screenshot(None, target="document"))
        self.assertIsInstance(shot, list, f"Altium's picture was not taken: {shot}")
        altium = Image.open(io.BytesIO(shot[1].data)).convert("RGB")
        k = altium.size[0] / (view["Right"] - view["Left"])
        # The view ends above the row of the editor's tabs, 25 pixels
        top = view["Bottom"] + (altium.size[1] - 25) / k
        area = [view["Left"], top - altium.size[1] / k, view["Right"], top]
        ours = asyncio.run(main.render_sheet(None, str(sheet), area, k * 1000))
        self.assertIsInstance(ours, list, f"render_sheet: {ours}")
        return altium, Image.open(io.BytesIO(ours[1].data)).convert("RGB").resize(altium.size)

    def test_a_harness_is_where_altium_draws_it(self):
        # The edges of the letters are smoothed otherwise: up to 8% is apart
        # with all in place, 20% of the names when they are 4 pixels off
        altium, ours = self.pictures()
        for what, (a, b) in harness_masks(altium, ours).items():
            with self.subTest(what):
                self.assertGreater(a.histogram()[255], 1000, f"Altium's own picture shows no {what}")
                self.assertGreater(b.histogram()[255], 1000, f"render_sheet draws no {what}")
                for whose, (share, where) in (("Altium's", apart(a, b)), ("render_sheet's", apart(b, a))):
                    self.assertLess(share, 0.1, f"{share:.1%} of {whose} {what} is not in the other picture: {where}")


if __name__ == "__main__":
    unittest.main()
