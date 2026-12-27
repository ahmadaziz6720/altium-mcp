"""How a live test's folder is removed (live_altium.remove_folder), with Altium
faked: what is closed there first, and what is said when a removal fails."""
import contextlib
import io
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from tests import live_altium


class FakeAltium:
    """Altium's open documents; stuck: those a close does not close."""

    def __init__(self, names, stuck=()):
        self.names, self.stuck = list(names), set(stuck)

    def close(self, names):
        self.names = [n for n in self.names if n not in names or n in self.stuck]


class RemoveFolderTest(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="cleanup_"))
        self.addCleanup(live_altium.shutil.rmtree, self.folder, ignore_errors=True)
        (self.folder / "Parts.SchLib").write_text("x")

    def remove(self, altium, **args):
        err = io.StringIO()
        with mock.patch.object(live_altium, "open_documents", lambda: list(altium.names)), \
                mock.patch.object(live_altium, "_close_exactly", altium.close), \
                contextlib.redirect_stderr(err):
            live_altium.remove_folder(self.folder, **args)
        return err.getvalue()

    def test_only_the_folders_documents_are_closed(self):
        others = ["PCB1.PcbDoc", "C:/Work/Own.SchDoc", f"{self.folder}2/Near.SchDoc"]
        altium = FakeAltium([*others, str(self.folder / "Parts.SchLib").upper(),
                             f"file:///{self.folder.as_posix()}/report.htm"])
        self.assertEqual(self.remove(altium), "")
        self.assertEqual(altium.names, others)
        self.assertFalse(self.folder.exists())

    def test_a_file_held_a_moment_is_tried_again(self):
        held = open(self.folder / "Parts.SchLib")
        timer = threading.Timer(0.6, held.close)
        timer.start()
        self.addCleanup(timer.join)
        self.assertEqual(self.remove(FakeAltium([])), "")
        self.assertFalse(self.folder.exists())

    def test_a_removal_that_fails_is_said_with_the_files_left(self):
        with open(self.folder / "Parts.SchLib"):
            said = self.remove(FakeAltium([]), seconds=0.3)
        self.assertIn(f"LEFT BEHIND: {self.folder}, not removed in 0.3 s: Parts.SchLib", said)
        self.assertTrue(self.folder.exists())

    def test_a_document_still_open_fails_the_cleanup(self):
        name = str(self.folder / "Parts.SchLib")
        with self.assertRaisesRegex(AssertionError, "still open in Altium.*Parts.SchLib"):
            self.remove(FakeAltium([name], stuck=[name]))
        self.assertFalse(self.folder.exists())

    def test_the_folder_goes_when_altium_does_not_answer(self):
        with mock.patch.object(live_altium, "open_documents", side_effect=AssertionError("no answer")):
            with self.assertRaisesRegex(AssertionError, "no answer"):
                live_altium.remove_folder(self.folder)
        self.assertFalse(self.folder.exists())

    def test_a_folder_not_under_temp_is_refused(self):
        for folder in (Path(__file__).parent, Path(tempfile.gettempdir())):
            with mock.patch.object(live_altium, "open_documents") as asked, \
                    mock.patch.object(live_altium.shutil, "rmtree") as removed:
                with self.assertRaises(ValueError):
                    live_altium.remove_folder(folder)
                asked.assert_not_called()
                removed.assert_not_called()


class UninstallLibrariesTest(unittest.TestCase):
    """uninstall_libraries takes out what is installed from the folder alone,
    and reads the list back."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="cleanup_"))
        self.addCleanup(live_altium.shutil.rmtree, self.folder, ignore_errors=True)
        self.other = "C:\\Libs\\Own.IntLib"
        self.near = f"{self.folder}2\\Near.IntLib"
        self.mine = str(self.folder / "Out" / "Parts.IntLib").upper()

    def uninstall(self, installed, stuck=()):
        def script(body):
            if "UninstallLibrary" in body:
                path = body.split("UninstallLibrary('")[1].split("');")[0]
                if path in installed and path not in stuck:
                    installed.remove(path)
            return "|".join(installed) + "|"

        with mock.patch.object(live_altium, "script", script):
            live_altium.uninstall_libraries(self.folder)

    def test_only_the_folders_libraries_are_taken_out(self):
        installed = [self.other, self.mine, self.near]
        self.uninstall(installed)
        self.assertEqual(installed, [self.other, self.near])

    def test_a_library_still_listed_fails_by_name(self):
        with self.assertRaisesRegex(AssertionError, "still installed in Altium.*PARTS.INTLIB"):
            self.uninstall([self.other, self.mine], stuck=[self.mine])


class NewDocumentTest(unittest.TestCase):
    """new_document's own documents alone are closed at the module's end."""

    def setUp(self):
        self.scripts = []
        for p in (mock.patch.object(live_altium, "_made", set()),
                  mock.patch.object(live_altium.unittest, "addModuleCleanup"),
                  mock.patch.object(live_altium, "open_documents", lambda: ["PCB1.PcbDoc"])):
            p.start()
            self.addCleanup(p.stop)

    def answer(self, text):
        return mock.patch.object(live_altium, "script", lambda body: self.scripts.append(body) or text)

    def test_a_board_left_open_is_closed_and_the_users_stays(self):
        with self.answer("PCB2.PcbDoc"):
            live_altium.new_board()
            live_altium.unittest.addModuleCleanup.assert_called_with(live_altium.close_made)
            self.scripts.clear()
            live_altium.close_made()
        self.assertEqual(len(self.scripts), 1)
        self.assertIn("GetDocumentByPath('PCB2.PcbDoc')", self.scripts[0])
        self.assertEqual(live_altium._made, set())

    def test_a_board_saved_or_closed_is_not_closed_again(self):
        with self.answer("PCB2.PcbDoc"):
            live_altium.close(live_altium.new_board())
            self.assertEqual(live_altium._made, set())
            live_altium.new_board()
        with self.answer("True"):
            live_altium.save_board_as("PCB2.PcbDoc", "x.PcbDoc")
        self.assertEqual(live_altium._made, set())

    def test_a_name_already_open_is_not_taken_as_the_tests(self):
        with self.answer("PCB1.PcbDoc"):
            with self.assertRaisesRegex(AssertionError, "already open"):
                live_altium.new_board()
        self.assertEqual(live_altium._made, set())


if __name__ == "__main__":
    unittest.main()
