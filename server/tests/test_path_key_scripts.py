"""A36: the DelphiScripts compare documents by one form of the path.

A board open under its 8.3 short name (C:\\Users\\ABCDEF~1\\SHORTP~1.PCB) is the
board a tool is asked for by its long path, not a file to open a second time.
The scripts cannot be run here; these check that the places that find an open
document by a path go through PathKey (the 8.3 form of the file), that the
sandbox's SaveDoc does the same, and that a board under a short name still
counts as a board. The behaviour itself is tests/test_live_short_path_board.py.
"""
import re
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parent.parent
UTILS = (SERVER / "AltiumScript" / "other_utils.pas").read_text(encoding="utf-8")
SANDBOX = (SERVER / "SandboxScript" / "Sandbox.pas").read_text(encoding="utf-8")


def body(text, name):
    """The text of a routine, from its header to the next routine's."""
    m = re.search(r"^(?:function|procedure) " + name + r"\b.*?(?=^(?:function|procedure) )", text, re.S | re.M)
    assert m, name
    return m.group(0)


class PathKeyTest(unittest.TestCase):
    def test_path_key_is_the_short_form_of_a_file_made_to_one_spelling(self):
        text = body(UTILS, "PathKey")
        self.assertIn("ExtractShortPathName(", text)
        self.assertIn("NormalizedPath(", text)
        # Slashes turned back before the short form is asked for
        self.assertIn("'/', '\\'", text)

    def test_find_open_document_compares_by_path_key(self):
        text = body(UTILS, "FindOpenDocument")
        self.assertIn("PathKey(Path)", text)
        self.assertIn("PathKey(Module.Documents[j].FileName)", text)

    def test_focus_board_by_path_finds_the_board_by_path_key(self):
        text = body(UTILS, "FocusBoardByPath")
        self.assertIn("FindOpenDocument(Path)", text)
        self.assertNotIn("GetDocumentByPath", text)
        self.assertNotIn("ExpandFileName", text)
        self.assertIn("PathKey(Board.FileName) <> PathKey(Path)", text)

    def test_the_helpers_come_before_their_first_use(self):
        # A script routine is not seen before its declaration
        for name in ("NormalizedPath", "PathKey", "FindOpenDocument"):
            self.assertLess(UTILS.index("function " + name + "("), UTILS.index("function FocusBoardByPath("), name)

    def test_a_board_under_its_short_name_is_a_board(self):
        text = body(UTILS, "FocusedBoard")
        self.assertIn("'.PCBDOC'", text)
        self.assertIn("'.PCB'", text)

    def test_sandbox_find_doc_and_save_doc_use_the_same_comparison(self):
        self.assertIn("ExtractShortPathName(", body(SANDBOX, "SbxPathKey"))
        self.assertIn("SbxPathKey(Module.Documents[J].FileName)", body(SANDBOX, "SbxFindDoc"))
        save = body(SANDBOX, "SaveDoc")
        self.assertIn("SbxFindDoc(Path)", save)
        self.assertNotIn("GetDocumentByPath", save)
        for name in ("SbxNormPath", "SbxPathKey", "SbxFindDoc"):
            self.assertLess(SANDBOX.index("function " + name + "("), SANDBOX.index("procedure SaveDoc("), name)


if __name__ == "__main__":
    unittest.main()
