"""An offline run gets an exchange folder and a data folder of its own (A87).

Both are made under %TEMP% when the tests package is imported, one pair per
process, and removed when it ends, so that no test writes where the servers on
this machine work. A live run (ALTIUM_LIVE=1) keeps the real ones: Altium's
scripts answer there.

The data folder is ALTIUM_MCP_HOME, which the server reads. The exchange folder
has no such setting, being a path Altium's scripts hold too, so main is loaded
here with that one path replaced in its source; the file is not changed.
"""
import atexit
import importlib.machinery
import logging
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path

_SERVER = Path(__file__).resolve().parent.parent
_EXCHANGE_LINE = b'Path("C:/Users/Public/altium_mcp")'


class _MainLoader(importlib.machinery.SourceFileLoader):
    def __init__(self, fullname, path, exchange):
        super().__init__(fullname, path)
        self.exchange = exchange

    def get_code(self, fullname):
        # Compiled here each time: no cached bytecode is read or written, which
        # would be the other folder's
        source = self.get_data(self.path)
        if source.count(_EXCHANGE_LINE) != 1:
            raise ImportError(f"{self.path} no longer holds {_EXCHANGE_LINE.decode()} once: "
                              "the tests cannot give it a scratch exchange folder")
        scratch = f"Path({self.exchange!r})".encode("utf-8")
        return compile(source.replace(_EXCHANGE_LINE, scratch), self.path, "exec",
                       dont_inherit=True)


class _MainFinder:
    def __init__(self, exchange):
        self.exchange = exchange

    def find_spec(self, fullname, path=None, target=None):
        if fullname != "main":
            return None
        spec = importlib.machinery.PathFinder.find_spec(fullname, path)
        if spec is None or Path(spec.origin).resolve() != _SERVER / "main.py":
            return None
        spec.loader = _MainLoader(fullname, spec.origin, self.exchange)
        return spec


def _remove(root):
    logging.shutdown()  # the log in the data folder is held open
    for folder, _, files in os.walk(root):
        for name in files:  # a snapshot of a read-only file is read-only too
            try:
                os.chmod(os.path.join(folder, name), stat.S_IWRITE)
            except OSError:
                pass
    shutil.rmtree(root, ignore_errors=True)


def _use_scratch_folders():
    root = tempfile.mkdtemp(prefix="altium_mcp_tests_")
    atexit.register(_remove, root)
    os.environ["ALTIUM_MCP_HOME"] = os.path.join(root, "home")
    sys.meta_path.insert(0, _MainFinder(Path(root, "exchange").as_posix()))


if os.environ.get("ALTIUM_LIVE") != "1":
    _use_scratch_folders()
