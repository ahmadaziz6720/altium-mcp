from mcp.server.fastmcp import FastMCP, Context
from mcp.server.fastmcp.exceptions import ToolError
from mcp.server.fastmcp.utilities.types import Image as MCPImage
from mcp.types import ToolAnnotations
import json
import os
import shutil
import time
import asyncio
import logging
import logging.handlers
import subprocess
import math
import tempfile
from collections import Counter
import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple
import sys
import win32gui
import win32ui
import win32con
import win32api
import win32process
from PIL import Image
from pydantic import create_model, model_validator
import difflib
import glob
import io
import re
import silkscreen
import label_blocks
import script_bundle
import build_info
import pcblib_file
import symbol_footprint
import uuid

from altium_files import long_path, read_altium_text, spec_with_long_library, write_altium_text
from exchange_lock import ExchangeLock
from altium_install import find_altium_exe
import routing
import pcb_layout
import screenshot_target
import foreground_guard
import sandbox
import window_capture
import win_processes
import foreground
import hidden_desktop
import contextlib
import functools
import altium_messages
import pin_map
import resident
import spec_args
from outjob_parser import compact_layers, parse_outjob

# Set MCP_DIR to the directory of the current Python file
MCP_DIR = Path(__file__).parent
# config.json lives in a per-user folder OUTSIDE the install directory and
# outside AppData. Claude Desktop replaces the extension folder on every
# update, which used to reset a hand-picked Altium path; and being an MSIX
# package it redirects its child processes' AppData writes into its own
# LocalCache. start_server.py passes the folder it chose in ALTIUM_MCP_HOME.
# LEGACY_CONFIG_FILE is read once to migrate.
def _data_dir() -> Path:
    override = os.environ.get("ALTIUM_MCP_HOME")
    return Path(override) if override else Path.home() / ".altium-mcp"


class _RotatingLog(logging.handlers.RotatingFileHandler):
    """Rotates like its base class, but keeps logging when it cannot.

    Windows will not rename a file another process has open, and two servers
    (two Claude sessions) often share this log. The base class then fails
    on every record; this one keeps appending and leaves the rotation to the
    next server that starts alone.
    """

    def doRollover(self):
        try:
            super().doRollover()
        except OSError:
            self.maxBytes = 0
            if self.stream is None:
                self.stream = self._open()


# The log sits beside config.json, for the same reasons, and rotates at
# 1 MB with 3 backups. INFO by default: DEBUG adds a line for every MCP
# protocol message. Set ALTIUM_MCP_LOG_LEVEL=DEBUG to get them back.
LOG_FILE = _data_dir() / "altium_mcp.log"
_log_level = logging.getLevelName(os.environ.get("ALTIUM_MCP_LOG_LEVEL", "INFO").upper())
_log_handlers = [logging.StreamHandler()]  # stderr: stdout carries the MCP protocol
try:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    _log_handlers.append(_RotatingLog(str(LOG_FILE), maxBytes=1_000_000, backupCount=3,
                                      encoding="utf-8"))
except OSError:
    pass  # no log file is no reason not to start
logging.basicConfig(
    level=_log_level if isinstance(_log_level, int) else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=_log_handlers
)
logger = logging.getLogger("AltiumMCPServer")

LEGACY_CONFIG_FILE = MCP_DIR / "config.json"
CONFIG_FILE = _data_dir() / "config.json"
DEFAULT_SCRIPT_PATH = MCP_DIR / "AltiumScript" / "Altium_API.PrjScr"

# Use a fixed exchange directory for request/response JSON files.
# Both the Python MCP server and the Altium DelphiScript need to independently
# resolve to the same directory. C:\Users\Public is writable by all users and
# exists on every Windows machine. This avoids fragile script-project-path
# resolution that breaks when Altium caches stale script projects.
# On a hidden desktop it is a folder of that desktop's (hidden_desktop.py), and
# the scripts are given its path when they are merged (script_bundle).
EXCHANGE_DIR = hidden_desktop.exchange_dir(Path("C:/Users/Public/altium_mcp"))
EXCHANGE_DIR.mkdir(parents=True, exist_ok=True)
if hidden_desktop.is_hidden():
    script_bundle.exchange_folder = str(EXCHANGE_DIR)
REQUEST_FILE = EXCHANGE_DIR / "request.json"
RESPONSE_FILE = EXCHANGE_DIR / "response.json"

# Written by the bridge script when it starts a command and, at most once a
# second, while a long command (a batch) is still working
PROGRESS_FILE = EXCHANGE_DIR / "progress.txt"

# The board the PCB commands last ran on, which the bridge script writes as it
# brings a board to the front for one (before run_drc's check starts)
LAST_BOARD_FILE = EXCHANGE_DIR / "last_board.txt"

# Copies of command results (design data) that older bridge scripts left in
# this folder, which every account on the machine can read. Nothing reads
# them. Named one by one: users keep their own script output here too.
LEFTOVER_TEMP_FILES = (
    "temp_board_summary.json", "temp_component_data.json",
    "temp_component_primitives.json", "temp_erc.json",
    "temp_footprint_primitives.json", "temp_json_output.json",
    "temp_layers_data.json", "temp_net_connections.json", "temp_nets_data.json",
    "temp_pins_data.json", "temp_project_components.json",
    "temp_project_info.json", "temp_rules_data.json",
    "temp_schematic_data.json", "temp_search_symbol.json",
    "temp_selected_components.json", "temp_stackup_data.json",
    "temp_symbol_primitives.json", "temp_symbol_reference.json",
)


def _remove_leftover_temp_files(folder: Path = EXCHANGE_DIR):
    for name in LEFTOVER_TEMP_FILES:
        try:
            (folder / name).unlink()
        except OSError:
            pass  # absent, or held open: best effort


_remove_leftover_temp_files()

# Seconds for a running Altium to pick up a request (normally ~1-5 s), for a
# cold Altium launch to get that far, for a started command to go without
# reporting progress, and for any command to finish at all
START_TIMEOUT = 20
START_TIMEOUT_COLD = 240
# How long the resident bridge (A30) gets to claim a request, which it does
# within a tick (100 ms) when Altium is idle; then the script is launched
RESIDENT_TAKE_TIMEOUT = 1.5
# The resident projects, one folder per build (resident.py)
RESIDENT_ROOT = EXCHANGE_DIR / "resident"
RESPONSE_TIMEOUT = 120
RESPONSE_TIMEOUT_MAX = 30 * 60

# How long to wait while another server's command holds the exchange folder
LOCK_TIMEOUT = START_TIMEOUT_COLD + RESPONSE_TIMEOUT
# How long answer_altium_message waits for a command running in Altium: a
# call that meets a message with choices ends within about a second (A24)
ANSWER_LOCK_WAIT = 10

# Commands that change the design or write files. When one of them times out
# it may have done some or all of its work, so it must not just be retried.
# A command that carries its operation in a parameter of its own name (as
# "geometry" does) is listed per operation as "command.operation".
MUTATING_COMMANDS = {
    "create_net_class", "create_schematic_symbol", "set_component_position",
    "move_components", "place_components", "create_symbols_batch", "build_circuit",
    "create_footprints_batch", "layout_duplicator", "layout_duplicator_apply",
    "run_output_jobs", "create_pcb_footprint",
}

# Present while a script the MCP launched is stuck (paused in Altium's
# debugger). Only then is the debugger stopped, so a script the user is
# running or debugging is never stopped. Every server using this exchange
# folder sees it, including after a restart.
STUCK_MARKER = EXCHANGE_DIR / "mcp_script_stuck.txt"


def _is_mutating(command: str, params: Optional[Dict[str, Any]] = None) -> bool:
    """Whether a timed-out command may have changed the design."""
    if command in MUTATING_COMMANDS:
        return True
    operation = (params or {}).get(command)
    return isinstance(operation, str) and f"{command}.{operation}" in MUTATING_COMMANDS


def _mark_script_stuck(what: str):
    try:
        STUCK_MARKER.write_text(what, encoding="utf-8")
    except OSError:
        pass


def _clear_script_stuck():
    try:
        STUCK_MARKER.unlink()
    except OSError:
        pass


ALTIUM_HUNG_ERROR = (
    "Not run: Altium is not responding. It is still starting (loading its projects can take "
    "two minutes: call again), a script or a long command is still running in it, or a script "
    "is stuck in a loop. Nothing can be sent to Altium until it finishes. Scripts "
    "started by run_altium_script stop their while/repeat loops at their deadline; if Altium "
    "stays frozen, only ending X2.EXE frees it, and unsaved work is then lost.")


def _lift_failed_result(response: Dict[str, Any]) -> Dict[str, Any]:
    """Make a command's own failure the response's failure.

    Several bridge commands report failure as their result, e.g.
    {"success": false, "error": "No layer names provided"}, and the bridge
    wraps any result in "success": true. Tools then took the failure for
    success: get_screenshot even captured after its focus step had failed.
    Fields besides the message (per-container results of run_output_jobs,
    for instance) are kept in the error text.
    """
    result = response.get("result")
    if response.get("success") and isinstance(result, dict) and result.get("success") is False:
        error = result.get("error") or result.get("message") or "the command reported failure"
        details = {k: v for k, v in result.items() if k not in ("success", "error", "message")}
        if details:
            error = f"{error} {json.dumps(details)[:2000]}"
        return {**response, "success": False, "error": error}
    return response


# Initialize FastMCP server
mcp = FastMCP("AltiumMCP", instructions="Altium integration through the Model Context Protocol")

READ_ONLY = ToolAnnotations(readOnlyHint=True)


def _tool(read_only: bool = False):
    """Register a tool.

    read_only marks a tool that only reads from Altium, so clients can tell it
    from the tools that change a design. Results stay plain text content: by
    default mcp would infer an output schema from "-> str" and send every
    result twice, once more as structuredContent. What is registered sends a
    JSON reply without indentation; the function itself is given back as it was.
    """
    register = mcp.tool(annotations=READ_ONLY if read_only else None, structured_output=False)

    def decorate(fn):
        register(_compact_reply(fn))
        _refuse_unknown_arguments(mcp._tool_manager.get_tool(fn.__name__))
        return fn

    return decorate


# A JSON string, kept as written, or a run of JSON's blanks between two tokens
_JSON_STRING_OR_BLANK = re.compile(r'("[^"\\]*(?:\\.[^"\\]*)*")|[ \t\r\n]+')


def _compact_json(value):
    """value without its indentation if it is a JSON object or list (A105).

    Only the blanks outside strings go, so every key and number stays as
    written, a repeated key or NaN too. Anything else is given back as it is.
    """
    if not isinstance(value, str) or not value.lstrip().startswith(("{", "[")):
        return value
    try:
        json.loads(value)
    except (ValueError, RecursionError):
        return value
    return _JSON_STRING_OR_BLANK.sub(lambda m: m.group(1) or "", value)


def _compact_reply(fn):
    """fn as it is registered: the same name, signature and docstring, its
    JSON text, or each such text of a mixed reply, sent compact."""
    def compact(reply):
        if isinstance(reply, list):
            return [_compact_json(part) for part in reply]
        return _compact_json(reply)

    if asyncio.iscoroutinefunction(fn):
        async def wrapper(*args, **kwargs):
            return compact(await fn(*args, **kwargs))
    else:
        def wrapper(*args, **kwargs):
            return compact(fn(*args, **kwargs))
    return functools.wraps(fn)(wrapper)


def _refuse_unknown_arguments(tool):
    """Make a call naming an argument the tool does not have fail (A86).

    mcp's argument model drops such a name without a word, so a misspelt
    argument read as success. The listed schema is left as it is.
    """
    model = tool.fn_metadata.arg_model
    names = [field.alias or name for name, field in model.model_fields.items()]

    def known(cls, data):
        unknown = [name for name in data if name not in names]
        if unknown:
            said = []
            for name in unknown:
                near = difflib.get_close_matches(name, names, 1)
                said.append(f"{name} (did you mean {near[0]}?)" if near else name)
            takes = f"its arguments are {', '.join(names)}" if names else "it takes no arguments"
            # Not a ValueError: pydantic would wrap it in its own report
            raise ToolError(f"unknown argument {', '.join(said)}: {takes}. Nothing was run.")
        return data

    tool.fn_metadata.arg_model = create_model(
        model.__name__, __base__=model,
        __validators__={"known": model_validator(mode="before")(classmethod(known))})

class AltiumConfig:
    def __init__(self):
        self.altium_exe_path = ""
        self.script_path = str(DEFAULT_SCRIPT_PATH)
        # The resident bridge (A30); "resident_bridge": false in config.json
        # goes back to a script launch per call
        self.resident_bridge = True
        self.load_config()
    
    def load_config(self):
        """Load configuration, migrating a pre-relocation config.json once."""
        source = CONFIG_FILE if CONFIG_FILE.exists() else LEGACY_CONFIG_FILE
        if source.exists():
            try:
                with open(source, "r") as f:
                    config = json.load(f)
                self.altium_exe_path = config.get("altium_exe_path", "")
                # Only a hand-picked script project is persisted. A saved path
                # that no longer exists (old install folder) falls back to the
                # project shipped beside this file instead of prompting.
                saved_script = config.get("script_path", "")
                if saved_script and os.path.exists(saved_script):
                    self.script_path = saved_script
                self.resident_bridge = config.get("resident_bridge", True) is not False
                logger.info(f"Loaded configuration from {source}")
                if source is LEGACY_CONFIG_FILE:
                    self.save_config()
                else:
                    self._saved = self._as_dict()
            except Exception as e:
                logger.error(f"Error loading configuration: {e}")
                self._create_default_config()
        else:
            logger.info("No configuration file found, creating default")
            self._create_default_config()

    def _create_default_config(self):
        """Create a default configuration file, with Altium's path if it can be found"""
        self.altium_exe_path = find_altium_exe()
        self.save_config()
    
    def _as_dict(self):
        config = {"altium_exe_path": self.altium_exe_path}
        # The default script project belongs to whichever install is running
        # (extension folder or a dev checkout), so it is never written down:
        # both share this file and must not steal each other's scripts.
        if Path(self.script_path) != DEFAULT_SCRIPT_PATH:
            config["script_path"] = self.script_path
        if not self.resident_bridge:
            config["resident_bridge"] = False
        return config

    def save_config(self):
        """Save configuration to file, only when something changed"""
        config = self._as_dict()
        if config == getattr(self, "_saved", None) and CONFIG_FILE.exists():
            return

        try:
            CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(CONFIG_FILE, "w") as f:
                json.dump(config, f, indent=2)
            self._saved = config
            logger.info(f"Saved configuration to {CONFIG_FILE}")
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")

    def discover_altium(self) -> bool:
        """Keep the saved Altium path if it still exists, else look for one.

        Never asks the user, so it is safe at import time. Called again
        before commands, so an Altium started after the server, or one
        updated to a new folder, is picked up without a restart.
        """
        if self.altium_exe_path and os.path.exists(self.altium_exe_path):
            return True
        found = find_altium_exe()
        if not found:
            return False
        logger.info(f"Automatically found Altium at: {found}")
        self.altium_exe_path = found
        self.save_config()
        return True

    def verify_paths(self):
        """Verify that the paths in the configuration exist, prompt for input if they don't

        Shows file dialogs, so it must not run on the event loop, and never
        before the server has answered the client's initialize request: a
        dialog nobody sees would hold the startup until the client gives up.
        Messages go to the log only; under the stdio transport stdout is the
        protocol channel.
        """

        # Initialize variables
        root = None
        paths_verified = True

        # Check Altium executable
        if not self.discover_altium():
            root = self._dialog_root()
            logger.info("Altium executable not found in the registry, among running "
                        "processes or under C:\\Program Files\\Altium. Prompting user for selection...")

            self.altium_exe_path = filedialog.askopenfilename(
                parent=root,
                title="Select Altium Executable (X2.EXE)",
                filetypes=[("Executable files", "*.exe")],  # Only allow .exe files
                initialdir="C:/Program Files/Altium"
            )

            if not self.altium_exe_path:
                logger.error("No Altium executable selected. Some functionality may not work.")
                paths_verified = False

        # Check script path
        if not os.path.exists(self.script_path):
            paths_verified = False

            if root is None:
                root = self._dialog_root()

            logger.info(f"Script file not found at {self.script_path}. Prompting user for selection...")

            selected_path = filedialog.askopenfilename(
                parent=root,
                title="Select Altium Project File",
                filetypes=[("Altium Project files", "*.PrjScr")],  # Changed to PrjScr for script project
                initialdir=str(MCP_DIR)
            )

            if selected_path:
                self.script_path = selected_path
            else:
                logger.error("No script file selected. Some functionality may not work.")
                paths_verified = False
        
        # Clean up tkinter root if created
        if root is not None:
            root.destroy()
        
        # Save the updated configuration
        self.save_config()

        return paths_verified

    @staticmethod
    def _dialog_root():
        # A hidden, topmost owner window, so the file dialog opens in front of
        # the client instead of behind it where nobody notices it
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        return root


# Two Altium resources run out over a long session, and at either limit
# Altium fails and then crashes, losing unsaved work:
# - USER objects (windows, menus), capped per process at 10,000 by default.
#   Running a script PROJECT leaked about 105 per call (hidden copies of the
#   forms of the user's menu scripts); the bridge now runs a script file,
#   but the user's own menu scripts still leak.
# - Memory: Altium's script engine leaks a little on every property read of
#   a board object, about 25 MB per silkscreen export on a 40k-object board
#   and 50 MB per full silkscreen check, and never gives it back.
# Calls stop while there is still room to save.
USER_OBJECT_RESERVE = 1000
MEMORY_SHARE_LIMIT = 0.5        # of physical RAM

def altium_resources() -> Optional[dict]:
    """USER objects, their quota, private memory and the machine's RAM (MB)
    for the running Altium, or None when it is not running."""
    import ctypes
    from ctypes import wintypes

    class MemCounters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                    ("PrivateUsage", ctypes.c_size_t)]

    class MemStatus(ctypes.Structure):
        _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows") as key:
            quota = int(winreg.QueryValueEx(key, "USERProcessHandleQuota")[0])
    except OSError:
        quota = 10000
    kernel32, user32, psapi = ctypes.windll.kernel32, ctypes.windll.user32, ctypes.windll.psapi
    kernel32.OpenProcess.restype = wintypes.HANDLE
    status = MemStatus()
    status.dwLength = ctypes.sizeof(MemStatus)
    kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    found = None
    for pid in hidden_desktop.altium_pids():
        handle = kernel32.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            continue
        try:
            name = ctypes.create_unicode_buffer(1024)
            size = wintypes.DWORD(1024)
            if (kernel32.QueryFullProcessImageNameW(handle, 0, name, ctypes.byref(size))
                    and os.path.basename(name.value).upper() == "X2.EXE"):
                counters = MemCounters()
                counters.cb = ctypes.sizeof(MemCounters)
                psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb)
                # Launcher instances are short-lived; the main one is the biggest
                here = {"user_objects": user32.GetGuiResources(handle, 1),     # GR_USEROBJECTS
                        "private_mb": counters.PrivateUsage / 2 ** 20}
                if found is None or here["private_mb"] > found["private_mb"]:
                    found = here
        finally:
            kernel32.CloseHandle(handle)
    if found is not None:
        found.update(quota=quota, ram_mb=status.ullTotalPhys / 2 ** 20)
    return found

def altium_limit_problem(command: Optional[str] = None) -> Optional[str]:
    """Why calling into Altium now would risk a crash, or None. command is the
    bridge command to be run: list_open_documents, a small read, runs over
    the memory limit, so what is unsaved can be seen before the restart (A81).
    Nothing runs over the handle limit."""
    r = altium_resources()
    if r is None:
        return None
    if r["user_objects"] > r["quota"] - USER_OBJECT_RESERVE:
        return (f"Altium is using {r['user_objects']} of its {r['quota']} window handles and will fail, "
                "then crash, near the limit. Ask the user to save their work in Altium and restart it.")
    if command != "list_open_documents" and r["private_mb"] > MEMORY_SHARE_LIMIT * r["ram_mb"]:
        return (f"Altium is using {r['private_mb'] / 1024:.1f} GB of memory ({r['ram_mb'] / 1024:.0f} GB in the "
                "machine); its script engine leaks memory on every call and it will run out. Ask the user "
                "to save their work in Altium and restart it; list_open_documents still runs and says "
                "which documents are unsaved.")
    return None

class AltiumBridge:
    # Seconds given to Altium to act on a Stop before the locks are released
    STOP_SETTLE = 2
    # Seconds a command its watcher gave up on is given to end by itself,
    # the watcher still answering what it raises, before it is stopped
    ABORT_GRACE = 3

    def __init__(self):
        # Ensure the MCP directory exists
        MCP_DIR.mkdir(exist_ok=True)

        # Load configuration. Finding Altium needs nobody, so it happens now;
        # asking for a path waits for the first command (see ensure_paths)
        self.config = AltiumConfig()
        self.config.discover_altium()
        self._asked_for_paths = False

        # Commands share a single request.json/response.json pair, so
        # concurrent tool calls must be serialized or they clobber each other:
        # within this server by the asyncio lock, and against other servers
        # using the same exchange folder by the file lock
        self._command_lock = asyncio.Lock()
        self._exchange_lock = ExchangeLock(EXCHANGE_DIR / "bridge.lock")
        # Held for a whole get_screenshot, which is several commands with
        # waits between them (capture_alone); taken before the command lock
        self._capture_lock = asyncio.Lock()
        self._capture: Optional[asyncio.Task] = None
        # The command a call left waiting on an Altium message with choices
        # (A24), for answer_altium_message to read its reply (A29): command,
        # request_id, mutating, hwnd of the message it waits on (None once
        # that is not known), finish (execute_command's) and answered, the
        # (message, caption) pairs answered for it since. For a script of
        # run_altium_script (A32) run is its _ScriptRun, and no request_id.
        # Dropped once another command has started in Altium, not before
        # (A169); reply is its reply, once a next request had to clear it
        # from the response file
        self._waiting: Optional[Dict[str, Any]] = None
        # The request_id of the last request written
        self._request_id: Optional[str] = None
        # execute_command's finish, for the one command running (under the
        # command lock)
        self._finish = None
        # The resident bridge (A30), and how many times starting it failed in
        # a row in this server's run (after two, calls launch the script)
        self.resident = resident.Resident(RESIDENT_ROOT)
        self._resident_failures = 0
        # How the last call reached Altium, for get_server_status
        self.last_route: Optional[Dict[str, Any]] = None
        # Set for one command (under the command lock): let Altium keep the
        # foreground it takes for it, for a capture that needs Altium in front
        self._leave_altium_in_front = False

    async def ensure_paths(self, need_script: bool = True) -> Optional[str]:
        """None when Altium (and the bridge script project) can be found,
        else what is missing and where to set it.

        The file dialogs of verify_paths are shown at most once per server
        run, in a worker thread so the event loop keeps answering the
        client; after that a missing path is reported straight away.
        """
        def missing():
            if not self.config.discover_altium():
                return "altium_exe_path"
            if need_script and not os.path.exists(self.config.script_path):
                return "script_path"
            return None

        # A dialog on a hidden desktop would wait for an answer nobody can give
        if missing() and not self._asked_for_paths and not hidden_desktop.is_hidden():
            self._asked_for_paths = True
            await asyncio.to_thread(self.config.verify_paths)
        what = missing()
        if what == "altium_exe_path":
            return (f"Altium Designer was not found (looked in the registry, at running "
                    f"processes and under C:\\Program Files\\Altium). Set \"altium_exe_path\" "
                    f"in {CONFIG_FILE} to the full path of X2.EXE, then retry. The folder "
                    f"holding config.json can be changed with the ALTIUM_MCP_HOME "
                    f"environment variable.")
        if what == "script_path":
            return (f"The bridge script project was not found at {self.config.script_path}. "
                    f"Reinstall the extension, or set \"script_path\" in {CONFIG_FILE} to "
                    f"Altium_API.PrjScr, then retry.")
        return None

    async def capture_alone(self, capture: Callable[[], Awaitable[Any]]) -> Any:
        """Run capture(), from its switch of the document in front to the
        bringing back of the earlier one, with no other capture beside it
        (A175). A call cancelled meanwhile leaves it to end by itself, so the
        document still comes back before the next one starts."""
        await self._capture_lock.acquire()
        run = self._capture = asyncio.create_task(capture())

        def over(_):
            self._capture = None
            self._capture_lock.release()
        run.add_done_callback(over)
        return await asyncio.shield(run)

    async def capture_over(self):
        """Wait for a capture that is running, but for the capture's own
        commands. Not held for the command that follows: a capture that
        switches nothing still runs beside it (of a dialog it shows)."""
        if asyncio.current_task() is not self._capture:
            async with self._capture_lock:
                pass

    async def execute_command(self, command: str, params: Dict[str, Any], timeout: float = RESPONSE_TIMEOUT,
                              handled=None,
                              watcher: Optional[Callable[[asyncio.Event], Awaitable[None]]] = None,
                              leave_altium_in_front: bool = False,
                              finish: Optional[Callable[[dict, list], Awaitable[dict]]] = None) -> Dict[str, Any]:
        """Execute a command in Altium via the bridge script.

        handled(message) is True for an Altium message the calling tool
        answers itself (altium_messages.Message); any other message met while
        the command runs ends the call (altium_messages).

        watcher, if given, runs beside the command while it holds the locks
        (to answer dialogs the command raises, say), from the moment the
        bridge script has picked the request up: a box Altium shows before
        then (a refused launch, the recovery of a stuck script) is not the
        command's. When it sets the event it is passed, the command is given
        up: the watcher still running, its script is given ABORT_GRACE
        seconds to end, else stopped in Altium before the locks are released,
        so the Stop cannot reach the next command's script; the response
        has "aborted": true.

        finish(reply, answered), if given, is what the tool does with a reply
        that comes only after the call ended waiting on a message: it makes
        the tool's result of it for answer_altium_message (A139). answered
        lists the messages answered in between, each (message, caption).

        Altium takes the foreground for every command; it is given back to
        whoever had it (foreground.py) unless leave_altium_in_front.
        """
        await self.capture_over()
        async with self._command_lock:
            problem = await self.ensure_paths()
            if problem:
                return {"success": False, "error": problem}
            if not await self._exchange_lock.acquire(LOCK_TIMEOUT):
                return {"success": False,
                        "error": f"Not run: another Altium MCP server (another Claude session) "
                                 f"has had a command running in Altium for over {LOCK_TIMEOUT} s. "
                                 f"Retry when it has finished."}
            try:
                # A launch sent to a hung Altium only queues up behind whatever
                # holds its UI thread; say so now instead of after the start
                # timeout. Checked with the exchange lock held: while waiting
                # for it, Altium is busy with another server's command, which
                # is no reason to give up.
                if await asyncio.to_thread(sandbox.altium_hung):
                    return {"success": False, "error": ALTIUM_HUNG_ERROR}
                refused = await self.not_run_behind_messages(command, handled)
                if refused:
                    return refused
                # Altium activates itself on every script launch: keep the
                # foreground, and with it the keyboard, where the user has it,
                # unless a capture wants Altium in front
                self._leave_altium_in_front = leave_altium_in_front
                self._finish = finish
                with (contextlib.nullcontext() if leave_altium_in_front
                      else foreground.ForegroundGuard(_bring_to_front)):
                    if watcher is None:
                        response = await self._execute_command_locked(command, params, timeout, handled)
                    else:
                        response = await self._execute_watched(command, params, timeout, watcher, handled)
            finally:
                self._leave_altium_in_front = False
                self._finish = None
                self._exchange_lock.release()
        return _lift_failed_result(response)

    @staticmethod
    async def not_run_behind_messages(command: str, handled=None) -> Optional[dict]:
        """None when no message is open in Altium, else why command is not
        run. An open message holds Altium: a launch now would only queue
        behind it until the start timeout, or be refused with a "busy" box
        over it. Ones with a lone OK or Close are closed here (A33); one with
        choices is left for the caller to answer. Needs no lock."""
        if not await asyncio.to_thread(altium_messages.find, handled):
            return None
        with foreground.ForegroundGuard(_bring_to_front):
            closed, left = await asyncio.to_thread(altium_messages.close_lone, handled, _message_picture)
        if not closed and not left:
            return None  # it went by itself
        for m in closed:
            logger.warning(f"Closed an Altium message open before '{command}': {m.describe()}")
        return altium_messages.not_run(command, closed, left)

    def keep_waiting(self, run: "_ScriptRun", m: altium_messages.Message):
        """Keep a run_altium_script run whose script waits on m (A32)."""
        self._waiting = {"command": "run_altium_script", "run": run, "mutating": False,
                         "hwnd": m.hwnd, "answered": []}

    def waiting_run(self) -> Optional["_ScriptRun"]:
        return self._waiting.get("run") if self._waiting is not None else None

    def drop_waiting_run(self):
        """A new script runs: the result of an earlier one is not read any more."""
        if self.waiting_run() is not None:
            self._waiting = None

    def kept_unfinished(self, but: "_ScriptRun") -> bool:
        """Whether a call left waiting on a message, other than the run but,
        has neither replied nor stopped, as far as was seen: it may still
        hold Altium, and a box that comes up may be its own."""
        w = self._waiting
        if w is None or w.get("run") is but:
            return False
        return not w["run"].over if w.get("run") is not None else self._waiting_reply() is None

    def _waiting_reply(self) -> Optional[dict]:
        """The reply of the command left waiting on a message, once it is in;
        {} for a script that is over, whose result _finished reads."""
        w = self._waiting
        if w is None:
            return None
        if w.get("run") is not None:
            return {} if w["run"].ended(w["hwnd"]) else None
        if w.get("reply") is not None:
            return w["reply"]
        try:
            text = read_altium_text(RESPONSE_FILE)
        except OSError:
            return None
        return altium_messages.reply_for(text, w["request_id"])

    @staticmethod
    async def _finished(waited: Dict[str, Any], reply: dict) -> dict:
        """The reply of the command that waited, as its tool gives it. Runs
        with no lock held: the tool may call Altium again."""
        if waited.get("run") is not None:
            with foreground.ForegroundGuard(_bring_to_front):
                return await waited["run"].result()
        if waited["finish"] is None:
            return reply
        return await waited["finish"](_lift_failed_result(reply), waited["answered"])

    async def answer_message(self, button: str = "", title: str = "",
                             wait: float = RESPONSE_TIMEOUT) -> Dict[str, Any]:
        """answer_altium_message (A29): with no button, Altium's open messages;
        with one, that button pressed on the message and what the command
        that waited on it then answered.

        Locks: the script waiting on a message holds Altium only (its UI
        thread and script engine), neither lock, as the call that launched
        it ended and let both go; so nothing here waits on that script.
        Listing takes no lock. Pressing takes this server's command lock and
        the exchange lock, each with a short bounded wait, so that no call
        writes a new request (which drops the reply) before the reply is
        read; a lock still held means a command is running in Altium, and
        nothing is pressed.
        """
        if not button:
            found = await asyncio.to_thread(altium_messages.find)
            out: Dict[str, Any] = {"success": True, "messages": []}
            w = self._waiting
            reply = self._waiting_reply()
            if reply is not None and w.get("run") is not None:
                # Its error box is part of the reply, which answers it
                found = [m for m in found if not _script_error(m)]
            for m in found:
                m.picture = await asyncio.to_thread(_message_picture, m)
                d = m.as_dict()
                if w is not None and w["hwnd"] == m.hwnd:
                    d["command_waiting"] = w["command"]
                out["messages"].append(d)
            if reply is not None:
                self._waiting = None
                out["reply"], out["command"] = await self._finished(w, reply), w["command"]
                out["note"] = (f"'{w['command']}', which had waited on a message, has replied "
                               f"(reply).")
            elif not found:
                out["note"] = "No Altium message is open."
                if w is not None:
                    out["note"] += (f" '{w['command']}', which waited on one, has given no reply yet: it is "
                                    f"still running, or it stopped without one. List again to read its "
                                    f"reply, until another call runs in Altium.")
            return out

        try:
            await asyncio.wait_for(self._command_lock.acquire(), ANSWER_LOCK_WAIT)
        except asyncio.TimeoutError:
            return {"success": False,
                    "error": f"Not pressed: a call of this server has had a command running in "
                             f"Altium for over {ANSWER_LOCK_WAIT} s. Retry when it has ended."}
        try:
            if not await self._exchange_lock.acquire(ANSWER_LOCK_WAIT):
                return {"success": False,
                        "error": f"Not pressed: another Altium MCP server (another Claude session) "
                                 f"has had a command running in Altium for over {ANSWER_LOCK_WAIT} "
                                 f"s, and the message may be its own. Retry when it has ended, or "
                                 f"answer it in Altium."}
            try:
                failed, m, caption, w, reply, next_message, waited = await self._answer_locked(button, title, wait)
            finally:
                self._exchange_lock.release()
        finally:
            self._command_lock.release()
        if failed is not None:
            return failed
        if w is None:
            return altium_messages.after_answer(m, caption, None, None, None, 0, False)
        if reply is not None:
            reply = await self._finished(w, reply)
        return altium_messages.after_answer(m, caption, w["command"], reply, next_message,
                                            waited, w["mutating"])

    async def _answer_locked(self, button: str, title: str, wait: float) -> tuple:
        """(why it failed, or None; the message; the caption pressed; the
        command that waited on it, or None; its reply; the next message; how
        long the reply was waited for)."""
        def failed(result: dict) -> tuple:
            return result, None, None, None, None, None, 0

        found = await asyncio.to_thread(altium_messages.find)
        m, why = altium_messages.pick(found, title)
        if m is None:
            for f in found:
                f.picture = await asyncio.to_thread(_message_picture, f)
            if not found and self._waiting is not None:
                why += (f" '{self._waiting['command']}' had waited on one: call with no button to read "
                        f"its reply.")
            return failed({"success": False, "error": why, "altium_messages": [f.as_dict() for f in found]})
        m.picture = await asyncio.to_thread(_message_picture, m)  # the record of what was answered
        caption = altium_messages.matching_button(m, button)
        if caption is None:
            return failed(altium_messages.no_such_button(m, button))
        w = self._waiting
        # The command waits on this message, or on one that is gone (answered
        # in Altium) and this may be its next; not once its reply is in
        waits = (w is not None and self._waiting_reply() is None and
                 (w["hwnd"] in (None, m.hwnd) or not altium_messages._is_window(w["hwnd"])))
        run = self.waiting_run()
        if run is not None and not run.over and run.ended(w["hwnd"]) and _script_error(m):
            run.note_error(_script_error(m))  # the box that stopped the waiting script
            waits = True
        logger.warning(f"Pressing '{caption}' on an Altium message, as the caller asked: {m.describe()}")
        with foreground.ForegroundGuard(_bring_to_front):
            if not await asyncio.to_thread(altium_messages.press, m, caption):
                return failed({"success": False,
                               "error": f"'{caption.replace('&', '')}' was pressed on '{m.title}', but "
                                        f"the message is still open after 2 s: {m.describe()}. Answer "
                                        f"it in Altium.",
                               "altium_messages": [m.as_dict()]})
            if not waits:
                return None, m, caption, None, None, None, 0
            w["answered"].append((m, caption))
            if run is not None:
                next_message, waited = await run.wait(wait, progress=True), wait
                reply = {} if run.over else None
            else:
                reply, next_message, waited = await self._wait_after_answer(m.hwnd, wait)
        if reply is not None:
            self._waiting = None
        else:
            w["hwnd"] = next_message.hwnd if next_message is not None else None
        return None, m, caption, w, reply, next_message, waited

    async def _wait_after_answer(self, answered: int, wait: float):
        """(reply, None, s) once the waiting command's reply is in; (None,
        message, s) when it meets another message; (None, None, s) after
        wait seconds without progress."""
        start = last_progress = time.monotonic()
        progress_mark = None
        watch = altium_messages.Watch()
        while True:
            reply = self._waiting_reply()
            now = time.monotonic()
            if reply is not None:
                return reply, None, now - start
            try:
                mark = PROGRESS_FILE.stat().st_mtime
            except OSError:
                mark = None
            if mark != progress_mark:
                progress_mark, last_progress = mark, now
            for m in watch.due(await asyncio.to_thread(altium_messages.find), now):
                if m.hwnd != answered:
                    m.picture = await asyncio.to_thread(_message_picture, m)
                    return None, m, now - start
            if now - last_progress > wait or now - start > max(RESPONSE_TIMEOUT_MAX, wait):
                return None, None, now - last_progress
            await asyncio.sleep(0.25)

    async def _execute_watched(self, command: str, params: Dict[str, Any], timeout: float,
                               watcher: Callable[[asyncio.Event], Awaitable[None]],
                               handled=None) -> Dict[str, Any]:
        """_execute_command_locked with watcher beside it once the request is
        picked up; called with the locks held."""
        abort, started = asyncio.Event(), asyncio.Event()

        async def watch_once_started():
            await started.wait()
            await watcher(abort)

        run = asyncio.create_task(self._execute_command_locked(command, params, timeout, picked_up=started,
                                                                  **({"handled": handled} if handled else {})))
        watch = asyncio.create_task(watch_once_started())
        aborted = asyncio.create_task(abort.wait())
        try:
            await asyncio.wait({run, aborted}, return_when=asyncio.FIRST_COMPLETED)
            if run.done() and not abort.is_set():
                return run.result()
            # Given up on. The watcher goes on answering: a script error box
            # cancelled ends only the expression being evaluated, and the
            # script goes on to the next, whose box nobody would answer (A126).
            # The script is given ABORT_GRACE to end; one that does not is
            # stopped while this server still holds the locks, and Altium
            # given time to act on the Stop before the next command is launched
            await asyncio.wait({run}, timeout=self.ABORT_GRACE)
            if not run.done():
                run.cancel()
                try:
                    await run
                except (asyncio.CancelledError, Exception):
                    pass
                await self.stop_script_debugger()
                await asyncio.sleep(self.STOP_SETTLE)
            return {"success": False, "aborted": True, "error": f"'{command}' was stopped in Altium"}
        finally:
            for task in (watch, aborted):
                task.cancel()
            if not run.done():
                run.cancel()  # this call itself was cancelled

    @staticmethod
    def _altium_running() -> bool:
        # Read in-process: starting tasklist took about 110 ms on every
        # command and held up the event loop while it ran
        try:
            return bool(hidden_desktop.altium_pids())
        except Exception:
            return True  # unknown: assume running and use the normal timeouts

    async def stop_script_debugger(self):
        """Stop a script of ours paused in Altium's debugger.

        A runtime error leaves a script paused in the debugger, after which
        Altium refuses every new RunScript until it is stopped. Each refused
        launch leaves a modal "Another script executing now" error open, and
        while it is open Altium turns the Stop request away as well ("another
        instance ... is busy"), so Altium's message boxes are closed first.
        Harmless when nothing is paused.
        """
        _dismiss_altium_dialogs(message_boxes_only=True)
        await asyncio.sleep(1)
        logger.warning("Sending -REditScript:Stop to Altium to unblock the script executor")
        try:
            _guard_foreground()
            subprocess.Popen(f'"{self.config.altium_exe_path}" -REditScript:Stop', shell=True)
        except Exception as e:
            logger.error(f"Could not send -REditScript:Stop: {e}")

    def _route(self, altium_running: bool):
        """(mode, why) for this call, resident.decide's; with the resident's
        project prepared and, to start ours, the residents of other builds
        told to close. Blocking (window reads, file writes): run in a thread."""
        if not self.config.resident_bridge:
            return "launch", "the resident bridge is off in config.json"
        try:
            self.resident.prepare(self._resolve_msix_path(self.config.script_path))
        except (OSError, ValueError) as e:
            logger.warning(f"Could not prepare the resident bridge's project: {e}")
            return "launch", f"the resident project could not be prepared ({e})"
        # A take file left by a call that ended badly would have the resident
        # serve a request meant for a launch
        self.resident.reclaim()
        found = resident.windows()
        self._hide_residents(found)
        mode, why = resident.decide(found, self.resident.tag, time.time(), enabled=True,
                                    altium_running=altium_running,
                                    message_open=bool(altium_messages.find()),
                                    start_failures=self._resident_failures)
        if mode == "start":
            self.resident.clear()
            told = self.resident.stop_others(found)
            if told:
                logger.info(f"Told the resident bridge of other builds to close: {', '.join(told)}")
        return mode, why

    def _hide_residents(self, found=None):
        """This build's resident forms off the taskbar (resident.hide_from_taskbar)."""
        if hidden_desktop.is_hidden():
            return  # there is no taskbar there
        try:
            for w in resident.windows() if found is None else found:
                if w.tag == self.resident.tag and not resident.hide_from_taskbar(w.hwnd):
                    logger.warning("Could not take the resident bridge off the taskbar")
        except Exception as e:
            logger.warning(f"Could not take the resident bridge off the taskbar: {e}")

    async def _wait_taken(self, timeout: float) -> bool:
        """True once the resident claimed the request (deleted its take
        file); False when it did not within timeout, the take file then
        removed so that it never does."""
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if self.resident.taken():
                return True
            await asyncio.sleep(0.01)
        return not self.resident.reclaim()

    async def _hand_over(self, command: str, cold_start: bool) -> Optional[bool]:
        """Hand the request just written to Altium: to the resident bridge
        of this build when it is alive, else by starting it, else (and when
        either did not take the request) by a script launch, as before A30.
        True once the request was taken, False when it was not within the
        start timeout, None when the script could not be launched at all."""
        t0 = time.monotonic()
        mode, why = await asyncio.to_thread(self._route, not cold_start)
        route = {"command": command, "mode": mode, "why": why}
        if mode in ("resident", "start"):
            try:
                self.resident.write_take()
            except OSError as e:
                mode, why = "launch", f"the take file could not be written ({e})"
                route.update(mode=mode, why=why)
        if mode == "resident":
            if await self._wait_taken(RESIDENT_TAKE_TIMEOUT):
                route["taken_s"] = round(time.monotonic() - t0, 3)
                self.last_route = route
                logger.info(f"Request taken by the resident bridge ({self.resident.tag}) "
                            f"in {route['taken_s']} s")
                return True
            route["fallback"] = f"not taken within {RESIDENT_TAKE_TIMEOUT} s"
            logger.warning(f"The resident bridge did not take the request within "
                           f"{RESIDENT_TAKE_TIMEOUT} s; launching the bridge script")
        elif mode == "start":
            logger.info(f"Starting the resident bridge ({self.resident.tag})")
            try:
                subprocess.Popen(self.resident.start_command(self.config.altium_exe_path), shell=True)
                taken = await self._wait_taken(START_TIMEOUT)
            except Exception as e:
                logger.error(f"Could not start the resident bridge: {e}")
                taken = False
            if taken:
                await asyncio.to_thread(self._hide_residents)
                self._resident_failures = 0
                route["taken_s"] = round(time.monotonic() - t0, 3)
                self.last_route = route
                logger.info(f"Resident bridge started, request taken in {route['taken_s']} s")
                return True
            self._resident_failures += 1
            route["fallback"] = f"the resident did not start within {START_TIMEOUT} s"
            logger.warning(f"The resident bridge did not start (failure {self._resident_failures}); "
                           f"launching the bridge script")
            # A refused start leaves an OK-only box that would hold the launch
            _dismiss_altium_dialogs(message_boxes_only=True)
        else:
            logger.info(f"Launching the bridge script: {why}")
        self.last_route = route
        if not await self.run_altium_script():
            return None
        started = await self._wait_for_start(START_TIMEOUT_COLD if cold_start else START_TIMEOUT)
        route["taken_s"] = round(time.monotonic() - t0, 3) if started else None
        return started

    def _request_taken(self) -> bool:
        """The bridge script deletes request.json as soon as it has read it.
        A reply counts too, but not one to an earlier request: a command left
        waiting on a message may give its own while this one waits (A169)."""
        if not REQUEST_FILE.exists():
            return True
        try:
            reply = json.loads(read_altium_text(RESPONSE_FILE), strict=False)
        except (OSError, ValueError):
            return False
        return isinstance(reply, dict) and reply.get("request_id") in (None, self._request_id)

    async def _wait_for_start(self, timeout: float) -> bool:
        start = time.time()
        while time.time() - start < timeout:
            if self._request_taken():
                return True
            await asyncio.sleep(0.25)
        return self._request_taken()

    @staticmethod
    def _withdraw_request() -> bool:
        """Take back a request Altium has not taken: True once request.json
        was deleted here, so a launch Altium runs later finds nothing to do;
        False when the script has it (gone already, or held open)."""
        for _ in range(5):
            try:
                REQUEST_FILE.unlink()
                return True
            except FileNotFoundError:
                return False
            except OSError:
                time.sleep(0.05)
        return False

    @staticmethod
    async def _read_response_text() -> str:
        """Read response.json, retrying while Altium may still be writing it."""
        text = ""
        for _ in range(12):
            try:
                text = read_altium_text(RESPONSE_FILE)
                json.loads(text, strict=False)
                return text
            except (OSError, json.JSONDecodeError):
                await asyncio.sleep(0.25)
        return text

    async def _execute_command_locked(self, command: str, params: Dict[str, Any], timeout: float = RESPONSE_TIMEOUT,
                                      handled=None, picked_up: Optional[asyncio.Event] = None) -> Dict[str, Any]:
        """Run one command with the locks held. picked_up, if given, is set
        once the bridge script has picked the request up."""
        written = started = False
        try:
            problem = altium_limit_problem(command)
            if problem:
                return {"success": False, "error": f"Not running '{command}': {problem}"}

            # The reply of a command left waiting on a message is read before
            # it is cleared as a leftover: this command may never start (A169)
            kept = self._waiting
            if kept is not None and kept.get("run") is None and RESPONSE_FILE.exists():
                await self._read_response_text()  # it may still be being written
                kept["reply"] = self._waiting_reply()

            # Holding the exchange lock, any reply or progress mark still
            # here is left over from a command that timed out. A late writer
            # may still hold it open; the request_id check below covers that.
            for leftover in (RESPONSE_FILE, PROGRESS_FILE):
                try:
                    leftover.unlink()
                except OSError:
                    pass

            # The script echoes request_id so a late reply to an earlier,
            # timed-out command is never mistaken for this command's result
            request_id = self._request_id = uuid.uuid4().hex[:12]
            with open(REQUEST_FILE, "w") as f:
                json.dump({
                    "command": command,
                    "request_id": request_id,
                    **params  # Include parameters directly in the main JSON object
                }, f, indent=2)
            written = True

            logger.info(f"Wrote request file for command: {command} (request_id={request_id})")

            cold_start = not self._altium_running()
            if cold_start:
                logger.info("Altium is not running - launching it, allowing time for startup")

            started = await self._hand_over(command, cold_start)
            if started is None and self._withdraw_request():
                return {"success": False, "error": "Failed to run Altium script"}

            # A running Altium picks the request up within seconds. If it does
            # not and a script of ours is stuck in the debugger, stop it and
            # launch once more. The script consumes request.json, so a queued
            # first launch cannot run it twice. Any other script is left alone:
            # it may be one the user is running or debugging.
            recovered = False
            if started is False and STUCK_MARKER.exists():
                logger.warning(f"Altium did not pick up the request within {START_TIMEOUT}s "
                               f"and a script of ours is stuck - attempting recovery")
                await self.stop_script_debugger()
                await asyncio.sleep(2)
                recovered = True
                if REQUEST_FILE.exists():
                    await self.run_altium_script()
                started = await self._wait_for_start(START_TIMEOUT)

            # One that cannot be taken back was taken in this very moment: it runs
            if not started and self._withdraw_request():
                # Each refused launch left an OK-only "Another script executing
                # now" box in Altium: do not leave it in front of the user
                _dismiss_altium_dialogs(message_boxes_only=True)
                logger.error("Altium never started the bridge script")
                # Tools pass on only "error", so the explanation goes in it
                why = ("A script of ours was stuck in Altium's debugger and stopping it did "
                       "not free Altium." if recovered else
                       "Altium is not accepting script runs: a dialog may be open, Altium may "
                       "be busy or still starting up, or a script of the user's own may be "
                       "running or paused in its debugger. Nothing was stopped.")
                return {"success": False,
                        "error": f"Altium did not start the command (not executed). {why} Check "
                                 f"the Altium window for an open dialog or a running or paused "
                                 f"script, then retry."}
            started = True
            # Only now is a call left waiting on a message dropped (A169)
            self._waiting = None
            _clear_script_stuck()
            if picked_up is not None:
                picked_up.set()

            logger.info("Bridge script started, waiting for response file...")
            # Wait as long as the command keeps reporting progress, up to
            # RESPONSE_TIMEOUT_MAX: a large batch is not stopped mid-way
            start_time = last_progress = time.monotonic()
            progress_mark = None
            response_text = None
            ignored_reply = None
            # Altium's messages that no step of the tool expects (A24)
            watch = altium_messages.Watch()
            pressed, left = [], None
            mutating = _is_mutating(command, params)
            while response_text is None:
                try:
                    reply_mark = RESPONSE_FILE.stat().st_mtime
                except OSError:
                    reply_mark = None
                if reply_mark is not None and reply_mark != ignored_reply:
                    response_text = await self._read_response_text()
                    try:
                        rid = json.loads(response_text, strict=False).get("request_id")
                    except (json.JSONDecodeError, AttributeError):
                        rid = None
                    if rid is None or rid == request_id:
                        break
                    # Someone else's reply: a late one, or that of a server
                    # still without the exchange lock. Leave it for its owner;
                    # ours overwrites it when it comes.
                    logger.warning(f"Ignoring a reply for request_id={rid}")
                    response_text, ignored_reply = None, reply_mark
                now = time.monotonic()
                try:
                    mark = PROGRESS_FILE.stat().st_mtime
                except OSError:
                    mark = None
                if mark != progress_mark:
                    progress_mark, last_progress = mark, now
                for m in watch.due(await asyncio.to_thread(altium_messages.find, handled), now):
                    m.picture = await asyncio.to_thread(_message_picture, m)
                    if m.safe_to_press and len(pressed) < altium_messages.MAX_PRESSES:
                        logger.warning(f"Pressing the only button of an Altium message: {m.describe()}")
                        pressed.append(m)
                        await asyncio.to_thread(altium_messages.press, m)
                        last_progress = time.monotonic()  # the script goes on now
                    else:
                        logger.warning(f"Leaving an Altium message open: {m.describe()}")
                        left = m
                        break
                if left is not None:
                    break
                if now - last_progress > timeout or now - start_time > max(RESPONSE_TIMEOUT_MAX, timeout):
                    break
                # Most replies come within a second, through the resident
                # bridge in about 0.1 s: look often until then
                await asyncio.sleep(0.02 if now - start_time < 2 else 0.25)

            if left is not None:
                # The script waits on the message, not in the debugger: it
                # goes on once it is answered, and its late reply is told
                # apart by its request_id (answer_altium_message reads it)
                self._waiting = {"command": command, "request_id": request_id,
                                 "mutating": mutating, "hwnd": left.hwnd,
                                 "finish": self._finish, "answered": []}
                return altium_messages.failure(command, pressed, left, None, mutating)

            if response_text is None:
                logger.error("Timeout waiting for response from Altium")
                # The script started but never finished: it is most likely
                # paused in the debugger now. Unblock it for the next command.
                _mark_script_stuck(f"bridge command {command}")
                await self.stop_script_debugger()
                # A command that changes the design may have done some or all
                # of its work; a plain retry would then do it twice
                outcome = (f" '{command}' changes the design and may have done some or all of "
                           f"its work, so its outcome is unknown: check the design before "
                           f"running it again." if _is_mutating(command, params) else "")
                out = {"success": False,
                       "error": f"No response from Altium after "
                                f"{int(time.monotonic() - start_time)} s, the last "
                                f"{timeout:g} s without progress: command '{command}' "
                                f"started but did not finish. It probably hit a runtime error "
                                f"and paused in Altium's debugger (now stopped, so the next "
                                f"command can run), or it is still working on a very large "
                                f"design.{outcome}"}
                if pressed:
                    msg = altium_messages.failure(command, pressed, None, None, False)
                    out["error"] += " Before that: " + msg["error"]
                    out["altium_messages"] = msg["altium_messages"]
                return out

            if recovered:
                logger.info("Command succeeded after automatic executor recovery")

            # Log the raw response for debugging
            logger.info(f"Raw response (first 200 chars): {response_text[:200]}")

            # Parse the JSON response. strict=False accepts control characters
            # inside strings: JSONEscapeString escapes only CR, LF and TAB, and
            # Altium text (descriptions, parameters) can hold others.
            try:
                response = json.loads(response_text, strict=False)
                logger.info(f"Successfully parsed JSON response")
                if pressed:
                    return altium_messages.failure(command, pressed, None, response, mutating)
                return response
            except json.JSONDecodeError as e:
                logger.error(f"Error parsing JSON response: {e}")
                logger.error(f"Error at position {e.pos}, line {e.lineno}, column {e.colno}")
                logger.error(f"Character at error position: '{response_text[e.pos:e.pos+10]}...'")
                return {
                    "success": False, 
                    "error": f"Invalid JSON response: {e}",
                    "raw_response": response_text[:500]  # Include part of the raw response for diagnosis
                }
        
        except (Exception, asyncio.CancelledError) as e:
            # A request nobody waits for any more is not to run later
            if written and not started and not self._withdraw_request():
                self._waiting = None  # taken: it runs, and writes over the reply
            if isinstance(e, asyncio.CancelledError):
                raise
            logger.error(f"Error executing command: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def _resolve_msix_path(virtual_path: str) -> str:
        """Resolve an MSIX-virtualized path to the real filesystem path.

        When Claude Desktop is installed via MSIX (the standard .exe installer
        on modern Windows), file paths are virtualized under AppData\\Roaming\\
        but the real files live at AppData\\Local\\Packages\\Claude_*\\
        LocalCache\\Roaming\\. Child processes of the MSIX app (like Python)
        can see the virtualized paths, but external apps (like Altium) cannot.
        This resolves the path so external processes can find the files.
        """
        appdata = os.environ.get('APPDATA', '')
        if not appdata or not virtual_path.startswith(appdata):
            return virtual_path

        localappdata = os.environ.get('LOCALAPPDATA', '')
        packages_dir = os.path.join(localappdata, 'Packages')
        if not os.path.isdir(packages_dir):
            return virtual_path

        try:
            for item in os.listdir(packages_dir):
                if item.startswith('Claude_'):
                    relative = os.path.relpath(virtual_path, appdata)
                    real_path = os.path.join(packages_dir, item, 'LocalCache', 'Roaming', relative)
                    if os.path.exists(real_path):
                        logger.info(f"Resolved MSIX path: {virtual_path} -> {real_path}")
                        return real_path
        except Exception as e:
            logger.warning(f"Error resolving MSIX path: {e}")

        return virtual_path

    async def run_altium_script(self) -> bool:
        """Run the Altium bridge script"""
        if not os.path.exists(self.config.altium_exe_path):
            logger.error(f"Altium executable not found at: {self.config.altium_exe_path}")
            return False

        if not os.path.exists(self.config.script_path):
            logger.error(f"Script file not found at: {self.config.script_path}")
            return False

        try:
            # Resolve MSIX-virtualized path so Altium (an external process
            # outside the MSIX sandbox) can find the script files
            script_path = self._resolve_msix_path(self.config.script_path)

            # Run the units merged into one script FILE: running the script
            # project leaks window handles in Altium (see script_bundle.py).
            # The project stays the source, and the fallback.
            try:
                bundle = script_bundle.ensure_bundle(script_path, EXCHANGE_DIR / "bridge")
                command = (f'"{self.config.altium_exe_path}" -RScriptingSystem:RunScriptFile('
                           f'FileName={bundle}^|ProcName=Run)')
            except (OSError, ValueError) as e:
                if hidden_desktop.is_hidden():
                    # The project's own scripts answer in the user's desktop's folder
                    logger.error(f"Could not build the script bundle: {e}")
                    return False
                logger.warning(f"Could not build the script bundle ({e}); running the project")
                command = (f'"{self.config.altium_exe_path}" -RScriptingSystem:RunScript('
                           f'ProjectName="{script_path}"^|ProcName="Altium_API>Run")')
            
            logger.info(f"Running command: {command}")
            
            # Start the process. Altium will take the foreground for it;
            # whoever was in front gets it back (foreground_guard.py)
            if not self._leave_altium_in_front:
                _guard_foreground()
            process = subprocess.Popen(command, shell=True)
            
            # Don't wait for completion - Altium will run the script and generate the response
            logger.info(f"Launched Altium with script, process ID: {process.pid}")
            return True
        
        except Exception as e:
            logger.error(f"Error launching Altium: {e}")
            return False

# Create a global bridge instance
altium_bridge = AltiumBridge()

@_tool(read_only=True)
async def get_all_component_property_names(ctx: Context) -> str:
    """
    Get all available component property names (JSON keys) from all components
    
    Returns:
        str: JSON array with all unique property names
    """
    logger.info("Getting all component property names")
    
    # Execute the command in Altium to get component data
    response = await altium_bridge.execute_command(
        "get_all_component_data", 
        {}
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting component data: {error_msg}")
        return json.dumps({"error": f"Failed to get component data: {error_msg}"})
    
    # Get the component data
    components_data = response.get("result", [])
    
    if not components_data:
        logger.info("No component data found")
        return json.dumps({"error": "No component data found"})
    
    try:
        # Parse the data if it's a string
        if isinstance(components_data, str):
            components_list = json.loads(components_data)
        else:
            components_list = components_data
            
        # Extract all unique property names from all components; box is
        # get_component_data's alone
        property_names = set()
        for component in components_list:
            property_names.update(component.keys())
        property_names.discard("box")
        
        # Convert set to sorted list for consistent output
        property_list = sorted(list(property_names))
        
        logger.info(f"Found {len(property_list)} unique property names")
        return json.dumps(property_list, indent=2)
    except Exception as e:
        logger.error(f"Error processing component data: {e}")
        return json.dumps({"error": f"Failed to process component data: {str(e)}"})

@_tool(read_only=True)
async def get_component_property_values(ctx: Context, property_name: str) -> str:
    """
    Get values of a specific property for all components of the PCB board
    (not of the schematic sheets)
    
    Args:
        property_name (str): The name of the property to get values for
    
    Returns:
        str: JSON array with objects containing designator and property value;
             when no part has the property, JSON naming the properties they have
    """
    logger.info(f"Getting values for property: {property_name}")
    
    # Execute the command in Altium to get component data
    response = await altium_bridge.execute_command(
        "get_all_component_data", 
        {}
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting component data: {error_msg}")
        return json.dumps({"error": f"Failed to get component data: {error_msg}"})
    
    # Get the component data
    components_data = response.get("result", [])
    
    if not components_data:
        logger.info("No component data found")
        return json.dumps({"error": "No component data found"})
    
    try:
        # Parse the data if it's a string
        if isinstance(components_data, str):
            components_list = json.loads(components_data)
        else:
            components_list = components_data
            
        # box is get_component_data's alone
        components_list = [{k: v for k, v in c.items() if k != "box"} for c in components_list]

        # Extract the property values along with designators
        property_values = []
        for component in components_list:
            designator = component.get("designator")
            # "Footprint" is the property "footprint" (A107)
            key = property_name if property_name in component else next(
                (k for k in component if k.casefold() == property_name.casefold()), None)
            if designator and key is not None:
                property_values.append({
                    "designator": designator,
                    "value": component[key]
                })
        
        logger.info(f"Found {len(property_values)} components with property '{property_name}'")
        if not property_values:
            # A bare [] reads as "no part carries it", the sheets' included (A107)
            return json.dumps({
                "read": "the PCB board's parts, not the schematic sheets; none has this property",
                "property": property_name,
                "values": [],
                "board_properties": sorted({key for c in components_list for key in c}),
            }, indent=2)
        return json.dumps(property_values, indent=2)
    except Exception as e:
        logger.error(f"Error processing component data: {e}")
        return json.dumps({"error": f"Failed to process component data: {str(e)}"})
    
@_tool(read_only=True)
async def get_symbol_placement_rules(ctx: Context) -> str:
    """
    Get schematic symbol placement rules from a local configuration file
    
    Returns:
        str: JSON object with rules for placing pins on schematic symbols
    """
    logger.info("Getting symbol placement rules")
    
    # Define the rules file path in the MCP directory
    rules_file_path = MCP_DIR / "symbol_placement_rules.txt"
    
    # Check if the rules file exists
    if not rules_file_path.exists():
        logger.info("Symbol placement rules file not found, suggesting creation")
        
        # Default rules content
        default_rules = (
            "Your own pin placement rules, for example where power, ground, "
            "inputs, outputs and no-connect pins go and how pin groups are spaced."
        )
        
        # Create a helpful message for the user
        message = {
            "success": False,
            "error": f"Rules file not found at: {rules_file_path}",
            "message": f"Let the user know that they can optionally update the file {rules_file_path} with custom symbol placement rules. "
                      f"Suggested content: {default_rules}"
        }
        
        return json.dumps(message, indent=2)
    
    # Read the rules file if it exists
    try:
        with open(rules_file_path, "r") as f:
            rules_content = f.read()
        
        logger.info("Successfully read symbol placement rules file")
        if not rules_content.strip():
            rules_content = """No symbol placement rules are configured. Follow the conventions of a comparable symbol in the user's library (find one with search_library_symbol and read it with get_symbol_primitives) and any instructions from the user. Keep pins on a 100 mil grid so wires connect to them."""
        
        # Return the rules with a message about how to modify them
        result = {
            "success": True,
            "message": f"Modify {rules_file_path} with custom symbol placement instructions",
            "rules": rules_content
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        logger.error(f"Error reading symbol placement rules file: {e}")
        return json.dumps({
            "success": False,
            "error": f"Failed to read rules file: {str(e)}"
        }, indent=2)

@_tool(read_only=True)
async def get_library_symbol_reference(ctx: Context) -> str:
    """
    Get the currently open symbol from a schematic library to use as reference for creating a new symbol.
    This tool should be used before creating a new symbol to understand the structure of existing symbols.
    
    Returns:
        str: JSON object with the reference symbol data including pins, their types, positions, and orientations
    """
    logger.info("Getting library symbol reference data")
    
    # Execute the command in Altium to get symbol reference data
    response = await altium_bridge.execute_command(
        "get_library_symbol_reference", 
        {}
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting symbol reference: {error_msg}")
        return json.dumps({"error": f"Failed to get symbol reference: {error_msg}"})
    
    # Get the symbol reference data
    symbol_data = response.get("result", {})
    
    if not symbol_data:
        logger.info("No symbol reference data found")
        return json.dumps({"error": "No symbol reference data found or no symbol is currently selected in the library"})
    
    logger.info(f"Retrieved symbol reference data")
    return json.dumps(symbol_data, indent=2)

@_tool(read_only=True)
async def search_library_symbol(ctx: Context, symbol_name: str, library_path: str = "") -> str:
    """
    Search for a symbol by name in a schematic library (.SchLib) and navigate to it.
    Supports partial name matching (case-insensitive). Returns all matches and navigates
    to the best match (exact match preferred, otherwise first partial match).

    This tool will automatically open the library file in Altium if a path is provided,
    so no SchLib needs to be open beforehand.

    Args:
        symbol_name (str): Name or partial name of the symbol to search for
        library_path (str): Full file path to the .SchLib file (e.g. "C:\\Libraries\\MyParts.SchLib").
                           The tool will open this file in Altium if it is not already open.
                           If empty, uses the currently open library.
                           If no library is open and no path is provided, ask the user for the file path.

    Returns:
        str: JSON object with search results including matches, navigated symbol, and full symbol list
    """
    logger.info(f"Searching for symbol: {symbol_name} in library: {library_path or '(current)'}")

    # Execute the command in Altium
    params = {"symbol_name": symbol_name}
    if library_path:
        params["library_path"] = library_path

    response = await altium_bridge.execute_command(
        "search_library_symbol",
        params
    )

    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error searching for symbol: {error_msg}")
        return json.dumps({"error": f"Failed to search for symbol: {error_msg}"})

    # Get the result data
    result = response.get("result", {})

    if not result:
        logger.info("No search results returned")
        return json.dumps({"error": "No results returned from symbol search"})

    logger.info(f"Symbol search complete. Found: {result.get('found', False)}")
    return json.dumps(result, indent=2)

@_tool()
async def create_schematic_symbol(ctx: Context, symbol_name: str, description: str, pins: list, part_count: int = 1, graphics: list = None, footprints: list = None) -> str:
    r"""
    Before executing, run get_symbol_placement_rules first.

    For Altium API guidance while scripting, use the "altium-script" skill
    (ensure_altium_script_skill reports whether it is installed).

    Also look for a similar existing symbol to use as a style reference
    before drawing: search a company/library .SchLib for a comparable part
    (same category - op-amp, comparator, MCU, regulator, diode...) with
    search_library_symbol, then dump it with get_symbol_primitives and
    mirror its conventions (body style, pin lengths, pin name visibility,
    grid spacing, glyph shapes). This produces symbols consistent with the
    user's library. If no symbol library is available to reference, that is
    fine - skip this step and proceed with the defaults below; do not treat
    a missing reference as an error.

    Create a new schematic symbol in the current library with the specified pins
    Instructions: follow the rules from get_symbol_placement_rules and the
                  reference symbol's conventions; keep pins on a 100 mil grid

    Pin name inversion/overbar: To show an overbar on a pin name (for active-low signals),
                  place a backslash after EACH character that should be overbarred.
                  Examples: R\E\S\E\T\ renders as RESET with overbar.
                           C\S\/A0 renders as CS with overbar followed by /A0 without overbar.
                  Do NOT use ~{...} or other notation — only the backslash-per-character format works in Altium.

    Args:
        symbol_name (str): Name of the symbol to create
        description (str): Description of the schematic symbol
        pins (list): List of pin data in format
                    "pin_number|pin_name|pin_type|pin_orientation|x|y[|owner_part_id[|length[|show_name[|show_designator]]]]"
                    Pin types: eElectricHiZ, eElectricInput, eElectricIO, eElectricOpenCollector,
                               eElectricOpenEmitter, eElectricOutput, eElectricPassive, eElectricPower
                    Pin orientations: eRotate0 (right), eRotate90 (up), eRotate180 (left), eRotate270 (down)
                    x, y is where the pin meets the body; the pin extends from there
                    in its orientation's direction (left-side pins eRotate180, top pins eRotate90)
                    X,Y coordinates in mils
                    owner_part_id (optional): Part number the pin belongs to (1-based).
                               Use 0 for pins shared across all parts (e.g. power/GND).
                               Defaults to 1 if omitted. Only needed for multi-part symbols.
                    length (optional): pin length in mils (default 300)
                    show_name / show_designator (optional): 1 or 0 to show/hide
                               the pin name / number (e.g. op-amp pins often hide names)
        part_count (int): Number of parts in the symbol (default 1).
                         Use >1 for multi-part symbols like quad op-amps or hex buffers.
        graphics (list, optional): Explicit body graphics. When given, the
                    default auto-sized body rectangle is NOT drawn - the
                    graphics fully define the symbol body (triangles for
                    op-amps, diode glyphs, etc.). Entry formats (coordinates
                    in mils; part = owner part id, 1-based; width 0-3 =
                    zero/small/medium/large; solid 1 or 0):
                    - "line|part|width|x1|y1|x2|y2"
                    - "polyline|part|width|x1|y1|x2|y2|..." (any number of vertices)
                    - "polygon|part|width|solid|x1|y1|x2|y2|..." (closed/filled shape)
                    - "rectangle|part|width|solid|x1|y1|x2|y2"
                    - "arc|part|width|cx|cy|radius|start_angle|end_angle" (degrees CCW from 3 o'clock)
                    - "elliptical_arc|part|width|cx|cy|radius|secondary_radius|start_angle|end_angle"
                    - "ellipse|part|width|solid|cx|cy|radius|secondary_radius"
                    - "label|part|x|y|text" (free text annotation)
                    Tip: to reproduce an existing symbol's style, dump it first
                    with get_symbol_primitives and mirror its primitives.
        footprints (list, optional): PCB footprint models to link the symbol
                    to, so a part placed from it carries its footprint. Each
                    entry "model name[|library[|current]]": library is the
                    full path of the .PcbLib that holds the footprint (left
                    out, it is the first saved .PcbLib of the project, then
                    of the installed ones, holding it; none does, the link
                    is by name and problems says so); current is 1 or 0. A
                    symbol can carry several footprints; one is the current
                    one: the one given 1, else the first when none says so.
                    Two entries asking for 1, a library that is not an
                    existing .PcbLib file, or a name given twice are refused
                    before anything is made.

    Returns:
        str: JSON object with the result of the component creation. With
             footprints it lists them as read back from the symbol in the
             library ("footprints": model, library, current) and any
             "problems". The library is not saved: the user saves it.
    """
    logger.info(f"Creating schematic symbol: {symbol_name} with {len(pins)} pins, {part_count} part(s)")

    footprint_records = []
    lookup_problems = []
    if footprints:
        try:
            records = symbol_footprint.check_records(footprints)
        except ValueError as e:
            return json.dumps({"success": False, "error": f"Failed to create symbol: {e}"})
        # A name with no library gets the location of the library that holds
        # it, or a problem line (A66)
        if any(not lib for _, lib, _ in records):
            libraries, error = await _footprint_search_order("")
            if error:
                lookup_problems.append(f"could not list the footprint libraries ({error}); "
                                       "footprints without a library are linked by name only")
            else:
                records, lookup_problems = symbol_footprint.fill_records(
                    records, libraries, pcblib_file.held_footprints, symbol_name)
        footprint_records = [symbol_footprint.format_record(*r) for r in records]

    params = {
        "symbol_name": symbol_name,
        "description": description,
        "part_count": part_count,
        "pins": pins
    }
    if graphics:
        params["graphics"] = graphics
    if footprint_records:
        params["footprints"] = footprint_records

    # Execute the command in Altium to create the symbol
    response = await altium_bridge.execute_command(
        "create_schematic_symbol",
        params
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error creating symbol: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to create symbol: {error_msg}"})
    
    # Get the result data
    result = response.get("result", {})
    if lookup_problems and isinstance(result, dict):
        result["problems"] = list(result.get("problems") or []) + lookup_problems

    logger.info(f"Symbol {symbol_name} created successfully with {len(pins)} pins")
    return json.dumps(result, indent=2)

def no_schematic_data_message(read) -> str:
    """The error for a get_schematic_data that found no component at all. `read`
    is what the script says it read: the focused project's path, its count of
    schematic sheets and how many were open as it began to read, the one its
    focus step opened counted (A67 (g))."""
    if not isinstance(read, dict) or "project_path" not in read:
        return "No schematic data found"
    sheets = int(read.get("schematic_sheets") or 0)
    opened = int(read.get("sheets_open") or 0)
    text = f"No schematic data found: the focused project is {read['project_path']}, "
    if sheets:
        text += (f"with {sheets} schematic sheet{'s' if sheets != 1 else ''}, {opened} of them open, "
                 "and none gave a component. ")
    else:
        text += ("with 0 schematic sheets: a library or a document outside a project in front is "
                 "such a project. ")
    text += "The sheets read are the focused project's (a closed one opened for the read and closed again)"
    if sheets and opened:
        # The project was focused and its sheets read: the advice does not apply (A132)
        return text + ", and they hold no component."
    return text + ": focus the project, or open one of its sheets, and call again."


@_tool(read_only=True)
async def get_schematic_data(ctx: Context, cmp_designators: list) -> str:
    """
    Get schematic data for components in Altium

    Reads the focused project, not the one last compiled: bringing another
    project's document to the front in Altium changes it.

    Args:
        cmp_designators (list): List of designators of the components (e.g., ["R1", "C5", "U3"])
    
    Returns:
        str: JSON object: project_path (the project read), then the data of
             the requested designators: place, description, symbol, library,
             footprints and parameters
    """
    logger.info(f"Getting schematic data for components: {cmp_designators}")
    
    # Execute the command in Altium to get schematic data
    response = await altium_bridge.execute_command(
        "get_schematic_data",
        {}  # No parameters needed for this command in the Altium script
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting schematic data: {error_msg}")
        return json.dumps({"error": f"Failed to get schematic data: {error_msg}"})
    
    # Get the schematic data
    schematic_data = response.get("result", [])

    try:
        # Parse the data if it's a string
        if isinstance(schematic_data, str) and schematic_data.strip():
            schematic_data = json.loads(schematic_data)
        # {project_path, components}; without components, the counts of an
        # empty read
        read = schematic_data if isinstance(schematic_data, dict) else {}
        project = {"project_path": read["project_path"]} if "project_path" in read else {}
        schematic_list = read.get("components")

        if not schematic_list:
            message = no_schematic_data_message(read)
            logger.info(message)
            return json.dumps({**project, "error": message})

        # Every placed part of each designator, in the order asked: the parts of
        # one symbol, and parts not numbered yet (R?), share one (A186)
        components = []
        missing_designators = []

        for designator in dict.fromkeys(cmp_designators):
            placed = [c for c in schematic_list if c.get("designator") == designator]
            components += placed
            if not placed:
                missing_designators.append(designator)
        
        result = {
            **project,
            "components": components,
        }

        if missing_designators:
            result["missing_designators"] = missing_designators
            logger.info(f"Some designators not found in schematic data: {missing_designators}")
        
        logger.info(f"Found schematic data for {len(components)} placed parts")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error processing schematic data: {e}")
        return json.dumps({"error": f"Failed to process schematic data: {str(e)}"})
    
@_tool(read_only=True)
async def get_pcb_layers(ctx: Context) -> str:
    """
    Get detailed information about all layers in the current Altium PCB
    
    Returns:
        str: JSON object with detailed layer information including copper layers, 
             mechanical layers, and special layers with their properties
    """
    logger.info("Getting detailed PCB layer information")
    
    # Execute the command in Altium to get all layers data
    response = await altium_bridge.execute_command(
        "get_pcb_layers",
        {}  # No parameters needed
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting PCB layers: {error_msg}")
        return json.dumps({"error": f"Failed to get PCB layers: {error_msg}"})
    
    # Get the layers data
    layers_data = response.get("result", [])
    
    if not layers_data:
        logger.info("No PCB layers found")
        return json.dumps({"message": "No PCB layers found in the current document"})
    
    logger.info(f"Retrieved PCB layers data")
    return json.dumps(layers_data, indent=2)

@_tool()
async def set_pcb_layer_visibility(ctx: Context, layer_names: list = None, visible: bool = True,
                                   exclusive: bool = True, strict: bool = True,
                                   restore_state: dict = None) -> str:
    """
    Set visibility for specified PCB layers

    Showing layers is exclusive by default: the listed layers are shown and
    every other layer is hidden, which suits a screenshot of just those
    layers. Pass exclusive=False to show the listed layers and leave the rest
    as they are. Hiding only ever hides the listed layers.

    Names are matched the way Altium shows them, in any case and with or
    without spaces and hyphens: "Multi-Layer" (the layer tab), "Top Solder"
    (the Layer Stack Manager) and "Top Solder Mask" are all found, "Mid
    Layer 1" finds a copper layer renamed e.g. "Inner 1", and "Top Silk" or
    "Top Silkscreen" finds "Top Overlay" (the silkscreen). With a name no
    layer has, nothing is changed and the reply lists the board's layers.

    Every reply has previous_state, the visibility before the call; pass it
    back as restore_state to put the view back as it was.

    Args:
        layer_names (list): Layers to change (e.g. ["Top Layer", "Multi Layer", "Mechanical 1"]),
            or ["*"] for every layer
        visible (bool): Whether to show (True) or hide (False) the specified layers
        exclusive (bool): With visible=True, hide every layer not listed (default True)
        strict (bool): Change nothing when a name is unknown (default True).
            False applies the known names and reports the others in
            not_found_layers, as this tool used to.
        restore_state (dict): previous_state of an earlier reply: show and hide
            the layers it names as it says. layer_names, visible and exclusive
            are then ignored.

    Returns:
        str: JSON with success, updated_count, previous_state, and
             resolved_names / unresolved / valid_names when names needed it
    """
    import pcb_layers

    layers, error = await _bridge_json("get_pcb_layers", {})
    if error and (strict or restore_state is not None):
        return json.dumps({"success": False,
                           "error": f"Could not read the board's layers (is a PCB document open?): {error}"})
    if error:
        # strict=False: send the names as they are, as this tool always did
        layers = {"copper_layers": [{"name": n} for n in layer_names or []]}
    calls, out = pcb_layers.plan(layers, layer_names, visible, exclusive, strict, restore_state)
    if error:
        out.pop("previous_state", None)  # not read: it would claim every layer was hidden
    if out.get("success") is False:
        return json.dumps(out, indent=2)
    logger.info(f"Setting layer visibility: {calls}")
    out.update(success=True, updated_count=0, not_found_layers=[])
    for params in calls:
        result, error = await _bridge_json("set_pcb_layer_visibility", params)
        if error:
            logger.error(f"Error setting layer visibility: {error}")
            out.update(success=False, error=f"Failed to set layer visibility: {error}")
            return json.dumps(out, indent=2)
        out["updated_count"] += int(result.get("updated_count") or 0)
        out["not_found_layers"] += result.get("not_found_layers") or []
    return json.dumps(out, indent=2)

@_tool(read_only=True)
async def get_component_data(ctx: Context, cmp_designators: list) -> str:
    """
    Get all data for components on the current PCB board (for a schematic's
    parts: get_schematic_data)
    
    Args:
        cmp_designators (list): List of designators of the components (e.g., ["R1", "C5", "U3"])
    
    Returns:
        str: JSON object with all component data for requested designators;
             box is [x1, y1, x2, y2] in mils from the board origin
    """
    logger.info(f"Getting data for components: {cmp_designators}")
    
    # Execute the command in Altium to get all component data
    response = await altium_bridge.execute_command(
        "get_all_component_data",
        {}  # No parameters needed for this command in the Altium script
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting component data: {error_msg}")
        return json.dumps({"error": f"Failed to get component data: {error_msg}"})
    
    # Get the component data
    component_data = response.get("result", [])
    
    if not component_data:
        logger.info("No component data found")
        return json.dumps({"error": "No component data found"})
    
    try:
        # Parse the data if it's a string
        if isinstance(component_data, str):
            component_list = json.loads(component_data)
        else:
            component_list = component_data
        
        # Filter components by designator
        components = []
        missing_designators = []
        
        for designator in cmp_designators:
            found = False
            for component in component_list:
                if component.get("designator") == designator:
                    components.append(component)
                    found = True
                    break
            
            if not found:
                missing_designators.append(designator)
        
        result = {
            "components": components,
        }
        
        if missing_designators:
            result["missing_designators"] = missing_designators
            logger.info(f"Some designators not found: {missing_designators}")
        
        logger.info(f"Found data for {len(components)} components")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error processing component data: {e}")
        return json.dumps({"error": f"Failed to process component data: {str(e)}"})

@_tool(read_only=True)
async def get_selected_components_coordinates(ctx: Context) -> str:
    """
    Get coordinates and positioning information for selected components in Altium layout
    
    Returns:
        str: JSON array with positioning data (designator, x, y, rotation, width, height)
    """
    logger.info("Getting coordinates for selected components")
    
    # Execute the command in Altium to get selected components coordinates
    response = await altium_bridge.execute_command(
        "get_selected_components_coordinates",
        {}  # No parameters needed
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting selected components coordinates: {error_msg}")
        return json.dumps({"error": f"Failed to get selected components coordinates: {error_msg}"})
    
    # Get the components coordinates data
    components_coords = response.get("result", [])
    
    if not components_coords:
        logger.info("No selected components found")
        return json.dumps({"message": "No components are currently selected in the layout"})
    
    logger.info(f"Retrieved positioning data for selected components")
    return json.dumps(components_coords, indent=2)

@_tool(read_only=True)
async def get_all_designators(ctx: Context) -> str:
    """
    Get all component designators from the current Altium board
    
    Returns:
        str: JSON array of all component designators on the current board
    """
    logger.info("Getting all component designators")
    
    # Execute the command in Altium to get all component data
    response = await altium_bridge.execute_command(
        "get_all_component_data",
        {}  # No parameters needed
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting component data: {error_msg}")
        return json.dumps({"error": f"Failed to get component data: {error_msg}"})
    
    # Get the component data
    component_data = response.get("result", [])
    
    if not component_data:
        logger.info("No component data found")
        return json.dumps({"error": "No component data found"})
    
    try:
        # Parse the data if it's a string
        if isinstance(component_data, str):
            component_list = json.loads(component_data)
        else:
            component_list = component_data
        
        # Extract designators
        designators = [comp.get("designator") for comp in component_list if "designator" in comp]
        
        logger.info(f"Found {len(designators)} designators")
        return json.dumps(designators)
    except Exception as e:
        logger.error(f"Error processing component data: {e}")
        return json.dumps({"error": f"Failed to process component data: {str(e)}"})

# Pad fields that are often the same on every pin of a part
_PIN_FIELDS = ("rotation", "layer", "width", "height", "shape")


def _pins_once(comp):
    """comp of get_component_pins with the value most pins have of each pad
    field given once, in every_pin (A105, A166). A pin that differs keeps its
    own. A field some pin lacks is left on the pins: it would read as that
    pin's."""
    pins = comp.get("pins") or []
    if len(pins) < 2:
        return comp
    every = {}
    for k in _PIN_FIELDS:
        if all(k in p for p in pins):
            value, n = Counter(p[k] for p in pins).most_common(1)[0]
            if 2 * n > len(pins):
                every[k] = value
    if not every:
        return comp
    out = {k: v for k, v in comp.items() if k != "pins"}
    out["every_pin"] = every
    out["pins"] = [{k: v for k, v in p.items() if k not in every or v != every[k]} for p in pins]
    return out


@_tool(read_only=True)
async def get_component_pins(ctx: Context, cmp_designators: list) -> str:
    """
    Get pin data for components in Altium

    Args:
        cmp_designators (list): Designators, e.g. ["R1", "U3"]

    Returns:
        str: JSON array, per component its x/y (mils from the board origin),
             rotation (degrees CCW), layer and "pins". Per pin:
             - name, net
             - x/y: absolute pad position
             - dx/dy: pad offset from the component origin at rotation 0.
               To predict a pad position for a planned placement: dx = -dx
               on the bottom layer, rotate (dx, dy) CCW by the planned
               rotation, add the planned x/y.
             - rotation (the pad's own), layer, width, height, shape: most
               pins' value is in "every_pin"; a pin's own field wins
    """
    logger.info(f"Getting pin data for components: {cmp_designators}")
    
    # Execute the command in Altium to get pin data
    response = await altium_bridge.execute_command(
        "get_component_pins",
        {"designators": cmp_designators}  # Pass the list of designators
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting pin data: {error_msg}")
        return json.dumps({"error": f"Failed to get pin data: {error_msg}"})
    
    # Get the components pins data
    pins_data = response.get("result", [])
    
    if not pins_data:
        logger.info(f"No pin data found for designators: {cmp_designators}")
        return json.dumps({"message": "No pin data found for the specified components"})
    
    logger.info(f"Retrieved pin data for components")
    if isinstance(pins_data, list):
        pins_data = [_pins_once(c) for c in pins_data]
    return json.dumps(pins_data, indent=2)

SANDBOX_DIR = MCP_DIR / "SandboxScript"
SANDBOX_PAS = SANDBOX_DIR / "Sandbox.pas"
# Run files live in the exchange folder: Altium runs outside Claude Desktop's
# MSIX package and cannot see the virtualized AppData path (issue #19)
SANDBOX_RUNS = EXCHANGE_DIR / "runs"
# Pictures of the dialogs a run answered (their text is often not readable)
SANDBOX_DIALOGS = EXCHANGE_DIR / "dialogs"
# Scripts proved in Altium for jobs no tool does. A release's folder differs
# each time, so run_altium_script's description takes the path from this one
RECIPES = MCP_DIR.resolve().parent / "docs" / "recipes.md"


def _naming_recipes(func):
    """Put the recipes file's path into func's description."""
    func.__doc__ = func.__doc__.replace("{RECIPES}", str(RECIPES))
    return func
# Copies of the user's documents taken before a run. Only this server reads
# them, so they stay in the per-user folder, not in the shared exchange folder.
SANDBOX_SNAPSHOTS = _data_dir() / "snapshots"


def _window_process_name(hwnd) -> str:
    """Executable file name of the process that owns a window ('' if unknown)."""
    try:
        import ctypes
        from ctypes import wintypes
    except ImportError:
        return ""
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = kernel32.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(len(buf))
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return os.path.basename(buf.value)
        return ""
    finally:
        kernel32.CloseHandle(handle)


def _take_message_picture(m) -> Optional[str]:
    try:
        return sandbox.snapshot_dialog(m, SANDBOX_DIALOGS)
    except Exception as e:
        logger.warning(f"message picture failed: {e}")
        return None


# One picture per message window, however often it is met (A29)
_MESSAGE_PICTURES = altium_messages.Pictures(_take_message_picture)


def _message_picture(m) -> Optional[str]:
    """A picture of an Altium message, kept with the dialogs the sandbox
    answered: the text of most cannot be read from outside Altium."""
    return _MESSAGE_PICTURES.get(m)


def _script_error(m: altium_messages.Message) -> Optional[sandbox.Dialog]:
    """The message as the script error box it is, else None."""
    d = sandbox.Dialog(m.hwnd, m.cls, m.title, m.text)
    return d if d.is_script_error else None


def _dismiss_altium_dialogs(message_boxes_only: bool = False):
    """Close Altium modal popups that would otherwise block a script run.

    Altium uses two kinds: Win32 task dialogs (#32770) and Delphi TMessageForm
    error/warning boxes. It also shows "Select Item To Run"
    (TForm_RunScriptParameters) when it cannot find the script project; that
    one stays open and blocks every later script run. Only windows owned by
    the Altium process (X2.EXE) are touched, so dialogs of other applications
    are never closed. With message_boxes_only, only the OK-only Error and
    Information boxes are closed: the ones a refused script launch raises.

    Returns (handle, class name, title) of the windows that were closed, so
    the caller can tell the user (a closed dialog may have been one the user
    had open).
    """
    try:
        import ctypes
        from ctypes import wintypes
    except ImportError:
        return []
    user32 = ctypes.windll.user32
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, cls, 64)
        if cls.value not in ("#32770", "TMessageForm", "TForm_RunScriptParameters"):
            return True
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 1)
        user32.GetWindowTextW(hwnd, buf, n + 1)
        title = buf.value
        if cls.value == "TMessageForm" and title not in ("Error", "Warning", "Information", "Confirm"):
            return True
        if message_boxes_only and (cls.value != "TMessageForm" or title not in ("Error", "Information")):
            return True
        if _window_process_name(hwnd).lower() != "x2.exe":
            return True
        found.append((hwnd, cls.value, title))
        return True

    user32.EnumWindows(cb, 0)
    for h, _, _ in found:
        user32.PostMessageW(h, 0x0010, 0, 0)
    if found:
        foreground.box_closed()
    return found


def _sandbox() -> sandbox.Sandbox:
    return sandbox.Sandbox(altium_exe=altium_bridge.config.altium_exe_path,
                           template=SANDBOX_PAS, runs_dir=SANDBOX_RUNS,
                           snapshots_dir=SANDBOX_SNAPSHOTS, dialogs_dir=SANDBOX_DIALOGS,
                           on_launch=_guard_foreground)


def _keeping_foreground(fn):
    """Run a tool that launches scripts in Altium with the foreground kept
    where the user has it (foreground.ForegroundGuard), once a capture that
    is running, which wants Altium in front, is over."""
    @functools.wraps(fn)
    async def wrapper(*args, **kwargs):
        await altium_bridge.capture_over()
        with foreground.ForegroundGuard(_bring_to_front):
            return await fn(*args, **kwargs)
    return wrapper


class _ScriptRun:
    """One run_altium_script run, from its launch to its result. It outlives
    the call when the script waits on a message with choices (A32): the bridge
    keeps it as the call that waits, and answer_altium_message goes on with it."""

    # Seconds a dialog with nothing to choose stays up before it is closed
    CLOSE_AFTER = 6
    # Seconds a script may log nothing after its box was answered, Altium
    # standing free of it, before it is taken as dead (A32 (e))
    DEAD_AFTER = 10

    def __init__(self, sb: sandbox.Sandbox, files: sandbox.RunFiles, built: sandbox.BuiltScript,
                 report: dict, snap_dir: Optional[Path], guard_seconds: int, timeout: float):
        self.sb, self.files, self.built, self.report = sb, files, built, report
        self.snap_dir, self.guard_seconds, self.timeout = snap_dir, guard_seconds, timeout
        # Keyed by window: a dialog that ignores WM_CLOSE is found again on
        # every pass and must be reported once
        self.dismissed: Dict[int, sandbox.Dialog] = {}
        self.snapshots: Dict[int, Optional[str]] = {}
        self.error_dialog: Optional[sandbox.Dialog] = None
        self.answered = False   # a box that held the script was closed or left to be answered
        self.died = False
        self.withdrawn = False  # its launch was taken back: it never ran
        # Altium answers while such a script runs, as it does once one is dead
        self.pumps = "processmessages" in built.text.lower()

    @property
    def over(self) -> bool:
        """The script gave its result, or Altium's error box or an access
        violation stopped it."""
        return self.error_dialog is not None or self.died or self.files.result.exists()

    @property
    def started(self) -> bool:
        return self.files.log.exists() or self.files.result.exists()

    async def withdraw(self):
        """Take back the launch of a script Altium has not started. Held by
        another script, Altium keeps the launch and runs the file once it is
        free, with nobody watching (A169): the file is left with nothing to
        do. withdrawn is then True, unless the script started after all."""
        try:
            self.files.script.write_text("procedure Run;\nbegin\nend;\n", encoding="ascii")
        except OSError as e:
            logger.warning(f"Could not take the script's launch back: {e}")
            return
        await asyncio.sleep(1)  # one Altium read just before has logged its start by now
        self.withdrawn = not self.started

    def ended(self, waited_on: Optional[int]) -> bool:
        """Whether the run, left waiting on the message waited_on, is over
        since: also when its error box is up and nobody has read it."""
        return self.over or (not altium_messages._is_window(waited_on or 0) and self._error_box() is not None)

    @staticmethod
    def _error_box() -> Optional[sandbox.Dialog]:
        return next((d for d in sandbox.altium_dialogs() if d.is_script_error), None)

    def note_error(self, d: sandbox.Dialog):
        """Take an error box for this run's. Counted, as its picture is
        listed (A137)."""
        self.error_dialog = d
        self._snapshot(d)
        self.dismissed[d.hwnd] = d

    def _snapshot(self, d: sandbox.Dialog):
        if d.hwnd not in self.snapshots:
            try:
                self.snapshots[d.hwnd] = sandbox.snapshot_dialog(d, SANDBOX_DIALOGS)
            except Exception as e:
                logger.warning(f"dialog snapshot failed: {e}")
                self.snapshots[d.hwnd] = None

    @staticmethod
    def _messages() -> List[altium_messages.Message]:
        return altium_messages.find(lambda m: _script_error(m) is not None)

    async def wait(self, timeout: float, progress: bool = False) -> Optional[altium_messages.Message]:
        """Watch the run until it is over (None), a message holds it (that
        message, left open) or timeout seconds have passed (None), counted
        from its last step when progress is set.

        A message with choices is left once it was up for the watch's grace;
        the other dialogs are closed. At the timeout any message still open
        is the reason there is no result, one with a lone OK too, unless the
        script never started: then it is Altium's refusal of the launch.

        An access violation in Altium stops the script with a lone OK box and
        no result (A32 (e)). A running script holds Altium's window thread,
        so once a box was answered, DEAD_AFTER seconds of a free Altium and a
        still step log mean it is dead."""
        start = last = time.monotonic()
        step = free = None
        watch = altium_messages.Watch()
        while (not self.over and time.monotonic() - last < timeout
               and time.monotonic() - start < max(RESPONSE_TIMEOUT_MAX, timeout)):
            await asyncio.sleep(0.5)
            now = time.monotonic()
            try:
                mark = self.files.log.stat().st_mtime
            except OSError:
                mark = None
            if mark != step:
                step, free = mark, None
                if progress:
                    last = now
            dialogs = sandbox.altium_dialogs()
            for d in dialogs:
                # A syntax error stops the script before 'sandbox start' is
                # logged and shows Altium's Error box instead of the
                # "Continue execution?" dialog
                if d.is_script_error or (d.cls == "TMessageForm" and d.title == "Error"
                                         and not self.files.log.exists()):
                    if not self.started and altium_bridge.kept_unfinished(self):
                        # Of the call that still holds Altium, not of this one
                        m = next((m for m in altium_messages.find() if m.hwnd == d.hwnd), None)
                        if m is None:
                            continue
                        return await self._leave(m)
                    self.note_error(d)
                    sandbox.answer_dialog(d)
                    return None
            # Read after the dialogs: one of them with choices is then known
            choices = [m for m in self._messages() if not m.safe_to_press]
            for m in watch.due(choices, now):
                return await self._leave(m)
            asking = {m.hwnd for m in choices}
            for d in dialogs:
                if d.hwnd not in asking and now - start > self.CLOSE_AFTER:
                    self._snapshot(d)
                    sandbox.answer_dialog(d)
                    self.dismissed[d.hwnd] = d
                    self.answered = True
            if (not self.answered or self.pumps or step is None or dialogs or choices
                    or not await asyncio.to_thread(_altium_is_free)):
                free = None
            elif free is None:
                free = now
            elif now - free >= self.DEAD_AFTER:
                self.died = not self.files.result.exists()
        if self.over:
            return None
        still = self._messages()
        still = [m for m in still if not m.safe_to_press] or (still if self.files.log.exists() else [])
        return await self._leave(still[0]) if still else None

    async def _leave(self, m: altium_messages.Message) -> altium_messages.Message:
        logger.warning(f"Leaving an Altium message a script waits on open: {m.describe()}")
        m.picture = await asyncio.to_thread(_message_picture, m)
        self.files.hold()
        if self.started:
            _clear_script_stuck()   # Altium ran it: a next call has nothing to stop but this script
        self.answered = True    # by the time wait goes on
        return m

    def left_open(self, m: altium_messages.Message) -> dict:
        """The call's result when it ends with the script waiting on m."""
        steps = self._settle()
        out = altium_messages.failure("run_altium_script", [], m, None, False, who="script")
        if not steps:
            out["error"] += " The script had not started when it was met, so the message may not be its own."
        return {**out, "last_step_reached": steps[-1] if steps else None, "steps": steps,
                "executor_wedged": False, **self.report}

    def _settle(self) -> List[str]:
        """The script's steps so far, with the report brought up to date."""
        files, report, snap_dir = self.files, self.report, self.snap_dir
        report["dialogs_dismissed"] = len(self.dismissed)
        report["dismissed_dialog_titles"] = [d.title for d in self.dismissed.values()]
        report["dialog_snapshots"] = [p for p in self.snapshots.values() if p]
        steps = (sandbox.read_when_ready(files.log, read_altium_text).splitlines()
                 if files.log.exists() else [])
        if snap_dir is not None:
            # What the run left on disk, so a rollback can tell later saves apart
            entries = []
            try:
                entries = sandbox.record_run_end(snap_dir, steps)
            except OSError as e:
                logger.warning(f"could not record the snapshot's end state: {e}")
            for path in sandbox.sheets_closed_unsaved(entries):
                # Its content stays; the next compile then reads the file
                try:
                    os.utime(path)
                except OSError as e:
                    report.setdefault("warnings", []).append(
                        f"{path} was closed unsaved, but its file's time could not be moved ({e}): a compile "
                        "of its project may still have the dropped changes")
            unsaved = [p for p in report["snapshot"]["files"]
                       if sandbox.doc_states(steps).get(p.lower()) == "unsaved"]
            if unsaved:
                report["snapshot"]["unsaved_before_run"] = unsaved
                report["snapshot"]["note"] = ("These had unsaved changes in Altium before the run. The "
                                              "snapshot holds the file on disk, without those changes.")
        steps = [s for s in steps if not s.startswith((sandbox.DOC_STATE_PREFIX, sandbox.DOC_AFTER_PREFIX))]
        return steps

    async def result(self) -> dict:
        """The tool's result, once wait gave no message: the script's own
        result or error, Altium recovered where the script stopped in it."""
        if not self.over and not altium_bridge.kept_unfinished(self):
            box = self._error_box()
            if box is not None:
                self.note_error(box)
                sandbox.answer_dialog(box)
        files, report, sb, built = self.files, self.report, self.sb, self.built
        error_dialog, guard_seconds = self.error_dialog, self.guard_seconds
        steps = self._settle()

        if files.result.exists():
            _clear_script_stuck()  # our script ran to the end: Altium is free
            result_text = sandbox.read_when_ready(files.result, read_altium_text).strip()
            sb.prune()
            closed = [s[len(sandbox.UNDO_PREFIX):] for s in steps if s.startswith(sandbox.UNDO_PREFIX)]
            if closed:
                report["undo_groups_closed"] = closed
                report["undo_warning"] = (
                    "The script called PreProcess without a matching PostProcess (or failed between "
                    "them). The sandbox closed the group so the user can still undo their own edits "
                    "in that document; pair every PreProcess with a PostProcess.")
            guard = next((s for s in steps if s.startswith(sandbox.GUARD_PREFIX)), None)
            if guard is not None:
                m = re.search(r"line (\d+)", guard)
                return {
                    "success": False,
                    "error": "loop guard",
                    "altium_message": guard[len(sandbox.GUARD_PREFIX):],
                    "line": int(m.group(1)) if m else None,
                    "diagnosis": f"A while or repeat loop was still running after {guard_seconds} s, "
                                 "so every loop was cut short and the script ran to its end; Altium is "
                                 "free again. Statements after the loops ran on partial results and "
                                 "SaveDoc did not save: check the document before saving it. Make the "
                                 "loop bounded (a fixed count, never retrying the same object).",
                    "result": result_text, "steps": steps, "executor_wedged": False, **report}
            exc = next((s for s in steps if s.startswith(sandbox.EXCEPTION_PREFIX)), None)
            if exc is not None:
                before = steps[:steps.index(exc)]
                return {
                    "success": False,
                    "error": "script error",
                    "altium_message": exc[len(sandbox.EXCEPTION_PREFIX):],
                    "last_step_reached": before[-1] if before else None,
                    "diagnosis": "The statement after 'last_step_reached' failed (a call on nil is "
                                 "reported as 'Undeclared identifier: <method>'). The script was "
                                 "stopped cleanly; the executor is not wedged.",
                    "steps": steps, "executor_wedged": False, **report}
            return {"success": True, "result": result_text, "steps": steps, **report}

        if error_dialog is not None or self.died:
            # The dialog came from our run, so the stuck script is ours
            _mark_script_stuck("run_altium_script")
            recovery = await asyncio.to_thread(_recover_wedged, sb)
            if not recovery["recovered"]:
                report["altium_windows"] = await asyncio.to_thread(_wedge_view)
            if recovery["recovered"]:
                _clear_script_stuck()
                # The script stopped before its end, so the template could not
                # close the undo groups it had opened; a group left open makes
                # the user's own edits in that document impossible to undo
                closed = await asyncio.to_thread(sb.close_leftover_undo, files)
                if closed:
                    report["undo_groups_closed"] = closed
            if self.died:
                return {
                    "success": False,
                    "error": "script stopped",
                    "altium_message": "The text of the last box Altium showed cannot be read from outside "
                                      "Altium: open its picture.",
                    "last_step_reached": steps[-1] if steps else None,
                    "diagnosis": f"The script ended with no result: once its last box was answered, Altium "
                                 f"stood free for {self.DEAD_AFTER} s with no step logged. The statement after "
                                 "'last_step_reached' most likely failed inside Altium (an access violation, "
                                 "for one); nothing after it ran.",
                    "steps": steps,
                    "executor_wedged": not recovery["recovered"],
                    "recovery": recovery, **report}
            started = bool(steps)
            location = sandbox.map_error_line(built, error_dialog.text)
            query = (location or {}).get("where") == sandbox.QUERY_COMPILER
            if query:
                diagnosis = ("Altium's query compiler raised this box, not the script: its Line and Char "
                             "count in a query, such as a rule scope compiled as a board the script opened "
                             "loads. Fix that scope, not the script. The script was stopped at the box; "
                             "the board may be open.")
            elif started:
                diagnosis = ("The script started; the statement at 'location' failed while running "
                             "(a call on nil is reported as 'Undeclared identifier: <method>').")
            else:
                diagnosis = "The script did not compile; nothing in it ran."
            return {
                "success": False,
                "error": "query compiler error" if query else "run-time error" if started else "compile error",
                "altium_message": error_dialog.text or (
                    "Altium showed an Error box before the script started; its text cannot be read "
                    "from outside Altium - open the picture in 'dialog_snapshots'. This is usually "
                    "a syntax error (for example a construct DelphiScript does not support, such "
                    "as 'on E: Exception do')."),
                "location": location,
                "last_step_reached": steps[-1] if steps else None,
                "diagnosis": diagnosis,
                "steps": steps,
                "executor_wedged": not recovery["recovered"],
                "recovery": recovery, **report}

        if any(d.cls == "TForm_RunScriptParameters" for d in self.dismissed.values()):
            return {
                "success": False,
                "error": "Altium could not find the run file",
                "diagnosis": f"Altium was asked to run {files.script} and showed 'Select Item To "
                             "Run' instead, so it cannot open that path.",
                "executor_wedged": False, **report}

        # Still running: Stop and the recovery probe are window messages Altium
        # is not reading, and each probe launch would only queue up behind it
        if steps and await asyncio.to_thread(sandbox.altium_hung):
            _mark_script_stuck("run_altium_script")
            return {
                "success": False,
                "error": f"no result after {self.timeout} s: the script is still running and "
                         "Altium is not responding",
                "last_step_reached": steps[-1],
                "diagnosis": f"The script's while/repeat loops stop at {guard_seconds} s, so the time "
                             "is going into a for loop or a single long Altium call. A running script "
                             "cannot be stopped from outside. Wait for Altium; if it stays frozen, only "
                             "ending X2.EXE frees it (unsaved work is lost). Do not retry until "
                             "Altium responds.",
                "steps": steps, "executor_wedged": True,
                "altium_windows": await asyncio.to_thread(_wedge_view), **report}

        # No result and no error dialog. If our script started, it is ours: stop
        # it. If it never started, something else holds Altium - possibly a
        # script the user is running or debugging - so stop only when a script
        # of ours is known to be stuck.
        if steps or STUCK_MARKER.exists():
            _mark_script_stuck("run_altium_script")
            recovery = await asyncio.to_thread(_recover_wedged, sb)
            if recovery["recovered"]:
                _clear_script_stuck()
            else:
                report["altium_windows"] = await asyncio.to_thread(_wedge_view)
            closed = recovery.get("dialog_closed")
            if closed and recovery["recovered"]:
                diagnosis = (f"Altium's dialog '{closed['title']}' ({closed['class']}) held the script; it "
                             "was closed as its close box does, and the script went on from there "
                             "(its result is not returned).")
            elif steps:
                diagnosis = ("The script started but did not finish: it was still running or "
                             "stopped without a dialog. The debugger has been stopped, so it is no "
                             "longer running.")
            else:
                diagnosis = "Altium never started the script: a script of ours was stuck and has been stopped."
            return {
                "success": False,
                "error": f"no result after {self.timeout} s",
                "last_step_reached": steps[-1] if steps else None,
                "diagnosis": diagnosis,
                "steps": steps,
                "executor_wedged": not recovery["recovered"],
                "recovery": recovery, **report}
        view = await asyncio.to_thread(_wedge_view)
        if view and view["dialogs"]:
            report["altium_windows"] = view
        return {
            "success": False,
            "error": f"no result after {self.timeout} s: Altium never started the script",
            "diagnosis": "Altium may be busy, showing a dialog, or running or debugging a script of "
                         "the user's own. Nothing was stopped. "
                         + ("The launch was taken back: the script will not run later." if self.withdrawn else
                            "Altium may still run the script later."),
            "steps": steps, **report}


@_tool()
@_naming_recipes
@_keeping_foreground
async def run_altium_script(ctx: Context, script: str, timeout_seconds: int = 120,
                            skip_lint: bool = False, snapshot: Optional[List[str]] = None) -> str:
    """
    Run a DelphiScript snippet inside an isolated Altium sandbox and report
    what happened, step by step.

    Use this to develop and verify Altium API code before relying on it.
    Each call writes the script into a fresh copy of SandboxScript/Sandbox.pas
    with a unique file name and runs it with ScriptingSystem:RunScriptFile, so
    a script that failed earlier can never be re-run from Altium's editor.
    When Altium reports a compile or run-time error, the tool returns Altium's
    message with the line in YOUR script, answers the dialog, stops the
    debugger and confirms with a probe run that the next call will work. No
    manual Ctrl+F3 or -REditScript:Stop is needed. Only scripts the MCP
    started are ever stopped: a script the user is running or debugging in
    Altium is left alone, and the tool says Altium is busy instead.

    Writing the script:
    - Call SandboxLog('...') before each risky statement. The log is flushed
      after every call, so the last logged line identifies what failed.
    - Assign findings to the string variable ResultText - it is returned.
    - Variables: either start the script with your own block, e.g.
          var
              Doc, Comp : IDispatch;
              X, Y : Integer;
      or reuse the scratch variables S1..S9 (String), I1..I9 and B1..B3
      (Integer), F1..F4 (Double), Obj1..Obj9 (IDispatch), List1..List3
      (TStringList, created empty by the sandbox - reuse with .Clear, never
      Free them), IntMan, DbDoc. Assigning an undeclared plain name is
      refused before Altium is called. Do not assign to a for-loop variable
      inside its loop (compile error). The var block is global: do not
      declare a sandbox name again (S1, MM, ...).
    - Functions and procedures: put them after the var block, before the
      statements. They can use the var block, the scratch variables,
      ResultText and the helpers:
          var
              N : Integer;
          function Twice(X : Integer) : Integer;
          begin
              Result := X * 2;
          end;
          N := Twice(21);
          ResultText := IntToStr(N);
      Exit in the statements ends the script; the result is still returned.
    - Refused before Altium is called, because Altium's message does not say
      what is wrong: a reserved word or directive as a name (Label, Object,
      Unit, File, Type, Out, Property, Index, Read, Write, Default, ...), a
      sandbox name declared again, and a comparison next to and/or without
      parentheses: 'if A = 1 and B = 2' is 'A = (1 and B) = 2' ("Then
      expected"); 'not A = B' is '(not A) = B' and silently gives the wrong
      answer. Write '(A = 1) and (B = 2)' and 'not (A = B)'. skip_lint=True
      skips the reserved-word and precedence checks; a sandbox name
      declared again is always refused.
    - Calls known to crash Altium (GetState_DescriptionString, reading
      .Corner or .BoundingRectangle through an IDispatch variable, ...) and
      a PreProcess without PostProcess are refused before Altium is called:
      a script that dies between PreProcess and PostProcess leaves Altium's
      undo history broken until Altium is restarted.
    - Text outside ASCII works in quoted strings ('10 kΩ ±1 %'), and comes
      back as it is in the result and the log. Altium reads a script file in
      the Windows code page, so the tool passes a string with other
      characters to the script through a UTF-8 file (it becomes SbxText(n)
      in the script Altium runs; it cannot be a const). Such a character
      outside a string is refused. Chr() cannot make one: it keeps 8 bits.
    - Every dialog the tool answers is saved as a picture first, listed in
      "dialog_snapshots": Altium's own message boxes cannot be read from
      outside, so open the picture to see the message.
    - A dialog the script raises with nothing to choose (a lone OK) is closed
      after a few seconds and named in "dismissed_dialog_titles". One with
      choices (Yes/No, "save changes?") is left open: the call ends naming
      it, the script waits, and answer_altium_message gives its result. So do
      not let a script raise one.
      To close a document, save it or set D.Modified := False first, then
      Client.CloseDocument(D). Altium keeps a closed sheet of an open project
      in memory, dropped edits too, and reads its file again only if the run
      took a snapshot of it and it was open before.
      Avoid the process WorkspaceManager:CloseObject:
      it acts on the focused project whatever FileName it is given, and
      asks about every unsaved document in it.
    - Helpers: MM(mm) converts millimetres to internal units;
      OpenSchDoc(path) returns the ISch_Document, opening the file if needed
      (a .SchLib as a library; GetSchDocumentByPath alone returns nil for a
      closed file, and a call on nil stops the script); SaveDoc(path) marks a document modified and saves it.
    - Numbers: FloatToStr, FormatFloat and StrToFloat follow the Windows
      decimal separator, which may be a comma ('1,5'). Use FmtNum(V [,
      decimals]) and FmtMM(coord [, decimals]) for text with a dot, and
      ParseNum(s) and ParseMM(s) to read '1.5' or '1,5' ('15mil' and '1.5mm'
      too for ParseMM, which returns internal units).
    - Snapshots: before the run, the Altium documents the script names in
      its strings (full paths to .SchDoc, .PcbDoc, .SchLib, .PcbLib, .OutJob,
      .PrjPcb, as one literal or joined with + from literals and variables
      set once to literals) are copied aside; pass snapshot=[paths] to choose
      them, or [] for none. "not_snapshotted" names those it could not read. A script working on GetCurrentPCBBoard or the focused
      document names no path, so nothing is copied unless snapshot is given;
      the result's "snapshot" then says so. Otherwise it gives the run_id
      for rollback_altium_script, which closes them in Altium without saving
      and restores the copies.
    - Errors inside the script (undeclared identifiers, calls on nil, bad
      conversions) are caught by the sandbox and come back as "script error"
      with Altium's message and the last step; no try/except is needed.
    - Loops: a running script cannot be stopped from outside, so a loop that
      never ends would freeze Altium until it is killed. Every while and
      repeat loop is therefore guarded: about 10 s before timeout_seconds all
      loops exit, the rest of the script still runs (so a PostProcess after
      the loop is not skipped), SaveDoc no longer saves, and the tool returns
      "loop guard" with the loop's line. Make loops that delete or retry
      objects bounded anyway (a fixed count, never the same object twice).
      for loops are not guarded.
    - RunProcess('PCB:Zoom') with no parameters opens a dialog and holds the
      script; Client.SendMessage('PCB:Zoom', 'Action=All', ...) does not.
    - The sandbox is standalone: helpers and constants from the production
      units (TrimJSON, AddJSONProperty, ...) are NOT available; REPLACEALL is.
    - Undo: wrap each edit in SchServer.ProcessControl.PreProcess(Doc, '') /
      PostProcess(Doc, '') (PCBServer.PreProcess / PostProcess on a PCB), and
      report changes to the robot manager (SCHM_PrimitiveRegistration naming an
      object just added or removed, else the compile keeps a removed one;
      SCHM_BeginModify / SCHM_EndModify around a change). An undo group
      left open makes the user's own later edits in that document impossible
      to undo until Altium restarts, so the sandbox closes any group the script
      leaves open, even after an error, and reports it as
      "undo_groups_closed": fix the script when you see it.
    - Sheet entries: Altium works out an entry's Location from its Side and
      DistanceFromTop only when the sheet loads. A script that creates an
      entry (SchObjectFactory or Replicate) or moves one must set Location
      itself: the sheet symbol's Location is its top left corner, and the
      distance runs down from it on the left and right sides. Otherwise the
      saved file is right, but until the sheet is reloaded (reload_document)
      the compile connects the entry where it was: a Replicate copy at the
      entry it was copied from, which merges nets. edit_schematic's
      edit_sheet_entry sets it for you.
    - Outside Altium: a script that starts another program (RunApplication),
      reads, writes, lists or deletes files (LoadFromFile, SaveToFile,
      AssignFile, FindFiles, DeleteFile, ...), creates a COM object, declares
      a DLL function or runs another script through a ScriptingSystem process
      is refused before Altium is called. Return data in ResultText and do
      the file work with your own tools. Only the user can lift this, for
      every script, with ALTIUM_MCP_SCRIPT_HOST_ACCESS=1 in the server's
      environment; skip_lint does not. FileExists, and Altium's own opening
      and saving of documents (OpenSchDoc, SaveDoc), are not affected.
    - Never register objects into a library document and never write to shared
      or network library paths. Verify the target document kind first
      (ObjectID 32 = schematic, 33 = symbol library).
    - Copper: add routed tracks with route_track instead of computing segment
      ends here, and run check_routing after moving tracks, vias or parts.

    Recipes for jobs no tool does, read before writing one: {RECIPES}
    List1..3 keep strings, not objects: Objects[j] is no interface, so a
    removal through it does nothing; take the first object again each time.

    For API guidance - interfaces, object models, worked examples - use the
    "altium-script" skill. ensure_altium_script_skill reports whether that
    skill is installed and can install it.

    Args:
        script (str): DelphiScript statements to execute (body only, optionally
            preceded by a var block and functions or procedures).
        timeout_seconds (int): How long to wait for completion (default 120).
        skip_lint (bool): Run even though the known-crash, precedence or
            reserved-word check refused the script. Only for a false positive.
        snapshot (list): Documents to copy before the run, for
            rollback_altium_script. Default: those named in the script's
            strings. [] takes none.

    Returns:
        str: JSON with success, the step log and the script's ResultText; on
             failure Altium's error message and its location in the script,
             the last step reached, and whether the executor was recovered;
             when stuck, altium_windows names what Altium shows.
    """
    logger.info(f"run_altium_script: {len(script.splitlines())} lines")

    if not SANDBOX_PAS.exists():
        return json.dumps({"success": False, "error": f"sandbox template missing: {SANDBOX_PAS}"})

    problem = altium_limit_problem()
    if problem:
        return json.dumps({"success": False, "error": problem})

    split = sandbox.split_var_block(script)
    script_names = sandbox.declared_names(split.decls) + [r.name for r in sandbox.routines(split)]
    problems = (sandbox.check_declarations(split, reserved_words=not skip_lint) + sandbox.check_routines(split)
                + sandbox.check_script(split.body, script_names, split.body_offset)
                + sandbox.externalise_text(script)[2])
    if problems:
        refused = {"success": False, "error": "refused before execution: the script would not compile",
                   "problems": problems, "executor_wedged": False}
        if any("is a reserved word" in p for p in problems):
            refused["note"] = ("Altium was not touched. Pass skip_lint=True only if a name is wrongly "
                               "listed as a reserved word.")
        return json.dumps(refused, indent=2)
    if not sandbox.host_access_allowed():
        problems = sandbox.host_access_problems(script)
        if problems:
            return json.dumps({"success": False,
                               "error": "refused before execution: the script reaches outside Altium "
                                        "(another program, files, a COM object, a DLL or another script)",
                               "problems": problems,
                               "note": "Altium was not touched. skip_lint does not change this. Only the user "
                                       f"can allow it, for every script, by setting {sandbox.HOST_ACCESS_ENV}=1 "
                                       "in the server's environment and restarting it. Do the file work "
                                       "outside the script where you can: return text in ResultText.",
                               "executor_wedged": False}, indent=2)
    warnings = []
    if not skip_lint:
        # The routines come straight before the statements, so one pass keeps
        # the line numbers and counts PreProcess/PostProcess across both
        problems = sandbox.lint_script(split.routines + split.body, split.routines_offset, split.decls,
                                       sandbox.routines(split))
        if problems:
            return json.dumps({"success": False,
                               "error": "refused before execution: the script uses a call known to "
                                        "crash Altium or leaves a document edit open",
                               "problems": problems,
                               "note": "Altium was not touched. Pass skip_lint=True only for a false positive.",
                               "executor_wedged": False}, indent=2)
        warnings = (sandbox.removal_notice_warnings(split.routines + split.body, split.routines_offset)
                    + sandbox.iterator_modify_warnings(split.routines + split.body, split.routines_offset)
                    + sandbox.unmatched_postprocess_warnings(split.routines + split.body))

    problem = await altium_bridge.ensure_paths(need_script=False)
    if problem:
        return json.dumps({"success": False, "error": problem, "executor_wedged": False}, indent=2)

    if await asyncio.to_thread(sandbox.altium_hung):
        return json.dumps({"success": False, "error": ALTIUM_HUNG_ERROR, "executor_wedged": False}, indent=2)

    sb = _sandbox()
    report = {"warnings": warnings} if warnings else {}
    # A script-error dialog left open blocks every new run. Answer it only
    # when a script of ours is stuck; one from the user's own script is theirs.
    if any(d.is_script_error for d in sandbox.altium_dialogs()):
        if not STUCK_MARKER.exists() and altium_bridge.waiting_run() is None:
            return json.dumps({
                "success": False,
                "error": "not run: Altium is showing a script error dialog from a script the MCP "
                         "did not start. Answer or close it in Altium, then retry.",
                "executor_wedged": False}, indent=2)
        kept = altium_bridge.waiting_run()
        if kept is not None and not kept.over and kept.ended(altium_bridge._waiting["hwnd"]):
            # Its box is answered now, and this script may yet not run: keep its error
            box = kept._error_box()
            if box is not None:
                kept.note_error(box)
        report["recovered_before_run"] = await asyncio.to_thread(sb.recover)
        if report["recovered_before_run"]["recovered"]:
            _clear_script_stuck()
    # After the error box: it has choices, and would only be refused here
    refused = await altium_bridge.not_run_behind_messages("run_altium_script")
    if refused:
        return json.dumps({**refused, "executor_wedged": False, **report}, indent=2)

    # The loops stop early enough for the script to finish and its result to
    # arrive before this tool gives up on it
    guard_seconds = max(5, timeout_seconds - 10)
    # As Altium names its open documents, so the template and a rollback find
    # the open copy (with forward slashes or a short name they would not)
    snap_paths = sandbox.unique_paths(sandbox.doc_paths(script) if snapshot is None
                                      else [str(p) for p in snapshot], long_path)
    missing = [p for p in snap_paths if not os.path.isfile(p)]
    if missing:
        return json.dumps({"success": False, "error": "not run: snapshot paths not found",
                           "missing": missing, "executor_wedged": False}, indent=2)
    snap_dir = None
    try:
        files = sb.new_run_files()
        if snap_paths:
            snap_dir = sb.snapshot_dir(files.run_id)
            entries = sandbox.take_snapshot(snap_dir, snap_paths)
            report["snapshot"] = {"run_id": files.run_id, "files": [e["path"] for e in entries],
                                  "rollback": f"rollback_altium_script(run_id='{files.run_id}')"}
        else:
            report["snapshot"] = {"files": [], "note": sandbox.nothing_snapshotted_note(snapshot is not None)}
        unread = sandbox.unresolved_doc_names(script) if snapshot is None else []
        if unread:
            report["snapshot"]["not_snapshotted"] = sandbox.not_snapshotted_note(unread)
        built = sb.write(files, script, guard_seconds, snap_paths)
    except Exception as e:
        return json.dumps({"success": False, "error": f"could not write the run file: {e}"})
    sb.launch(files)
    report["run_file"] = str(files.script)

    run = _ScriptRun(sb, files, built, report, snap_dir, guard_seconds, timeout_seconds)
    left = await run.wait(timeout_seconds)
    if not run.started and not run.over and (left is None or altium_bridge._waiting is not None):
        await run.withdraw()
        if run.withdrawn and left is not None:
            # A message that is not this script's, met while a call is kept
            del report["run_file"]
            return json.dumps({**altium_messages.refusal("run_altium_script", [left]),
                               "executor_wedged": False, **report}, indent=2)
    if run.started:
        altium_bridge.drop_waiting_run()
    if left is not None:
        altium_bridge.keep_waiting(run, left)
        return json.dumps(run.left_open(left), indent=2)
    return json.dumps(await run.result(), indent=2)


def _restore_snapshot_files(snap_dir: Path, entries: List[dict]) -> Tuple[List[str], List[dict]]:
    """Copy each entry's snapshot back over its file: (restored, failed)."""
    restored, failed = [], []
    for e in entries:
        try:
            shutil.copy2(snap_dir / e["copy"], e["path"])
            restored.append(e["path"])
        except OSError as err:
            failed.append({"path": e["path"], "error": str(err)})
    return restored, failed


@_tool()
async def rollback_altium_script(ctx: Context, run_id: str, discard_unsaved: bool = False) -> str:
    """
    Undo a run_altium_script run by restoring the documents it snapshotted.

    Each document is closed in Altium without saving (dropping whatever the
    script changed there), its copy from before the run is put back on disk,
    and the documents that were open are opened again.

    Refused, so that no work is lost:
    - a document changed on disk since the run ended (saved later by the
      user or by another run): restoring would overwrite that work. The
      snapshot copies are listed so they can be restored by hand.
    - a document that had unsaved changes in Altium before the run: those
      changes were never on disk, so closing it would lose them.
    - a document with unsaved changes in Altium now, including one the
      script itself left unsaved: the user may have kept editing it since,
      and closing it would lose those edits with the script's.
    - a project with other open documents that have unsaved changes: closing
      the project would ask to save them. Save or close them first.
    Pass discard_unsaved=True to restore the documents with unsaved changes
    anyway; files changed on disk and projects are always refused.

    When Altium is not running, nothing can be open or unsaved: the files are
    restored straight after the on-disk check, without starting Altium.

    Args:
        run_id (str): The "snapshot" run_id from run_altium_script's result,
            or from edit_schematic's when it saved.
        discard_unsaved (bool): Also restore documents with unsaved changes
            in Altium, losing those changes.

    Returns:
        str: JSON with the restored documents and which were reopened.
    """
    sb = _sandbox()
    snap_dir = sb.snapshot_dir(run_id)
    entries = sandbox.read_manifest(snap_dir) if snap_dir else None
    if not entries:
        return json.dumps({"success": False, "error": f"no snapshot for run '{run_id}' (only the "
                                                      f"{sb.keep_runs} newest are kept)"})
    copies = {e["path"]: str(snap_dir / e["copy"]) for e in entries}
    changed = sandbox.changed_since_run(entries)
    if changed:
        return json.dumps({
            "success": False,
            "error": "not rolled back: these files changed on disk since the run ended (saved by "
                     "the user or by another run), or the run's end was not recorded; restoring "
                     "them would lose that work",
            "changed_since_run": changed,
            "snapshot_copies": {p: copies[p] for p in changed},
            "note": "Nothing was touched. Copy a snapshot back by hand if it is still wanted."}, indent=2)
    if not altium_bridge._altium_running():
        # Nothing is open, so nothing unsaved can be lost and nothing needs
        # closing; starting Altium only to ask would take half a minute
        restored, failed = _restore_snapshot_files(snap_dir, entries)
        sb.prune()
        return json.dumps({"success": not failed, "restored": restored, "failed": failed,
                           "reopened": [], "note": "Altium was not running; the files were restored "
                                                   "on disk without starting it."}, indent=2)
    unsaved = [e["path"] for e in entries if e.get("state_before") == "unsaved"]
    if unsaved and not discard_unsaved:
        return json.dumps({
            "success": False,
            "error": "not rolled back: these documents had unsaved changes in Altium before the run, "
                     "which the snapshot does not hold; closing them would lose those changes",
            "unsaved_before_run": unsaved,
            "note": "Pass discard_unsaved=True to restore the files on disk anyway."}, indent=2)

    problem = altium_limit_problem() or await altium_bridge.ensure_paths(need_script=False)
    if problem:
        return json.dumps({"success": False, "error": problem})
    if await asyncio.to_thread(sandbox.altium_hung):
        return json.dumps({"success": False, "error": ALTIUM_HUNG_ERROR})
    if any(d.is_script_error for d in sandbox.altium_dialogs()):
        return json.dumps({"success": False, "error": "not run: Altium is showing a script error "
                                                      "dialog. Answer or close it, then retry."})

    await altium_bridge.capture_over()
    paths = [e["path"] for e in entries]
    # Dialogs the helpers closed (a Save prompt would otherwise hang them)
    dialogs = []
    # The state now: the user may have edited a document since the run
    text = await asyncio.to_thread(sb.run_quick, sandbox.state_script(paths), 30.0, dialogs)
    if text is None:
        return json.dumps({"success": False, "error": "Altium did not report the documents' state; "
                                                      "nothing was restored", "dialogs_closed": dialogs})
    now, children = sandbox.parse_states(text)
    # Any unsaved document, also one the run left unsaved: the user may have
    # kept editing it, and the end-of-run state cannot tell those edits apart
    unsaved_now = [e["path"] for e in entries if now.get(e["path"].lower()) == "unsaved"]
    busy_projects = {p: docs for p, docs in children.items() if docs}
    if busy_projects:
        return json.dumps({
            "success": False,
            "error": "not rolled back: closing these projects would ask to save other documents of "
                     "theirs that have unsaved changes",
            "projects": busy_projects,
            "note": "Save or close those documents in Altium, then retry."}, indent=2)
    if unsaved_now and not discard_unsaved:
        left_by_run = [e["path"] for e in entries if e["path"] in unsaved_now
                       and e.get("state_after") == "unsaved"]
        refused = {
            "success": False,
            "error": "not rolled back: these documents have unsaved changes in Altium; closing them "
                     "would lose those changes, which may include edits made after the run",
            "unsaved_now": unsaved_now,
            "note": "Pass discard_unsaved=True to drop those changes and restore the files anyway."}
        if left_by_run:
            refused["left_unsaved_by_run"] = left_by_run
        return json.dumps(refused, indent=2)

    closed = await asyncio.to_thread(sb.run_quick, sandbox.close_script(paths), 30.0, dialogs)
    if closed is None:
        return json.dumps({"success": False, "error": "Altium did not close the documents; nothing "
                                                      "was restored", "dialogs_closed": dialogs})
    status, names = {}, {}
    for ln in closed.splitlines():
        kind, path, name = (ln.split("|", 2) + ["", ""])[:3]
        status[path.lower()] = kind
        names[path.lower()] = name or path
    # Still open in Altium (a prompt was cancelled): restoring the file under
    # it would leave Altium's copy out of step with the disk
    still_open = [e["path"] for e in entries if status.get(e["path"].lower()) not in ("open", "closed")]
    restored, failed = _restore_snapshot_files(snap_dir, [e for e in entries if e["path"] not in still_open])
    was_open = [e["path"] for e in entries if status.get(e["path"].lower()) == "open"]
    # Projects first: a sheet opened before its project lands in Free Documents
    # Reopened under the name Altium had for them, not the snapshot's spelling
    reopen = sorted([names[p.lower()] for p in was_open if p in restored],
                    key=lambda p: not p.lower().endswith(".prjpcb"))
    reopened = None
    if reopen:
        reopened = await asyncio.to_thread(sb.run_quick, sandbox.reopen_script(reopen), 30.0,
                                           dialogs) is not None
    sb.prune()
    report = {"success": not failed and not still_open, "restored": restored, "failed": failed,
              "reopened": reopen if reopened else []}
    if still_open:
        report["not_restored_still_open"] = still_open
        report["note"] = "Altium did not close these, so their files were left as they are."
    if reopen and not reopened:
        report["reopen_error"] = "Altium did not reopen them; open them by hand"
    if dialogs:
        report["dialogs_closed"] = dialogs
    return json.dumps(report, indent=2)

@_tool()
async def ensure_altium_script_skill(ctx: Context, install: bool = False) -> str:
    """
    Check whether the "altium-script" skill is installed, and optionally
    install it.

    That skill documents the Altium DelphiScript API - interfaces, object
    models, worked examples, conventions, and how to discover undocumented
    processes - and is the reference to consult before writing scripts for
    run_altium_script or debugging Altium API calls.

    Source: https://github.com/coffeenmusic/altium-scripts-skill

    Installing writes into the user's skills directory, so it only happens when
    install=True is passed explicitly. Skills load at client startup, so a
    newly installed skill becomes available after restarting the client.

    Args:
        install (bool): Install the skill if missing (requires git on PATH).

    Returns:
        str: JSON with installed (bool), the path checked, and the next step.
    """
    skill_dir = Path.home() / ".claude" / "skills" / "altium-script"
    repo = "https://github.com/coffeenmusic/altium-scripts-skill"

    if (skill_dir / "SKILL.md").exists():
        return json.dumps({"installed": True, "path": str(skill_dir),
                           "note": "Use the altium-script skill for API guidance."},
                          indent=2)

    if not install:
        return json.dumps({
            "installed": False,
            "path": str(skill_dir),
            "source": repo,
            "next_step": "Call again with install=true to clone it, or install manually "
                         "into the path above."}, indent=2)

    try:
        skill_dir.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(["git", "clone", "--depth", "1", repo, str(skill_dir)],
                              capture_output=True, text=True, timeout=300)
        if proc.returncode != 0:
            return json.dumps({
                "installed": False, "path": str(skill_dir),
                "error": (proc.stderr or proc.stdout)[:400],
                "hint": f"Requires git on PATH; otherwise download {repo} and extract "
                        "to the path above."}, indent=2)
        return json.dumps({"installed": True, "path": str(skill_dir), "source": repo,
                           "next_step": "Restart the client so the skill is loaded."},
                          indent=2)
    except Exception as e:
        return json.dumps({"installed": False, "path": str(skill_dir),
                           "error": str(e)[:300]}, indent=2)


def library_inventory_json(result: dict, list_key: str) -> str:
    """A library inventory (A57) as compact JSON, one entry a line: indented,
    the keys and spaces of a few hundred entries cost more than their names."""
    entries = result.get(list_key)
    if not isinstance(entries, list):
        return json.dumps(result, indent=2)
    head = json.dumps({k: v for k, v in result.items() if k != list_key}, separators=(",", ":"))[:-1]
    if head != "{":
        head += ","
    body = ",\n".join(json.dumps(e, separators=(",", ":")) for e in entries)
    return f'{head}"{list_key}":[\n{body}\n]}}'


@_tool(read_only=True)
async def get_footprint_primitives(ctx: Context, library_path: str = "", footprint_name: str = "") -> str:
    """
    Read the primitives of footprints in a PCB library (.PcbLib).

    Modes:
    - footprint_name omitted: inventory, each footprint's name,
      description and pad count
    - footprint_name given (exact, case-insensitive; several
      comma-separated dump each into footprints, not_found listing the
      rest): full geometry dump -
      pads (position, rotation, layer, sizes/shape per stack, hole size/
      type/width/rotation, plating, paste_mode/paste_expansion,
      mask_mode/mask_expansion, locked), tracks, arcs, fills, texts
      (a text with a justification set carries "justification", and its
      x and y are then that point of the text, as the Properties panel
      shows them and as the TEXT record of create_footprints_batch takes
      them), regions (outline vertices). Coordinates in mils relative to the
      footprint origin (also for the footprint shown in the editor, which
      Altium holds offset by the library origin); shapes and hole types as
      raw Altium enum ints; layers as names. 3D component bodies are listed
      apart in bodies_3d, not among the primitives, so the
      create_footprints_batch round-trip is unchanged: model_file,
      model_embedded, model_x/model_y (offset from the footprint origin),
      standoff_height and overall_height (mils), layer, and
      rotation_x/y/z (degrees) and model_z_offset (mils). The rotations and
      offset come from the saved library file (Altium's script API cannot
      return them); "placement" says so, and they are null for a body that
      is not saved yet.
    - footprint_name "*": full dump of every footprint

    Use as the reference when recreating or validating footprints, and to
    survey what a library requires.

    Args:
        library_path (str, optional): Full path to the .PcbLib. Omit to use
            the currently focused PCB library (an already-open library is
            only focused, never reloaded).
        footprint_name (str, optional): Exact footprint name, several
            comma-separated, or "*".

    Returns:
        str: JSON - inventory: {library_name, footprint_count, footprints:
             [{name, description, pads}]}; dump: primitives and
             bodies_3d per footprint
    """
    logger.info(f"Getting footprint primitives (library={library_path}, footprint={footprint_name})")

    response = await altium_bridge.execute_command(
        "get_footprint_primitives",
        {"library_path": library_path, "footprint_name": footprint_name}
    )

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        return json.dumps({"success": False, "error": f"Failed to get footprint primitives: {error_msg}"})

    result = response.get("result", {})
    if isinstance(result, str):
        try:
            result = json.loads(result)
        except ValueError:
            return result
    if isinstance(result, dict):
        pcblib_file.add_body_placements(result)
        pcblib_file.tidy_dump(result)
        if not footprint_name:
            return library_inventory_json(result, "footprints")
    return json.dumps(result, indent=2)

@_tool()
async def create_footprints_batch(ctx: Context, spec_file: str) -> str:
    """
    Create many PCB footprints in a single Altium script run.

    The batch equivalent of create_pcb_footprint with far broader coverage:
    through-hole and SMD pads (full pad stack, holes, slots, plating,
    rotation), tracks, arcs, fills, texts, and regions on any layer.
    Verified by exact round-trips of complete production footprint
    libraries. Prefer this for bulk imports/migrations; use
    get_footprint_primitives on an existing footprint to learn the exact
    field conventions.

    Args:
        spec_file (str): Path to a plain-text spec file, one record per line
            (coords in mils, layers as names, shapes/hole types as raw
            Altium enum ints, booleans as 1/0):
            FPLIB|<path to .PcbLib>   (optional first line: opens/focuses)
            FOOTPRINT|<name>|<description>
            EDITFOOTPRINT|<name>      add MODEL3D records to an existing
                                      footprint (never creates one; other
                                      records under it are reported and
                                      ignored)
            PAD|name|x|y|rot|layer|plated|hole_size|hole_type|hole_width|hole_rot|top_x|top_y|top_shape[|corner_pct[|mode|mid_x|mid_y|mid_shape|bot_x|bot_y|bot_shape[|paste_mode|paste_expansion|mask_mode|mask_expansion]]]
                Leave a field empty to skip it and still give a later one.
                paste_mode/mask_mode are TMaskExpansionMode ints: 1 rule,
                2 manual (with the expansion in mils). 0 (no mask) cannot
                be set on a pad by script and is reported as a problem.
                Omitted: rule. Every pad the tool creates is locked.
            TRACK|x1|y1|x2|y2|width|layer
            ARC|cx|cy|radius|start_angle|end_angle|width|layer
            FILL|x1|y1|x2|y2|rotation|layer
            TEXT|x|y|size|width|rotation|layer|mirror|ttf|text[|justification]
                justification (optional): the point of the text that sits
                at x|y, as the Properties panel shows it - bottom_left,
                bottom_center, bottom_right, center_left, center,
                center_right, top_left, top_center or top_right. Omitted:
                x|y is the text's bottom-left corner with no justification
                set, as before. The text itself cannot contain "|".
            REGION|layer|kind|x1|y1|x2|y2|...
            MODEL3D|<STEP file>|<layer>|<rot_x>|<rot_y>|<rot_z>|<z_offset>[|<x>|<y>[|<embed 1/0>]]
                add a 3D body from a STEP file: rotations in degrees,
                z_offset (model height above the board) and x|y (offset
                from the footprint origin, 0 if left out) in mils,
                embedded in the library unless embed is 0. A file with
                no 3D shape in it is not added and is listed in
                problems. Read the result back with
                get_footprint_primitives (bodies_3d); its rotations and
                z offset appear only once the library is saved.
            A layer is Altium's name for it ("Top Overlay", "Multi Layer",
            "Mechanical Layer 13", as get_footprint_primitives reports
            them), the name the editor shows for a mechanical layer
            ("Mechanical 13"), or the name the library gave one ("Top
            Courtyard"). A record whose layer is none of these is left
            out and listed in problems.

    The library is left modified and unsaved; the user saves it.

    Returns:
        str: JSON with created and edited counts, models_added,
             primitive_errors, failed names and problems (e.g. a missing
             model file, an unknown layer name (nothing made for that
             line), mask mode 0, an unknown text justification, a
             record EDITFOOTPRINT ignores)
    """
    logger.info(f"Creating footprints batch from {spec_file}")

    response = await altium_bridge.execute_command(
        "create_footprints_batch",
        {"spec_file": spec_file}
    )

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        return json.dumps({"success": False, "error": f"Failed batch footprint creation: {error_msg}"})

    result = response.get("result", {})
    return json.dumps(result, indent=2) if not isinstance(result, str) else result


# Altium's Make PCB Library is one call that reports no progress: about 20 s
# for a board of 115 components; a large board takes longer
MAKE_PCBLIB_TIMEOUT = 900


@_tool()
async def make_pcblib_from_board(ctx: Context, board_path: str, library_path: str,
                                 footprints: list = None) -> str:
    """
    Make a PCB library (.PcbLib) of the footprints on a board, as Altium's
    Design > Make PCB Library does, and save it at library_path.

    Altium's own command (PCB:BuildPCBLibrary) does the work, hidden and
    without adding the library to the project: every primitive kind and 3D
    body of each component's footprint is copied as Altium copies it. One
    footprint per pattern; when components of one pattern differ, Altium
    writes the second as "<pattern>_2" (and so on), and it comes with its
    pattern. The saved file is opened again by Altium and read back: the
    result lists what the file holds, and compares it with the board.

    The board and its project are left as found: a board that was not open
    is opened for the call and closed again, an open one keeps its
    unsaved-changes flag, the document that was in front is in front again,
    the library is closed once saved, and nothing is written beside the
    board.

    Refused, nothing written: a file already at library_path (nothing is
    overwritten), a library_path that is open in Altium, a board not found,
    a name in footprints that is not a pattern of the board.

    Args:
        board_path (str): Full path of the .PcbDoc.
        library_path (str): Full path of the .PcbLib to write; its folder is
            made when missing.
        footprints (list, optional): Pattern names to keep (any case), each
            with Altium's "_<n>" variants of it. Omitted: all.

    Returns:
        str: JSON with library_path, footprint_count, footprints [{name,
             pads, primitives, pattern (only when the name differs from it)}]
             as read back from the saved file, board_patterns and
             board_components in scope, not_written (patterns in scope with
             no footprint in the file), problems (anything that does not
             agree with the board: a pattern not written, a pad count or a
             description no component of the pattern has; success is false
             when there is one, the file then kept), board_was_open, board_modified,
             removed_by_filter (footprints left out by footprints).
    """
    import board_library

    board_path = long_path(board_path or "")
    if not board_path or os.path.splitext(board_path)[1].lower() != ".pcbdoc":
        return json.dumps({"success": False, "error": "board_path must be the full path of a .PcbDoc"})
    if not os.path.isfile(board_path):
        return json.dumps({"success": False, "error": f"Board not found: {board_path}"})
    library_path, error = _new_document_path(library_path, (".pcblib",))
    if error:
        return json.dumps({"success": False, "error": error})
    wanted = []
    for name in footprints or []:
        if not isinstance(name, str) or not name.strip():
            return json.dumps({"success": False, "error": "footprints must be a list of pattern names"})
        wanted.append(name.strip())

    reply, error = await _bridge_json("make_pcblib_from_board", {
        "source_board": board_path, "library_path": library_path, "footprints": wanted},
        timeout=MAKE_PCBLIB_TIMEOUT)
    if error:
        return json.dumps({"success": False, "error": error,
                           "library_written": os.path.isfile(library_path)})
    result = board_library.summarise(reply, wanted)
    if result["problems"]:
        return json.dumps({"success": False,
                           "error": f"The library was saved at {library_path}, but it does not agree with "
                                    "the board: " + "; ".join(result["problems"][:10]),
                           **result}, indent=2)
    return json.dumps({"success": True, **result}, indent=2)


MUTATING_COMMANDS.add("make_pcblib_from_board")


@contextlib.contextmanager
def _call_files(*prefixes):
    """A file in the exchange folder for each prefix, under a name of this
    call's own, removed after. Under one fixed name, of two sessions calling
    at once one built from, or was answered with, the other's (A85)."""
    paths = []
    try:
        for prefix in prefixes:
            fd, path = tempfile.mkstemp(prefix=prefix, suffix=".txt", dir=EXCHANGE_DIR)
            os.close(fd)
            paths.append(path)
        yield paths
    finally:
        for path in paths:
            try:
                os.remove(path)
            except OSError:
                pass


@_tool()
async def build_schematic(ctx: Context, parts: list = None, wires: list = None,
                          junctions: list = None, net_labels: list = None,
                          power_ports: list = None, notes: list = None,
                          project_path: str = None, sheet_path: str = None,
                          spec_file: str = "") -> str:
    """
    Build a wired schematic on a NEW sheet from a circuit description.

    Without project_path the sheet is a new, unsaved free document. With
    project_path and sheet_path it is saved at sheet_path and added to that
    project (as add_project_document does), the project file saved.

    READ dev/SCHEMATIC_CONVENTIONS.md BEFORE CALLING. This tool places exactly
    what it is given; it does not lay out or correct spacing. The conventions
    file records the drafting rules that make the result readable, each one
    learned by getting it wrong. The ones that most often produce a plausible
    but wrong sheet:

      * A pin's connection point is NOT Pin.Location - it is PinLength further
        along the pin. Do not guess coordinates. Call with parts only first,
        read the returned pin_map, then call again with wires routed from those
        measured coordinates.
      * Never run a riser in a pin's connection column; it drives through every
        pin sharing that column.
      * Give a shunt part one grid of wire between its pin and the node it taps,
        rather than putting the junction on the pin.
      * A net label that does not TOUCH its wire names nothing.
      * A shunt part occupies the band below its rail. Do not route another net
        through that band - the wire will pass through the symbol body.
      * A ground port reaches 200 mil below its point, 300 with its net name
        (show_net_name true). Keep wires out of that band.

    Once the sheet is saved, run check_schematic on it and fix what it finds.

    Args:
        parts: component dicts. Required keys: designator, symbol_library
            (full path of a .SchLib or an .IntLib file; get_installed_libraries
            lists the libraries Altium has installed), symbol (the library
            reference), x, y (mils). Optional: design_item_id, orientation
            (0-3), mirror (0/1; rotated first, then mirrored in x), comment,
            description, footprint (a PCB
            footprint model name: the part's only current footprint, the
            library's own mark moved to it), parameters ({name: value}), part
            (of a multi-part symbol: "B" or 2; A when not given; one entry per
            part, the designator repeated; the same part twice is refused
            unless the designator ends in "?").
            A part from an .IntLib is placed by Altium as from its Components
            panel: linked to the library by its Design Item ID (the library
            reference unless design_item_id is given), with the footprints
            and other models the library holds.
        wires: each a flat list of alternating x,y in mils, e.g.
            [3900, 3000, 5300, 3000, 5300, 4900] - two segments, three points.
        junctions: [{"x":..,"y":..}] - only where 3+ branches actually meet.
        net_labels: [{"x":..,"y":..,"orientation":0,"text":"LED+"}] - the
            coordinate must lie on a wire.
        power_ports: [{"x":..,"y":..,"orientation":3,"style":5,"text":"GND",
            "show_net_name":false}]. Harvest style/orientation from an existing
            sheet rather than guessing: 5 = digital ground, 2 = supply bar.
        notes: [{"x":..,"y":..,"text":".."}] free text.
        project_path: full path of an existing .PrjPcb to add the sheet to
            (create one with create_project). Needs sheet_path.
        sheet_path: full path the sheet is saved at, a .SchDoc that does not
            exist yet. Only with project_path.
        spec_file: full path of a JSON file holding any of the arguments
            above, as inline (parts is required, here or there). One given
            in both places is refused.

        All coordinates are mils and keep their fractions, so a metric sheet
        can be drawn exactly (1 mm = 39.3700787 mil). The pin_map has the
        same precision: route from its values unrounded, or a wire ends up
        a few microns out of level and turns diagonal when its part moves.

    Returns:
        JSON with sheet (the path saved, or the unsaved name), counts and
        detached_from (the focused project Altium had put the new sheet in,
        taken out again, the project left as found); without wires pin_map,
        {designator: {pin number ("#2" on a repeat): {name, x, y}}}, each
        placed pin's connection point; with wires pin_counts and
        pin_map_file. warnings lists the parts of a symbol not placed.
        With project_path also sheet_path and project: add_project_document's
        result (the project's documents read back from Altium, and whether
        the saved project file lists the sheet). A sheet with missing parts
        is not saved: it stays a free document (sheet), with success false,
        error, missing_parts and no pin map.
    """
    import sch_edit

    args, error = spec_args.resolve(spec_file, build_schematic, dict(
        parts=parts, wires=wires, junctions=junctions, net_labels=net_labels,
        power_ports=power_ports, notes=notes, project_path=project_path, sheet_path=sheet_path),
        required=("parts",))
    if error:
        return json.dumps({"success": False, "error": error})
    parts, wires, junctions, net_labels, power_ports, notes, project_path, sheet_path = args.values()
    logger.info(f"Building schematic: {len(parts)} parts")

    if bool(project_path) != bool(sheet_path):
        return json.dumps({"success": False,
                           "error": "project_path and sheet_path go together: the sheet is saved at "
                                    "sheet_path and added to the project; give both, or neither for "
                                    "an unsaved free sheet"})
    if project_path:
        project_path, error = _project_path(project_path)
        if not error:
            sheet_path, error = _new_document_path(sheet_path, (".schdoc",))
        if error:
            return json.dumps({"success": False, "error": error})

    # The spec carries Altium coords (10000 per mil). Whole mils missed a
    # metric grid by up to half a mil, and a wire that far out of level turns
    # diagonal when its part is dragged.
    def c(v):
        return str(int(round(float(v) * 10000)))

    lines = []
    given, twice = set(), []
    for p in parts:
        for key in ("designator", "symbol_library", "symbol", "x", "y"):
            if key not in p:
                return json.dumps({"success": False,
                                   "error": f"part missing required key '{key}': {p}"})
        try:
            part = sch_edit.part_number(p.get("part")) or 1
        except sch_edit.OpError as e:
            return json.dumps({"success": False, "error": f"{p['designator']}: {e}"})
        # One not numbered yet ("R?") may repeat (A85)
        designator = str(p["designator"])
        if not designator.endswith("?"):
            key = (designator.upper(), part)
            if key in given:
                letter = chr(64 + part) if part <= 26 else str(part)
                name = designator.upper() + (f" part {letter}" if part > 1 else "")
                if name not in twice:
                    twice.append(name)
            given.add(key)
        lines.append("PART|{}|{}|{}|{}|{}|{}|{}|{}|{}".format(
            p["designator"], p["symbol_library"], p["symbol"],
            p.get("design_item_id", ""), c(p["x"]), c(p["y"]),
            int(p.get("orientation", 0)), 1 if p.get("mirror") else 0, part))
        if p.get("comment"):
            lines.append(f"COMMENT|{p['comment']}")
        if p.get("footprint"):
            lines.append(f"FOOTPRINT|{p['footprint']}")
        if p.get("description"):
            lines.append(f"DESCRIPTION|{p['description']}")
        for name, val in (p.get("parameters") or {}).items():
            lines.append(f"PARAM|{name}|{val}")

    if twice:
        return json.dumps({"success": False,
                           "error": "Nothing was built: given more than once: " + ", ".join(twice) +
                                    ". Give each part of a designator once; only one not numbered "
                                    "yet (R?) may repeat."})

    # Asked to open a path that does not exist Altium creates an empty
    # library of that name instead - which used to give an empty sheet
    # reported as success (issue #19)
    for lib in sorted({str(p["symbol_library"]) for p in parts}):
        if not lib.lower().endswith((".schlib", ".intlib")) or not os.path.isfile(lib):
            return json.dumps({"success": False,
                               "error": "symbol_library must be the full path of an existing "
                                        f".SchLib or .IntLib file: {lib}"})

    for route in (wires or []):
        if len(route) < 4 or len(route) % 2:
            return json.dumps({"success": False,
                               "error": f"wire needs an even count of >=4 coords: {route}"})
        lines.append("WIRE|" + "|".join(c(v) for v in route))
    for j in (junctions or []):
        lines.append(f"JUNCTION|{c(j['x'])}|{c(j['y'])}")
    for n in (net_labels or []):
        lines.append("NETLABEL|{}|{}|{}|{}".format(
            c(n["x"]), c(n["y"]), int(n.get("orientation", 0)), n["text"]))
    for pw in (power_ports or []):
        lines.append("POWER|{}|{}|{}|{}|{}|{}".format(
            c(pw["x"]), c(pw["y"]), int(pw.get("orientation", 3)),
            int(pw.get("style", 5)), pw["text"],
            1 if pw.get("show_net_name") else 0))
    for nt in (notes or []):
        lines.append(f"NOTE|{c(nt['x'])}|{c(nt['y'])}|{nt['text']}")

    with _call_files("circuit_spec_", "pin_map_") as (spec_path, pin_map_path):
        # Part descriptions carry characters that are not plain ASCII
        write_altium_text(spec_path, "\n".join(lines) + "\n")
        response = await altium_bridge.execute_command(
            "build_circuit", {"spec_file": spec_path, "pin_map_file": pin_map_path})
        result = response.get("result", {})
        if not response.get("success", False):
            # A build with parts missing is answered as its fields (A85): no
            # pin map, the sheet is built again anyway
            if isinstance(result, dict) and "missing_parts" in result:
                return json.dumps(result, separators=(",", ":"))
            return json.dumps({"success": False,
                               "error": response.get("error", "unknown error")})
        # The measured pin map, empty when the script wrote none
        pins = pin_map.parse(read_altium_text(pin_map_path))

    if isinstance(result, str):
        try:
            result = json.loads(result)
        except ValueError:
            return result

    built_sheet = result.get("sheet", "")
    if project_path:
        added = await _add_to_project(project_path, sheet_path, source_document=result.get("sheet", ""))
        result["sheet_path"] = sheet_path
        result["project"] = added
        # One detached_from, whichever of the two calls took the sheet out
        detached = added.pop("detached_from", "")
        if detached:
            result["detached_from"] = detached
        if added.get("success"):
            built_sheet = result["sheet"] = sheet_path
            # Taken out of the target and added to it again: not detached (A80)
            import project_setup
            if project_setup.same_path(result.get("detached_from") or "", project_path):
                result.pop("detached_from", None)
        else:
            result["success"] = False
            result["error"] = f"The sheet was built but not saved into the project: {added.get('error')}"

    # A call with wires has its coordinates already: it gets the map as a file
    path = error = ""
    if wires:
        path, error = pin_map.write(_data_dir() / "pin_maps", built_sheet, pins)
    if path:
        result["pin_counts"] = pin_map.counts(pins)
        result["pin_map_file"] = path
    else:
        # The pin read, or the file could not be written: the map itself
        if error:
            result["pin_map_file_error"] = error
        result["pin_map"] = pins
        result["pin_map_note"] = ("Absolute electrical connection points. Route "
                                  "wires from these, not from predicted offsets.")
    # Not indented: indented, the map takes nearly twice the characters
    return json.dumps(result, separators=(",", ":"))

async def _schematic_pins(sheet_path: str, designators=None):
    """The sheet's placed pins from Altium (internal units), or (None, error)."""
    result, error = await _bridge_json("get_schematic_pins", {
        "sheet_path": sheet_path,
        "designators": "|" + "|".join(designators) + "|" if designators else ""})
    if result is None:
        return None, error
    pins = result.get("pins", [])
    # Some libraries pad pin numbers and names with spaces ("B4   "): a
    # reference such as "U1.B4" must still find the pin
    for p in pins:
        for key in ("pin", "name", "designator"):
            if isinstance(p.get(key), str):
                p[key] = p[key].strip()
    return pins, ""

@_tool(read_only=True)
async def get_schematic_pins(ctx: Context, sheet_path: str, designators: list = None, unit: str = "mil") -> str:
    """
    The pins of a schematic sheet's parts, live from Altium: each pin's
    connection point (the outer end, where a wire must end), number, name,
    electrical type and whether it is hidden. Only the part and display mode
    each component shows are listed. Unsaved changes in Altium are seen.

    Args:
        sheet_path (str): Full path of the .SchDoc; opened if not open.
        designators (list): Only these components; empty for all.
        unit (str): "mil" (default) or "mm" for the coordinates.

    Returns:
        str: JSON with the pins: designator, part, pin, name, x, y,
             electrical, hidden.
    """
    import sch_edit

    sheet_path = long_path(sheet_path)
    if unit not in sch_edit.COORD_PER:
        return json.dumps({"success": False, "error": "unit is mil or mm"})
    if designators and any("|" in str(d) for d in designators):
        return json.dumps({"success": False, "error": "a designator cannot contain '|'"})
    pins, error = await _schematic_pins(sheet_path, [str(d).strip().upper() for d in designators or []])
    if pins is None:
        return json.dumps({"success": False, "error": error})
    scale = sch_edit.COORD_PER[unit]
    for p in pins:
        p["x"], p["y"] = round(p["x"] / scale, 4), round(p["y"] / scale, 4)
    return json.dumps({"success": True, "unit": unit, "count": len(pins), "pins": pins}, indent=2)

@_tool()
async def edit_schematic(ctx: Context, sheet_path: str = None, operations: list = None, unit: str = None,
                         save: bool = None, spec_file: str = "") -> str:
    """
    Change an existing schematic sheet: move, rotate, delete or place parts,
    set footprints and parameters, move designators and parameter text, add
    wires, net labels, power ports, junctions and no-ERC markers, and delete
    objects.

    The whole edit is one undo step in Altium (Ctrl+Z takes it all back),
    and the user's own edits stay undoable. Operations run in order; one
    that fails is reported in "errors" and the rest still run.

    Coordinates are absolute sheet coordinates, Altium's origin at the
    bottom left, in `unit` ("mil" or "mm"). check_schematic reports
    positions and suggestions in the sheet's own unit (mm for a metric
    grid), so pass the same unit to apply its suggestions directly.

    Operations, each a dict with "op":
      move_component    designator, [part], [x, y], [rotation 0/90/180/270],
                        [mirror true/false]. x, y is the part's origin. Here and
                        in place_component: rotated first, then mirrored in x.
      delete_component  designator, [part]
      replace_component designator, item (a workspace item revision, e.g.
                        CMP-0001-1), [workspace] (the workspace library's
                        name; default: the old part's library name),
                        [library] (the full path of a .SchLib file: item
                        is then the name of a symbol in it, and no
                        workspace is needed), [keep_pin] (pin number),
                        [dry_run]. Replaces the
                        part as Altium's Replace Component does: the new
                        part keeps the old one's unique ID (its link to
                        the board and to variants), designator, place,
                        rotation and mirroring; its designator, comment,
                        and the parameters the old part had under the
                        same names, take the old texts' place, direction,
                        justification and visibility. The parameters'
                        values, the comment text and the footprints are
                        the item's own.
                        Pins are matched by number; different pin numbers,
                        or (on an unmirrored part) a pin that would point
                        another way, are refused before anything changes.
                        A unique ID Altium does not keep, and a mirrored
                        part that does not come out as before, are only
                        reported in "warnings": a board update then links
                        the part by its designator (Automatically Create
                        Component Links); check the board part and its
                        variant entries afterwards. keep_pin keeps that pin's
                        connection point where it was. Wire ends at the
                        other pins follow them when the wire ends there
                        and runs in the direction of the move; the others
                        are listed in wires_not_moved, with a warning. A
                        pin that lands on its old wire keeps its net: the
                        stub under it is taken off (wires_removed), or the
                        wire kept, with the reason (wires_kept).
                        Reported in "details": old and new item, old and
                        new comment, old_footprint and new_footprint (the
                        current footprint model of each part as Altium
                        reports it; an item with several footprint models
                        lists them all in new_footprints, and which one the
                        board keeps is decided by Design > Update PCB, so
                        check it there), the unique ID old/new/kept,
                        changed pins before and after (the rest are
                        pins_unchanged), changed pin_spacing, the wires,
                        overlapping_texts (a comment over a parameter)
                        and their shown_texts. Empty lists are left out.
                        dry_run loads the item and reports, the sheet
                        unchanged; if mirrored, its wire lists are null
                        (positions_final false). Single-part
                        parts only. Check the result with compare_netlist
                        (it compiles unsaved edits too); render_sheet
                        reads the saved file, so it shows the result
                        only once the sheet is saved
      place_component   library (.SchLib or .IntLib path), symbol,
                        designator, x, y, [part], [rotation], [mirror],
                        [comment] (an .IntLib part is linked to its library by
                        its Design Item ID and carries the library's models;
                        a .SchLib part's footprints are linked to the
                        .PcbLib beside it that holds them).
                        For a part from a database library, dblib (.DbLib
                        path) and part_number (its key), [table], in place of
                        library and symbol: the row gives the symbol,
                        footprints, description and parameters, and the part
                        is linked to the DbLib as when Altium places it.
                        An Excel table is read directly; an Access or
                        other database is asked for the row with a
                        read-only SELECT through the Windows database
                        provider the DbLib names
      set_footprint     designator, footprint, library (a .PcbLib holding
                        it): every part of it gets that footprint as its
                        only current one, linked to that library
      set_parameter     designator, name, value, [part], [visible]
                        (creates the parameter when missing)
      move_text         designator, name ("Designator", "Comment" or a
                        parameter), [part], [x, y], [justification 0-8:
                        bottom-left, bottom-centre, bottom-right, middle-left,
                        ..., top-right], [orientation 0-3], [visible]
      add_wire          points [[x, y] or "U20.VCC", ...]: a point may name
                        a pin, by number ("U20.3") or name ("U20.VCC")
      add_net_label     x, y (on a wire), text, [orientation], [justification]
      add_power_port    x, y, text, [style: bar, arrow, circle, wave,
                        power_ground, signal_ground, earth], [orientation
                        0-3, default 1 = up], [show_net_name]: the net name
                        shows unless it is false
      add_junction      x, y, [color: '#RRGGBB'; default is the
                        preference for manual junctions, dark red as
                        Altium ships; '#000080' is the navy of
                        automatic junctions]
      add_no_erc        x, y (the marker suppresses every violation at
                        that point)
      add_port          x, y (its left end, or bottom end when vertical),
                        name, [io_type: unspecified, output, input,
                        bidirectional], [style: right (default), left,
                        left_right, none, and vertical: top, bottom,
                        top_bottom, none_vertical], [width]:
                        a width turns auto size off, so the port keeps its
                        length and stays on its wire when renamed
      edit_sheet_symbol sheet (its sheet name, or file name if unique),
                        [x, y] (top left; entries and texts move along),
                        [width, height], [fill_color, border_color]
                        ("#RRGGBB"), [line_width smallest/small/medium/
                        large], [name_x, name_y], [file_x, file_y] (where
                        the sheet name and file name texts sit). A size
                        that would leave an entry outside is refused; on a
                        resize the right and bottom entries move with their
                        edge (wires to them are not dragged)
      edit_sheet_entry  sheet, name, [side left/right/top/bottom],
                        [distance] (from the symbol's top edge on the left
                        and right sides, from its left edge on the top and
                        bottom), [io_type], [style, as add_port], [new_name]
      move_wire_vertex  x, y, to_x, to_y: moves the vertex at x, y of every
                        wire with one there (an end or a corner), so wires
                        that meet there stay joined; junctions, net labels
                        and power ports at x, y, and ports with an end
                        there, move with it; also to trim a wire. Refused
                        when a wire passes through x, y mid-segment (a T
                        connection). A segment that runs at a slant after
                        the move (the vertex was a corner or end whose
                        neighbour is not in line with the new place) is
                        reported in "details" with a warning
      move_net_label    x, y (the label's location), [text], [to_x, to_y],
                        [orientation], [justification],
                        [snap_to_wire_end] (true, or a search radius in
                        unit: puts the label on the nearest wire end to its
                        target, 100 mil by default)
      delete_at         kind (wire, net_label, power_port, junction, no_erc,
                        port, note), x, y, [text]: removes one whole wire
                        (all its segments) passing through the point, or the
                        object located there; more there are warned of:
                        repeat the op. A short stub at a pin can be the
                        end of a long wire with corners: check with
                        get_schematic_data before deleting it
    "part" picks one part of a multi-part component ("B" or 2);
    place_component places A when not given.
    The add_* operations with x, y also take "at": "U20.VCC" instead, to
    place a label, port, power port, junction or no-ERC on a pin. Pins are
    read live from the sheet (see get_schematic_pins) before anything is
    changed; an unknown pin or a name several pins share is an error. So a
    reference to a part that an earlier operation in the same call moves,
    places or deletes is refused: refer to it in a second call. On a
    multi-part part, "U1A.3" names pin 3 of part A; a pin common to every
    part (often the power pins) needs the part letter.

    Args:
        sheet_path (str): Full path of the .SchDoc; opened if not open.
        operations (list): The operations above, applied in order.
        unit (str): "mil" (default) or "mm".
        save (bool): Save the sheet afterwards (needed before
            check_schematic, which reads the saved file). Otherwise it is
            left modified for the user to review and save. A saved edit
            is snapshotted first: rollback_altium_script with the
            result's snapshot run_id puts the file from before back.
            Unsaved changes the sheet had in Altium are saved with the
            edit and are not in the snapshot.
        spec_file (str): Full path of a JSON file holding any of the
            arguments above, as inline (sheet_path and operations are
            required, here or there). One given in both places is refused.

    Returns:
        str: JSON with how many operations were applied, the errors,
             footprint_libraries {designator: library its current
             footprint links to, null if none named} for parts placed
             from a .SchLib, and
             warnings: parts of a placed component not on this sheet, and
             what a delete_at left at its point; and "details" for
             operations that report more (replace_component).
    """
    import configparser
    import zipfile
    from xml.etree import ElementTree
    import dblib
    import sch_edit

    args, error = spec_args.resolve(spec_file, edit_schematic, dict(
        sheet_path=sheet_path, operations=operations, unit=unit, save=save),
        required=("sheet_path", "operations"))
    if error:
        return json.dumps({"success": False, "error": error})
    sheet_path, operations, unit, save = args.values()
    if unit is None:
        unit = "mil"
    # A part from a database library: its row gives the symbol and the link
    expanded = []
    for i, op in enumerate(operations or []):
        if isinstance(op, dict) and op.get("op") == "place_component" and (op.get("dblib") or op.get("part_number")):
            if not (op.get("dblib") and op.get("part_number")) or op.get("library") or op.get("symbol"):
                return json.dumps({"success": False, "error": f"operation {i + 1}: a DbLib part takes dblib and "
                                                              f"part_number (and table), not library or symbol"})
            try:
                # In a thread: the DbLib's table and library folders may be on a slow share
                op = await asyncio.to_thread(dblib.place_operation, dict(op, dblib=long_path(op["dblib"])))
            except (dblib.DbLibError, OSError, KeyError, IndexError, ValueError, configparser.Error,
                    ElementTree.ParseError, zipfile.BadZipFile) as e:
                return json.dumps({"success": False, "error": f"operation {i + 1}: {e}"})
        expanded.append(op)
    operations = expanded
    # Long paths, or Altium opens a second copy of a sheet or library that
    # is already open
    sheet_path = long_path(sheet_path)
    operations = [dict(op, library=long_path(op["library"]))
                  if isinstance(op, dict) and op.get("op") in ("place_component", "set_footprint")
                  and op.get("library") else op
                  for op in (operations or [])]
    if not sheet_path.lower().endswith(".schdoc"):
        return json.dumps({"success": False, "error": "sheet_path must be a .SchDoc"})
    designators = sch_edit.pin_designators(operations)
    if designators:
        pins, error = await _schematic_pins(sheet_path, designators)
        if pins is None:
            return json.dumps({"success": False, "error": f"Could not read the pins: {error}"})
        operations, error = sch_edit.resolve_pins(operations, pins, unit)
        if error:
            return json.dumps({"success": False, "error": error})
    lines, error = sch_edit.encode_operations(operations, unit)
    if error:
        return json.dumps({"success": False, "error": error})
    logger.info(f"Editing {sheet_path}: {len(lines)} operations")
    # A part from an .IntLib goes onto the sheet in front: the sheet's editor
    # window must not be minimized for Altium to bring it there (A120)
    if any(isinstance(op, dict) and op.get("op") == "place_component"
           and str(op.get("library", "")).lower().endswith(".intlib") for op in operations):
        try:
            if await asyncio.to_thread(_restore_editor_window_of, sheet_path):
                logger.info(f"Restored the minimized editor window holding {sheet_path}")
        except Exception as e:
            logger.warning(f"Could not look for a minimized editor window: {e}")
    snap_dir = snapshot = None
    only_dry_runs = all(isinstance(op, dict) and op.get("op") == "replace_component" and op.get("dry_run")
                        for op in operations)
    if save and not only_dry_runs and os.path.exists(sheet_path):
        # The file before the edit, for rollback_altium_script
        sb = _sandbox()
        run_id = sb.new_run_files("Edit").run_id
        snap_dir = sb.snapshot_dir(run_id)
        if snap_dir is not None:
            try:
                sandbox.take_snapshot(snap_dir, [sheet_path])
                snapshot = {"run_id": run_id, "files": [sheet_path]}
                sb.prune()
            except OSError as e:
                logger.warning(f"could not snapshot {sheet_path}: {e}")
                snap_dir = None
    with _call_files("sch_edit_spec_") as (spec_path,):
        # Part names and parameter values may hold text that is not plain ASCII
        write_altium_text(spec_path, "\n".join(lines) + "\n")
        response = await altium_bridge.execute_command("edit_schematic", {
            "sheet_path": sheet_path, "save": bool(save), "spec_file": spec_path})
    if snap_dir is not None:
        try:
            sandbox.record_run_end(snap_dir, [])
        except OSError as e:
            logger.warning(f"could not record the snapshot's end state: {e}")
    if not response.get("success", False):
        return json.dumps({"success": False,
                           "error": f"Failed to edit the sheet: {response.get('error', 'unknown error')}"})
    result = response.get("result", {})
    if isinstance(result, str):
        return result
    if result.get("errors"):
        result["success"] = False
    if result.get("details"):
        reports = {"replace_component": sch_edit.replace_report, "move_wire_vertex": sch_edit.wire_vertex_report}
        result["details"] = [reports[d["op"]](d, unit) if d.get("op") in reports else d
                             for d in result["details"]]
    if snapshot:
        result["snapshot"] = snapshot
    return json.dumps(result, indent=2)

# Changes the design: a timeout leaves its outcome unknown, so no blind retry
MUTATING_COMMANDS.add("edit_schematic")

@_tool(read_only=True)
async def check_schematic(ctx: Context, path: str, max_issues_per_sheet: int = 150) -> str:
    """
    Check a schematic sheet for drafting problems that make it hard to read.

    Run it after drawing or editing a sheet (build_schematic, run_altium_script
    or by hand), fix what it reports, and run it again. It reads the SAVED
    file and does not need Altium, so save the sheet first; unsaved edits are
    not seen.

    Issue types, most important first:
      * pin_tap - a two-pin part (decoupling cap, pull-up) joins its net AT its
        own pin. Move the part so a short wire (a couple of grids) runs from
        the pin to a junction on the net; suggest.junction_at shows where.
      * label_not_at_end - a net label sits along a wire, away from the wire's
        free end. Put it at the end (suggest gives the point).
      * label_justification - a label at the free end whose text hangs off
        the end of the wire. Justify it so the text runs back along the wire:
        bottom-right (2) when the wire ends to the right, bottom-left (0)
        when it ends to the left. A middle-justified (3/5) label anchored on
        the end, reading outward like a port, is also accepted.
      * sheet_entry_margin - a sheet symbol's first entry sits well below its
        top edge. Altium's default is one grid (100 mil; 3 mm on a 1 mm grid);
        extra room at the bottom is fine.
      * sheet_symbol_text - a sheet symbol's designator or file name is not
        above it. Both go above: file name on the top edge, designator a line
        (100 mil) above it, both bottom-left justified at the left edge.
      * label_orientation, label_off_wire, dangling_wire, wire_through_body.
      * pin_off_grid - a part whose pins sit a few microns (up to 1 mil) off
        the grid. Every wire drawn to them comes out slanted. When the part
        itself is on the grid its drawing was shifted from its origin. When
        every pin is off by the same amount, suggest gives the fix:
        move_component_to (an on-grid position for edit_schematic's
        move_component) when the whole part is that far off the grid, else
        shift_contents_by. Pins off by different amounts get no suggestion:
        the symbol needs fixing in its library.
      * slanted_wire - a wire segment a little (1 um to half a grid) out of
        level or plumb. It looks straight, but dragging a part on it turns it
        diagonal. Usually a symbol whose pins are off the grid (then the
        issue names the pin) or coordinates rounded to whole mils.
        suggest.move_end/to give the end to move, at full precision:
        delete_at the wire and add_wire it again with the new end.
      * text_overlap - a designator, parameter, net label or port text
        overlapping a wire, a pin, a part or other text. For part text the
        issue carries suggest.texts: positions (x, y, justification) for the
        designator and each visible parameter that collide with nothing, e.g.
        designator left and value right of a vertical cap.
      * port_overlap - a power port's symbol or net name over another port, or
        its symbol over a part's body.
      * pin_name_overlap - pin names of one part over each other: one issue
        per library symbol (first pairs, pair_count), to fix in its library.
      * body_not_locked - a click on a part's body selects the graphic, not
        the part: one issue per library symbol, fix by recipe A82.

    Coordinates are in the sheet's units ("unit": mm for a metric grid,
    otherwise mil) with Altium's origin at the bottom left.

    Args:
        path: a .SchDoc, a .PrjPcb (every sheet it lists), or a folder (every
            .SchDoc in it, not recursive).
        max_issues_per_sheet: cap on issues listed per sheet, shared among
            the types; counts are always complete.

    Returns:
        JSON: per sheet, the issue counts and the issues.
    """
    import schematic_check

    p = Path(path)
    if p.is_dir():
        sheets = sorted(p.glob("*.SchDoc"))
    elif p.suffix.lower() == ".prjpcb" and p.is_file():
        sheets = schematic_check.project_sheets(p)
    elif p.suffix.lower() == ".schdoc" and p.is_file():
        sheets = [p]
    else:
        return json.dumps({"success": False,
                           "error": f"not a .SchDoc, .PrjPcb or folder: {path}"})

    results, totals = [], {}
    for sheet in sheets:
        if not Path(sheet).is_file():
            results.append({"sheet": str(sheet),
                            "error": "listed in the project but not on disk - save it in Altium first"})
            continue
        try:
            r = schematic_check.check_sheet(sheet)
        except Exception as e:
            results.append({"sheet": str(sheet), "error": f"{type(e).__name__}: {e}"})
            continue
        for k, v in r["issue_counts"].items():
            totals[k] = totals.get(k, 0) + v
        schematic_check.cap_issues(r, max_issues_per_sheet)
        results.append(r)
    return json.dumps({"success": True, "sheets": len(sheets), "issue_counts": totals,
                       "results": results}, indent=1)

@_tool(read_only=True)
async def check_hierarchy(ctx: Context, project: str, min_severity: str = "warning",
                          max_issues: int = 300) -> str:
    """
    Check that a project's sheets are connected: every sheet entry against the
    ports of its child sheet, harness types, and harness definitions.

    Design >> Synchronize Sheet Entries and Ports does this for one sheet
    symbol, by exact name. This covers the whole project at once, pairs that
    probably belong together under different names, and the harness errors
    the ERC reports without a location. It reads the SAVED files and does not
    need Altium, so save first.

    Issue types, by severity:
      error
      * probable_pair - an entry and a port that do not connect but belong
        together (same harness type, same name apart from case/separators, or
        a similar name). suggest renames the port to the entry's name, or the
        entry when the child sheet is used by several sheet symbols;
        alternative gives the other way round.
      * harness_type_mismatch - entry and port of the same name with
        different harness types.
      * harness_conflict - one harness type defined with different entries on
        two sheets (the ERC's fatal "Conflicting harness definition");
        variants lists which entries only one side has.
      * harness_type_undefined - an entry or port uses a harness type no
        harness connector defines.
      * signal_harness_untyped - a signal harness that reaches no harness
        connector and no typed port or entry, with its location (the ERC's
        fatal "Missing harness type on harness", which gives none).
      * signal_harness_type_conflict - a signal harness joining two types.
      * child_sheet_missing, sheet_symbol_without_file.
      warning
      * entry_without_port, port_without_entry - unmatched on one side.
        linked_on_other_instance marks a port another sheet symbol using the
        same child does link (the ERC is silent about this instance).
      * io_mismatch, io_unspecified - I/O types of entry and port differ
        (not for harness entries and ports, which have none in Altium).
      * name_case, duplicate_entry, child_not_in_project.
      * entry_unwired - nothing attached to the entry on the parent sheet.
      * harness_file_stale, harness_file_missing - a <sheet>.Harness file
        that disagrees with the sheet's harness connectors.
      info
      * entry_matches_power_port - no port for the entry, but a power port
        of that name on the child sheet (power ports connect globally).
      * harness_order, top_sheet_ports, sheet_not_in_hierarchy,
        harness_file_not_in_project.

    Locations are in mils, Altium's origin at the bottom left. Sheet symbols
    are given by designator and location (symbol_at), since several symbols
    may share a designator.

    Args:
        project: the .PrjPcb.
        min_severity: "error", "warning" (default) or "info": the least severe
            issues listed. Counts always cover every severity.
        max_issues: cap on issues listed.

    Returns:
        JSON: settings, top sheets, issue counts by severity, and the issues.
    """
    import hierarchy_check

    p = Path(project)
    if p.suffix.lower() != ".prjpcb" or not p.is_file():
        return json.dumps({"success": False, "error": f"not a .PrjPcb: {project}"})
    if min_severity not in hierarchy_check.SEVERITY_ORDER:
        return json.dumps({"success": False, "error": "min_severity must be error, warning or info"})
    try:
        result = hierarchy_check.check_hierarchy(p, max_issues=max_issues, min_severity=min_severity)
    except Exception as e:
        return json.dumps({"success": False, "error": f"{type(e).__name__}: {e}"})
    return json.dumps({"success": True, **result}, indent=1, ensure_ascii=False)

@_tool()
async def create_symbols_batch(ctx: Context, spec_file: str) -> str:
    """
    Create many schematic symbols, or edit existing ones, in a single
    Altium script run.

    Use instead of repeated create_schematic_symbol calls when creating
    more than a handful of symbols (bulk library imports/migrations): one
    script launch instead of one per symbol, and pipe-delimited plain text
    instead of JSON so field text (commas, brackets, spaces) is preserved
    exactly. Verified by exact round-trips of a complete 284-symbol
    production library.

    Args:
        spec_file (str): Path to a plain-text spec file, one record per line:
            LIBRARY|<path to .SchLib>   (optional first line: opens/focuses;
                                         an already-open library is only
                                         focused, never reloaded)
            SYMBOL|<name>|<description>|<part_count>
            PIN|<same pipe fields as create_schematic_symbol pins>
            GRAPHIC|<same entry format as create_schematic_symbol graphics>
            EDITSYMBOL|<name>   edit an existing symbol instead (its pins
                                and graphics are left alone; a missing
                                symbol is reported as failed, never created)
            COMMENT|<text>[|<visible 1/0>]   set the Comment (empty text
                                is allowed); hidden unless visible is 1
            DESCRIPTION|<text>  set the Description
            SYMPARAM|<name>|<value>|<visible 1/0>[|x|y[|justification[|font]]]
                                add a symbol parameter, or replace one with
                                that name. By default, visible ones without
                                x|y go below the body's bottom-left corner,
                                left-aligned, 100 mil apart in record order
                                (leave a field empty to skip it and still
                                give a later one). justification:
                                bottom_left, bottom_center, bottom_right,
                                center_left, center, center_right, top_left,
                                top_center or top_right. font: <font
                                name>:<size>, e.g. "Arial:10" (resolved by
                                name, so it works in any document). Omitted
                                fields keep the parameter's own. A parameter
                                the tool positions gets Autoposition off, so
                                Altium does not move it later. The reference
                                designator is not a parameter: use
                                DESIGNATOR for it.
            DESIGNATOR|<text>[|x|y[|justification[|font[|autoposition 1/0]]]]
                                change the symbol's reference designator
                                (e.g. DESIGNATOR|U?). Empty fields keep the
                                current value, so DESIGNATOR||||||0 only
                                turns Autoposition off and leaves the
                                designator where it is. x|y go together and
                                turn Autoposition off unless the record says
                                otherwise. justification and font as for
                                SYMPARAM.
            PINPARAM|<pin number>|<name>|<value>   add (or replace) a hidden
                                parameter on every pin with that number
            PINDESC|<pin number>|<text>   set the Description of every pin
                                with that number
            PINSYMBOL|<pin number>|<edge>|<symbol>   set an IEEE symbol of
                                every pin with that number. edge: inside,
                                inside_edge, outside_edge or outside.
                                symbol: a TIeeeSymbol name without the
                                leading "e", any case - none, dot, clock,
                                activelowinput, activelowoutput, schmitt,
                                analogsignalin, digitalsignalin, opencollector,
                                hiz, ... (the full list is in the
                                altium-script skill, SCH_API_Reference.md,
                                TIeeeSymbol). An unknown edge or symbol is
                                reported under problems.
            PINFUNC|<pin number>|<F1>/<F2>/...   optional: replace the
                                Functions list (Properties panel > Pin >
                                Functions) of every pin with that number,
                                in the order given, e.g.
                                PINFUNC|23|ETH1_MDIO/USART2_TX/TIM2_CH3.
                                Use it only when the user asks for pin
                                functions; nothing sets them otherwise, not
                                even from a pin name with '/' in it. Names
                                cannot contain '/' or '|'. A script cannot
                                clear the list, so an empty one is reported
                                under problems; Altium merges repeated names,
                                and a stored list that differs is reported.
            FOOTPRINT|<model name>[|<library>[|<current 1/0>]]   link the
                                symbol to a PCB footprint, so a part placed
                                from it carries it. library: the full path
                                of the .PcbLib that holds the footprint
                                (left out, as create_schematic_symbol's
                                footprints). A symbol can carry several
                                footprints, one record each; one is the
                                current one: the one given 1, else the first
                                when none says so (an existing symbol keeps
                                its current one unless a record says 1). A
                                record for a name the symbol has already
                                changes that footprint instead of adding one.
                                Footprints of a symbol that are not named are
                                left as they are, and so are its other models
                                (3D, simulation). Two records asking for 1
                                for one symbol, a library that is not an
                                existing .PcbLib file or a name given twice
                                refuse the whole spec before anything is made.
            These records work after SYMBOL and EDITSYMBOL alike.
            Each SYMBOL or EDITSYMBOL line starts a new symbol; the other
            records belong to the most recent one.

    Every created or edited symbol is one undo step and marks the library
    as modified; nothing is saved - the user saves the library.

    Returns:
        str: JSON object with created and edited counts, a failed name list
             and problems (e.g. a pin number not in the symbol, an unknown
             IEEE symbol or justification, a DESIGNATOR with only x). For
             each symbol with FOOTPRINT records, "footprints" lists the
             symbol's footprints as read back from the library (model,
             library, current), not as asked.
    """
    logger.info(f"Creating symbols batch from {spec_file}")

    # The script opens or focuses the LIBRARY| path as written, so a short
    # (8.3) or forward-slash path would open a second copy of a library that
    # is open. Altium gets a copy with the long path; the caller's file is
    # left as it is.
    copy = None
    text = None
    try:
        text = read_altium_text(spec_file)
        fixed = spec_with_long_library(text)
        if fixed is not None:
            text = fixed
        # FOOTPRINT records are checked here, the whole spec before the first
        # symbol is made, and rewritten with the library's long path
        with_footprints, errors = symbol_footprint.normalize_spec(text)
        if errors:
            return json.dumps({"success": False,
                               "error": "Failed batch creation, nothing was made: " + "; ".join(errors)})
        if with_footprints != text:
            fixed = with_footprints
    except OSError:
        fixed = None  # missing or unreadable: the script reports it
        text = None
    # A FOOTPRINT record with no library gets the location of the library
    # that holds it, or a problem line (A66)
    lookup_problems = []
    spec_text = fixed if fixed is not None else text
    if spec_text is not None and symbol_footprint.name_only_models(spec_text):
        libraries, error = await _footprint_search_order(symbol_footprint.spec_library(spec_text))
        if error:
            lookup_problems.append(f"could not list the footprint libraries ({error}); "
                                   "footprints without a library are linked by name only")
        else:
            filled, lookup_problems = symbol_footprint.fill_spec(spec_text, libraries,
                                                                 pcblib_file.held_footprints)
            if filled != spec_text:
                fixed = filled
    if fixed is not None:
        fd, copy = tempfile.mkstemp(prefix="symbols_spec_", suffix=".txt", dir=EXCHANGE_DIR)
        os.close(fd)
        write_altium_text(copy, fixed)
    try:
        response = await altium_bridge.execute_command(
            "create_symbols_batch",
            {"spec_file": copy or spec_file}
        )
    finally:
        if copy:
            try:
                os.remove(copy)
            except OSError:
                pass

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error in batch symbol creation: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed batch creation: {error_msg}"})

    result = response.get("result", {})
    if lookup_problems:
        if isinstance(result, str):
            try:
                result = json.loads(result, strict=False)
            except ValueError:
                pass
        if isinstance(result, dict):
            result["problems"] = list(result.get("problems") or []) + lookup_problems
    return json.dumps(result, indent=2) if not isinstance(result, str) else result

@_tool(read_only=True)
async def get_symbol_primitives(ctx: Context, library_path: str = "", symbol_name: str = "") -> str:
    """
    Read the graphic primitives of symbols in a schematic library (.SchLib).

    Two modes:
    - symbol_name omitted: inventory, each symbol's name, description and
      pin count.
    - symbol_name given (exact match, case-insensitive; several
      comma-separated dump each into symbols, not_found listing the rest;
      "*" all): full geometry dump
      of that symbol - every primitive with coordinates in mils, plus pin
      details (number, name, electrical type, orientation, length,
      owner_part_id). Use this as the reference/spec when recreating or
      validating a symbol.

    Args:
        library_path (str, optional): Full path to the .SchLib file to open.
            Omit to use the schematic library currently focused in Altium.
        symbol_name (str, optional): Exact symbol (LibReference) name(s) to dump.

    Returns:
        str: JSON object - inventory mode: {library_name, symbol_count,
             symbols: [{name, description, pins}]};
             dump mode: {library_name, symbol_name, description, part_count,
             comment: {text, visible}, designator: {text, visible, x, y,
             justification, autoposition, font: {name, size}} (the
             reference designator, as DESIGNATOR sets it), parameters:
             [{name, value, visible, x, y, justification, autoposition,
             font: {name, size}}], primitives: [...]} - x and y are where
             Altium holds the designator or parameter now. Pins also carry
             description, symbol_inside, symbol_inside_edge,
             symbol_outside_edge and symbol_outside (IEEE symbol names as
             PINSYMBOL takes them), their parameters [{name, value}]
             when they have any, and functions ["ETH1_MDIO", ...] (the
             Functions list, as PINFUNC sets it) when they have any
    """
    logger.info(f"Getting symbol primitives (library={library_path}, symbol={symbol_name})")

    response = await altium_bridge.execute_command(
        "get_symbol_primitives",
        {"library_path": library_path, "symbol_name": symbol_name}
    )

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting symbol primitives: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to get symbol primitives: {error_msg}"})

    result = response.get("result", {})
    if isinstance(result, dict) and not symbol_name:
        return library_inventory_json(result, "symbols")
    return json.dumps(result, indent=2) if not isinstance(result, str) else result

@_tool(read_only=True)
async def get_all_nets(ctx: Context) -> str:
    """
    Return every unique net name in the active PCB document.

    Returns
    -------
    str :
        A JSON array of net names, e.g. ["GND", "VCC33", "USB_D+", ...]
    """
    logger.info("Getting all nets")

    response = await altium_bridge.execute_command("get_all_nets", {})

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting nets: {error_msg}")
        return json.dumps({"error": f"Failed to get nets: {error_msg}"})

    # Result is already a JSON‑serialisable Python list
    return json.dumps(response.get("result", []), indent=2)

@_tool()
async def create_net_class(ctx: Context, class_name: str, net_names: list) -> str:
    """
    Create a new net class and add specified nets to it
    
    Args:
        class_name (str): Name of the net class to create or modify
        net_names (list): List of net names to add to the class
    
    Returns:
        str: JSON object with the result of the operation. nets_added counts
        the nets that were not in the class before; names the board has no
        net for are listed in nets_not_found and not added.
    """
    logger.info(f"Creating net class '{class_name}' with {len(net_names)} nets")
    
    # Execute the command in Altium to create the net class
    response = await altium_bridge.execute_command(
        "create_net_class",
        {
            "class_name": class_name,
            "net_names": net_names
        }
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error creating net class: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to create net class: {error_msg}"})
    
    # Get the result data
    result = response.get("result", {})
    
    logger.info(f"Net class '{class_name}' created/modified successfully")
    return json.dumps(result, indent=2)
    
def _rotation(value):
    """A rotation as the scripts take it. They read a negative one as "keep the
    current", so only -1, "not given", stays negative (A162)."""
    return value if value == -1 else value % 360


@_tool()
async def set_component_position(ctx: Context, cmp_designator: str, x: float, y: float, rotation: float = -1) -> str:
    """
    Set a component's absolute position in the PCB layout
    
    Args:
        cmp_designator (str): Designator of the component to position (e.g., "R1", "C5", "U3")
        x (float): Absolute X position in mils
        y (float): Absolute Y position in mils
        rotation (float): Rotation angle in degrees (0-360), use -1 to keep current rotation
    
    Returns:
        str: JSON object with the result of the position operation
    """
    logger.info(f"Setting component {cmp_designator} position to X:{x}, Y:{y}, Rotation:{rotation}")
    
    response = await altium_bridge.execute_command(
        "set_component_position",
        {
            "designator": cmp_designator,
            "x": x,
            "y": y,
            "rotation": _rotation(rotation)
        }
    )
    
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error setting component position: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to set component position: {error_msg}"})
    
    result = response.get("result", {})
    logger.info(f"Component position set successfully")
    return json.dumps({"success": True, "result": result}, indent=2)

@_tool()
async def move_components(ctx: Context, cmp_designators: list, x_offset: float, y_offset: float, rotation: float = 0) -> str:
    """
    Move components by RELATIVE offset from their current position (not absolute positioning)
    
    IMPORTANT: This moves components BY the offset amount, not TO a position.
    For absolute positioning, use set_component_position instead.
    
    Args:
        cmp_designators (list): List of designators of the components to move (e.g., ["R1", "C5", "U3"])
        x_offset (float): X offset distance in mils (positive = right, negative = left)
        y_offset (float): Y offset distance in mils (positive = up, negative = down)
        rotation (float): New absolute rotation angle in degrees (0-360), if 0 the rotation is not changed
    
    Returns:
        str: JSON object with the result of the move operation
    """
    logger.info(f"Moving components: {cmp_designators} by X:{x_offset}, Y:{y_offset}, Rotation:{rotation}")
    
    # Execute the command in Altium to move components
    response = await altium_bridge.execute_command(
        "move_components",
        {
            "designators": cmp_designators,
            "x_offset": x_offset,
            "y_offset": y_offset,
            "rotation": rotation
        }
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error moving components: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to move components: {error_msg}"})
    
    # Get the result data
    result = response.get("result", {})

    logger.info(f"Components moved successfully")
    return json.dumps({"success": True, "result": result}, indent=2)

# How far Altium's read-back may be from what was asked and still count as
# asked, in mils and in degrees: it keeps whole 1/10000 mils
PLACED_TOLERANCE = 0.001


def _placement_reply(result, asked):
    """place_components' result: the count, the designators missing and only
    the parts Altium does not read back as asked (A105). A designator in more
    than one entry is named, its part counted once and compared with the last
    entry, whose values are the ones that hold (A165).

    asked holds (designator, x, y, rotation, layer, locked) in the request's
    order, which is the order of the script's components; a rotation of -1,
    a layer of "" and a lock of None were not asked for.
    """
    if not isinstance(result, dict) or "components" not in result:
        return result
    missing = {d.upper() for d in result.get("missing_designators", [])}
    found = [a for a in asked if a[0].upper() not in missing]
    # Each part's last entry, with what was read back after it
    last, lock_asked = {}, set()
    for part, entry in zip(result["components"], found):
        last[entry[0].upper()] = (part, entry)
        if entry[5]:
            lock_asked.add(entry[0].upper())
    not_as_asked, locked = [], []
    for name, (part, (_, x, y, rotation, layer, lock)) in last.items():
        differs = [k for k, v in (("x", x), ("y", y)) if not abs(part[k] - v) <= PLACED_TOLERANCE]
        if rotation != -1:
            turn = (part["rotation"] - rotation) % 360
            if not min(turn, 360 - turn) <= PLACED_TOLERANCE:
                differs.append("rotation")
        if layer and part["layer"] != f"{layer.title()} Layer":
            differs.append("layer")
        if lock is not None and part["locked"] != lock:
            differs.append("locked")
        if differs:
            not_as_asked.append(dict(part, differs=differs))
        if lock is None and part["locked"] and name not in lock_asked:
            locked.append(part["designator"])
    out = {k: v for k, v in result.items() if k != "components"}
    out["not_as_asked"] = not_as_asked
    spelt = {a[0].upper(): a[0] for a in asked}
    twice = [spelt[name] for name, n in Counter(a[0].upper() for a in asked).items() if n > 1]
    if twice:
        out["given_twice"] = twice
        out["placed_count"] = len(last)
    if locked:
        out["locked"] = locked
    return out


@_tool()
async def place_components(ctx: Context, placements: list | str, board_path: str = "") -> str:
    """
    Place multiple components at absolute positions in a single Altium transaction.

    The batch form of set_component_position: prefer it for more than one
    component. The whole batch is one undo step.

    x/y are mils from the board origin, rotation degrees CCW.

    Args:
        placements (list or str): One dict per component, or the full path
            of a JSON file (UTF-8 or UTF-16) holding that list:
            - designator (str, required): e.g. "R1"
            - x (float, required): absolute X position in mils
            - y (float, required): absolute Y position in mils
            - rotation (float, optional): absolute rotation in degrees (0-360).
              Omit (or pass -1) to keep the current rotation.
            - layer (str, optional): "top" or "bottom" to set the board side
              (the footprint is mirrored when flipped). Omit to keep the
              current side.
            - locked (bool, optional): lock (true) or unlock (false) the
              component; omit to leave it as it is.
            - designator_text, comment_text (dict, optional): put the
              designator or comment text at {x, y (its anchor, as get_layout
              reports it), rotation, height, stroke_width, visible,
              autoposition ("manual" by default, or top_left ... bottom_right
              as get_layout reports it)} after the move. Omit to let it move
              with the part. {visible} alone only shows or hides it.
              (set_designator_positions places by centre.)
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used. Give it whenever more
            than one board is open, so the parts move on the right one.

    Example:
        placements=[{"designator": "R1", "x": 1000, "y": 2000, "rotation": 90},
                    {"designator": "C5", "x": 1050, "y": 2000, "layer": "bottom"}]

    Returns:
        str: JSON: placed_count, missing_designators, not_as_asked (only the
             parts read back not as asked, with "differs") and, if any,
             locked (locked parts not asked to be), given_twice (the last
             entry holds)
    """
    if isinstance(placements, str):
        path = placements
        placements, error = spec_args.read_json(path, "placements")
        if not error and not isinstance(placements, list):
            error = f"placements file must hold a JSON list: {path}"
        if error:
            return json.dumps({"success": False, "error": error})
    logger.info(f"Placing {len(placements)} components")

    # Flatten each placement into a pipe-delimited string
    # ('Designator|X|Y|Rotation|Layer') - the DelphiScript side parses the
    # request line by line, so nested JSON objects are not safe to send
    entries = []
    asked = []
    errors = []
    for idx, placement in enumerate(placements):
        if not isinstance(placement, dict):
            errors.append(f"placements[{idx}] must be an object")
            continue

        designator = str(placement.get("designator", "")).strip()
        x = placement.get("x")
        y = placement.get("y")

        if not designator or x is None or y is None:
            errors.append(f"placements[{idx}] must include designator, x, and y")
            continue
        if "|" in designator:
            errors.append(f"placements[{idx}] designator must not contain '|'")
            continue

        rotation = placement.get("rotation", -1)
        layer = str(placement.get("layer", "") or "").strip().lower()
        if layer not in ("", "top", "bottom"):
            errors.append(f"placements[{idx}] layer must be 'top' or 'bottom'")
            continue

        locked = placement.get("locked")
        if locked is not None and not isinstance(locked, bool):
            errors.append(f"placements[{idx}] locked must be true or false")
            continue
        lock = "" if locked is None else ("1" if locked else "0")
        try:
            texts = "|".join(pcb_layout.text_spec(placement.get(k), f"placements[{idx}] {k}")
                             for k in ("designator_text", "comment_text"))
        except pcb_layout.LayoutError as e:
            errors.append(str(e))
            continue
        try:
            rotation = _rotation(float(rotation))
            entry = f"{designator}|{float(x)}|{float(y)}|{rotation}|{layer}|{lock}|{texts}"
            asked.append((designator, float(x), float(y), float(rotation), layer, locked))
        except (TypeError, ValueError):
            errors.append(f"placements[{idx}] x, y, and rotation must be numbers")
            continue
        entries.append(entry)

    if errors:
        return json.dumps({"success": False, "error": "; ".join(errors)})
    if not entries:
        return json.dumps({"success": False, "error": "No placements provided"})

    params = {"placements": entries}
    if board_path:
        params["board_path"] = long_path(board_path)
    response = await altium_bridge.execute_command("place_components", params)

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error placing components: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to place components: {error_msg}"})

    result = _placement_reply(response.get("result", {}), asked)
    logger.info(f"Placed components successfully")
    return json.dumps({"success": True, "result": result}, indent=2)

def _mst_length(points: list) -> float:
    """Minimum-spanning-tree length over (x, y) points (Prim's algorithm)."""
    n = len(points)
    if n < 2:
        return 0.0
    import math
    in_tree = [False] * n
    best = [float("inf")] * n
    best[0] = 0.0
    total = 0.0
    for _ in range(n):
        u = min((i for i in range(n) if not in_tree[i]), key=lambda i: best[i])
        in_tree[u] = True
        total += best[u]
        ux, uy = points[u]
        for v in range(n):
            if not in_tree[v]:
                d = math.dist((ux, uy), points[v])
                if d < best[v]:
                    best[v] = d
    return total

@_tool(read_only=True)
async def get_net_connections(ctx: Context, cmp_designators: list = None, max_pads_per_net: int = 40) -> str:
    """
    Get net connectivity and airline (unrouted connection) lengths for the
    nets touching the given components.

    Use this to plan or score a placement: it shows every pad on each net -
    including pads of OTHER components outside the given set (e.g. an input
    filter the cluster must connect to) - plus the net's minimum-spanning-tree
    airline length in mils. Shorter airlines on critical nets (switching
    loops, input/output capacitors) mean a better placement; non-critical
    nets (enables, set resistors, feedback dividers) may be lengthened to
    buy routing space. Plane nets like GND have many pads and a meaningless
    airline - judge them by proximity to plane connections instead.

    Args:
        cmp_designators (list, optional): Components whose nets to analyze
            (e.g. ["U12", "R42"]). Omit to use the current Altium selection.
        max_pads_per_net (int): Nets with more pads than this (e.g. GND)
            return only pads belonging to the given components, plus the
            total pad_count. Their airline is also skipped. Default 40.

    Returns:
        str: JSON object with one entry per net: pad_count,
             airline_mst_mils (None for large nets), and pads
             [{designator, pin, x, y}, ...] in mils relative to the board
             origin. Large nets set pads_truncated=true.
    """
    logger.info(f"Getting net connections (designators={cmp_designators})")

    params = {}
    if cmp_designators:
        params["designators"] = cmp_designators

    response = await altium_bridge.execute_command("get_net_connections", params)

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting net connections: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to get net connections: {error_msg}"})

    result = response.get("result", {})
    if isinstance(result, str):
        result = json.loads(result)

    target_set = set(cmp_designators or result.get("targets", []))

    # Group the flat pad list by net and compute airline lengths
    nets = {}
    for pad in result.get("pads", []):
        nets.setdefault(pad["net"], []).append(pad)

    out_nets = []
    for name in result.get("net_names", []):
        pads = nets.get(name, [])
        entry = {"net": name, "pad_count": len(pads)}
        if len(pads) <= max_pads_per_net:
            entry["airline_mst_mils"] = round(_mst_length([(p["x"], p["y"]) for p in pads]), 1)
            entry["pads"] = [
                {"designator": p["designator"], "pin": p["pin"], "x": p["x"], "y": p["y"]}
                for p in pads
            ]
        else:
            entry["airline_mst_mils"] = None
            entry["pads_truncated"] = True
            entry["pads"] = [
                {"designator": p["designator"], "pin": p["pin"], "x": p["x"], "y": p["y"]}
                for p in pads
                if not target_set or p["designator"] in target_set
            ]
        out_nets.append(entry)

    out_nets.sort(key=lambda e: (e["airline_mst_mils"] is None, -(e["airline_mst_mils"] or 0)))

    logger.info(f"Net connections: {len(out_nets)} nets")
    return json.dumps({"net_count": len(out_nets), "nets": out_nets}, indent=2)

def _rotate_offset(dx: float, dy: float, degrees: float) -> tuple:
    """Rotate a rotation-0 pad offset counterclockwise by the given angle."""
    import math
    rad = math.radians(degrees)
    return (dx * math.cos(rad) - dy * math.sin(rad),
            dx * math.sin(rad) + dy * math.cos(rad))

@_tool(read_only=True)
async def check_orientation(ctx: Context, cmp_designators: list = None, min_improvement_mils: float = 25) -> str:
    """
    Advisory check: find 2-pad passives whose rotation could be improved.

    For each 2-pad component in the target set, every orthogonal rotation
    (0/90/180/270) is scored in place, summing one term per pad:
    - routable nets (few pads): the net's total airline (MST) length with
      this pad at the candidate position - so a pad that merely slides along
      a pass-through flow (e.g. a bulk cap in a power chain) scores as
      nearly free, while a genuine detour costs its real length
    - plane nets (many pads, e.g. GND): distance to the nearest same-net
      pad - a capacitor's ground-return loop is local, so proximity to the
      IC's GND/thermal pad is what matters
    A component is reported when a different rotation beats the current one
    by at least min_improvement_mils.

    This is advisory, not pass/fail: it measures geometry only and knows
    nothing about net criticality. Suggestions matter for loop-critical
    parts (capacitor ground returns, snubbers, input/output filters) and
    should usually be ignored for parts whose orientation is electrically
    arbitrary (pull-ups, strapping resistors, enables) or where a datasheet
    layout recommendation says otherwise. Weigh suggestions with judgement
    rather than applying them blindly. If a suggestion with
    bbox_changes=true is applied (a 90-degree change alters the body
    outline), re-run check_placement afterwards.

    Args:
        cmp_designators (list, optional): Components to check. Omit to use
            the current Altium selection. Components with more or fewer than
            2 pads are skipped.
        min_improvement_mils (float): Only report components where the best
            rotation improves the connection score by at least this many
            mils (default 25).

    Returns:
        str: JSON object with checked_count and suggestions, each having
             designator, current_rotation, suggested_rotation,
             improvement_mils, bbox_changes, and a per-pad breakdown of
             nearest same-net distances at the current vs suggested rotation.
    """
    import math

    logger.info(f"Checking orientation (designators={cmp_designators})")

    # Resolve the target designators from the selection when not given
    if not cmp_designators:
        sel_resp = await altium_bridge.execute_command("get_selected_components_coordinates", {})
        if not sel_resp.get("success", False):
            return json.dumps({"success": False, "error": sel_resp.get("error", "Unknown error")})
        sel = sel_resp.get("result", [])
        if isinstance(sel, str):
            sel = json.loads(sel)
        cmp_designators = [c["designator"] for c in sel if "designator" in c]
        if not cmp_designators:
            return json.dumps({"success": False, "error": "No components selected and no designators given"})

    pins_resp = await altium_bridge.execute_command("get_component_pins", {"designators": cmp_designators})
    if not pins_resp.get("success", False):
        return json.dumps({"success": False, "error": pins_resp.get("error", "Unknown error")})
    comps = pins_resp.get("result", [])
    if isinstance(comps, str):
        comps = json.loads(comps)

    nets_resp = await altium_bridge.execute_command("get_net_connections", {"designators": cmp_designators})
    if not nets_resp.get("success", False):
        return json.dumps({"success": False, "error": nets_resp.get("error", "Unknown error")})
    net_data = nets_resp.get("result", {})
    if isinstance(net_data, str):
        net_data = json.loads(net_data)

    # net name -> list of (designator, x, y) for every pad on the net
    net_pads = {}
    for p in net_data.get("pads", []):
        net_pads.setdefault(p["net"], []).append((p["designator"], p["x"], p["y"]))

    PLANE_NET_PAD_COUNT = 40  # nets above this are treated as planes

    suggestions = []
    checked = 0
    for comp in comps:
        pins = comp.get("pins", [])
        if len(pins) != 2 or "x" not in comp:
            continue
        mirror = comp.get("layer") == "Bottom Layer"

        def score(rotation):
            """Hybrid per-pad score (see docstring); None if no pad scores."""
            total, detail = 0.0, []
            for pin in pins:
                net = pin.get("net", "")
                cands = [(x, y) for (d, x, y) in net_pads.get(net, [])
                         if d != comp["designator"]] if net else []
                if not cands:
                    continue
                dx = -pin["dx"] if mirror else pin["dx"]
                ox, oy = _rotate_offset(dx, pin["dy"], rotation)
                px, py = comp["x"] + ox, comp["y"] + oy
                if len(cands) > PLANE_NET_PAD_COUNT:
                    value = min(math.dist((px, py), c) for c in cands)
                    metric = "nearest_return_mils"
                else:
                    value = _mst_length(cands + [(px, py)])
                    metric = "net_airline_mils"
                total += value
                detail.append({"pin": pin["name"], "net": net, metric: round(value, 1)})
            return (total, detail) if detail else None

        current = comp.get("rotation", 0) % 360
        cur = score(current)
        if cur is None:
            continue
        checked += 1

        best_rot, best = current, cur
        for r in (0, 90, 180, 270):
            s = score(r)
            if s is not None and s[0] < best[0]:
                best_rot, best = r, s

        improvement = cur[0] - best[0]
        if best_rot != current and improvement >= min_improvement_mils:
            suggestions.append({
                "designator": comp["designator"],
                "current_rotation": current,
                "suggested_rotation": best_rot,
                "improvement_mils": round(improvement, 1),
                "bbox_changes": (best_rot - current) % 180 != 0,
                "current_pads": cur[1],
                "suggested_pads": best[1],
            })

    suggestions.sort(key=lambda s: -s["improvement_mils"])
    logger.info(f"Orientation check: {len(suggestions)} suggestions from {checked} components")
    return json.dumps({
        "checked_count": checked,
        "min_improvement_mils": min_improvement_mils,
        "suggestion_count": len(suggestions),
        "suggestions": suggestions,
    }, indent=2)

@_tool(read_only=True)
async def check_placement(ctx: Context, cmp_designators: list = None, clearance_mils: float = 6) -> str:
    """
    Verify component placement: find the parts closer than a clearance.

    Checks each target component against every other component on the same
    side of the board. Bounding boxes prefilter; close pairs are measured by
    Altium's primitive distance, only between objects on one layer, and a
    through-hole pad with copper. Silkscreen over another part's copper is not
    found (check_silkscreen does, for designators only).

    Run this after placing components - a screenshot is not verification.

    Args:
        cmp_designators (list, optional): Components to check (e.g. ["U12", "R42"]).
            Omit to check the components selected in Altium, or the whole
            board when none is.
        clearance_mils (float): Minimum allowed primitive-to-primitive distance
            in mils (default 6). Only a closer pair is a violation.

    Returns:
        str: JSON object with checked (what was), violation_count, violations
             and box_overlaps. A violation has a/b designators, distance_mils
             (0 = touching/overlapping), a_object/b_object (the two nearest
             objects, e.g. "track on Mechanical Layer 15" for a courtyard),
             overlap sizes when boxes intersect, and b's x/y position.
             box_overlaps: boxes intersect at enough distance, no violation.
    """
    logger.info(f"Checking placement (designators={cmp_designators}, clearance={clearance_mils})")

    params = {"clearance_mils": clearance_mils}
    if cmp_designators:
        params["designators"] = cmp_designators

    response = await altium_bridge.execute_command("check_placement", params)

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error checking placement: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to check placement: {error_msg}"})

    result = response.get("result", {})
    logger.info(f"Placement check complete: {result.get('violation_count', '?')} violations")
    return json.dumps(result, indent=2)

@_tool(read_only=True)
async def check_routing(ctx: Context, nets: list = None, angle_tolerance_deg: float = 0.1,
                        max_findings: int = 50) -> str:
    """
    Check the routed copper of the focused PCB for segments that are not 0,
    45 or 90 degrees, and for right-angle and acute corners.

    Run this after changing tracks or vias - a screenshot does not show a
    stub that is 2 degrees off 45. Such stubs come from a diagonal whose end
    was snapped to a grid on its own, or from a track end dragged along
    when a via or component moved. Only tracks with a net that are not part
    of a component or polygon pour count. A corner is where exactly two
    track ends of one net meet on one layer; under a via or pad it is not
    a corner.

    Args:
        nets (list, optional): Check only these nets (exact names, any case).
        angle_tolerance_deg (float): How far a segment may be from a
            multiple of 45 degrees (default 0.1).
        max_findings (int): Most entries listed per kind (default 50). The
            counts always cover every segment.

    Returns:
        str: JSON with clean (true when nothing was found), the segment
             count, segment_angles (orthogonal / 45 / off-angle counts),
             corner_turns (straight / 45 / 90 / acute counts), and the
             off_angle segments and sharp_corners: net, layer, positions in
             mils relative to the board origin, angle or turn in degrees.
    """
    logger.info(f"Checking routing (nets={nets}, tolerance={angle_tolerance_deg})")

    response = await altium_bridge.execute_command("get_routing_geometry", {})
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error reading routing: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to read the routing: {error_msg}"})

    geo = routing.parse_geometry(str(response.get("result", "")))
    report = routing.check(geo, angle_tolerance_deg, nets)
    report["clean"] = not report["off_angle"] and not report["sharp_corners"]
    report["routed_arcs"] = len(geo["arcs"])
    for key in ("off_angle", "sharp_corners"):
        report[f"{key}_count"] = len(report[key])
        report[key] = report[key][:max(0, max_findings)]
    logger.info(f"Routing check: {report['off_angle_count']} off-angle, "
                f"{report['sharp_corners_count']} sharp corners in {report['segments']} segments")
    return json.dumps(report, indent=2)

@_tool()
async def place_polygon_pour(ctx: Context, outline: list, layer: str, net: str = "", name: str = "",
                             hatch: str = "solid", pour_over_same_net: bool = True,
                             remove_dead_copper: bool = True, track_width_mils: float = 0,
                             grid_mils: float = 0, board_path: str = "") -> str:
    """
    Add a polygon pour (copper area, e.g. a ground pour) to a PCB and pour it.

    The pour keeps the board's clearance rules from other nets and joins
    same-net pads and tracks as the polygon connect rule says. Cut holes in
    it with place_cutout.

    Args:
        outline (list): Corners [[x, y], ...] in mils relative to the board
            origin, in order around the shape (at least three; it closes by
            itself). Straight edges only.
        layer (str): Signal layer, by its stack name or Altium's name, e.g.
            "Top Layer".
        net (str): Net to pour; it must exist on the board. Empty for an
            unconnected pour.
        name (str): Polygon name; empty lets Altium name it.
        hatch (str): "solid" (default), "hatched_45", "hatched_90", or
            "none" (outline only).
        pour_over_same_net (bool): Pour over same-net tracks and pads.
        remove_dead_copper (bool): Remove islands not connected to the net.
        track_width_mils (float): Hatch track width; 0 for Altium's default.
        grid_mils (float): Hatch grid; 0 for Altium's default.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with the polygon's name, layer, net and what it poured:
             poured_regions, one per separate piece of solid copper, and
             hatch_tracks for a hatched pour. When nothing was poured it
             says why it may be: no room, or every piece touched nothing on
             its net and was removed as dead copper.
    """
    import pcb_shapes

    board_path = long_path(board_path)
    points, error = pcb_shapes.outline_points(outline)
    if error:
        return json.dumps({"success": False, "error": error})
    if hatch not in ("solid", "hatched_45", "hatched_90", "none"):
        return json.dumps({"success": False, "error": "hatch is solid, hatched_45, hatched_90 or none"})
    if track_width_mils < 0 or grid_mils < 0:
        return json.dumps({"success": False, "error": "track_width_mils and grid_mils cannot be negative"})
    logger.info(f"Placing a polygon pour on {layer} ({net or 'no net'})")
    response = await altium_bridge.execute_command("create_polygon_pour", {
        "outline": pcb_shapes.encode(points), "layer": layer, "net": net, "name": name,
        "hatch": hatch, "pour_over_same_net": "true" if pour_over_same_net else "false",
        "remove_dead_copper": "true" if remove_dead_copper else "false",
        "track_size": int(round(track_width_mils * pcb_shapes.COORD_PER_MIL)),
        "grid": int(round(grid_mils * pcb_shapes.COORD_PER_MIL)), "board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False,
                           "error": f"Failed to add the polygon: {response.get('error', 'unknown error')}"})
    result = response.get("result", {})
    if isinstance(result, str):
        return result
    if hatch != "none" and not result.get("poured_regions") and not result.get("hatch_tracks"):
        result["warning"] = ("Nothing was poured: there is no room inside the outline, or every piece "
                             "touched nothing on its net and was removed as dead copper "
                             "(remove_dead_copper).")
    return json.dumps(result, indent=2)

@_tool()
async def place_cutout(ctx: Context, outline: list, kind: str = "polygon", layer: str = "",
                       board_path: str = "") -> str:
    """
    Add a cutout to a PCB: a hole in polygon pours, or in the board itself.

    kind "polygon" keeps polygon pours out of the area on one signal layer
    (or on every signal layer with layer "all"), as Altium's Polygon Pour
    Cutout does. kind "board" cuts the area out of the board (a slot or
    opening). Either way the polygons the cutout overlaps are repoured.

    Args:
        outline (list): Corners [[x, y], ...] in mils relative to the board
            origin, in order around the shape (at least three).
        kind (str): "polygon" (default) or "board".
        layer (str): For a polygon cutout, the signal layer ("Top Layer",
            a stack name) or "all". Ignored for a board cutout.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with how many cutout regions were added and how many
             polygons were repoured.
    """
    import pcb_shapes

    board_path = long_path(board_path)
    points, error = pcb_shapes.outline_points(outline)
    if error:
        return json.dumps({"success": False, "error": error})
    if kind not in ("polygon", "board"):
        return json.dumps({"success": False, "error": "kind is polygon or board"})
    if kind == "polygon" and not layer.strip():
        return json.dumps({"success": False, "error": "a polygon cutout needs a layer, or \"all\""})
    logger.info(f"Placing a {kind} cutout")
    response = await altium_bridge.execute_command("create_cutout", {
        "outline": pcb_shapes.encode(points), "kind": kind, "layer": layer, "board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False,
                           "error": f"Failed to add the cutout: {response.get('error', 'unknown error')}"})
    result = response.get("result", {})
    return json.dumps(result, indent=2) if not isinstance(result, str) else result

@_tool()
async def repour_polygons(ctx: Context, names: list = None, net: str = "", layer: str = "",
                          area: list = None, include_shelved: bool = False, board_path: str = "") -> str:
    """
    Repour polygon pours on a PCB: all of them, or the ones the filters pick.

    Repour after moving parts, tracks or vias through a pour, or after
    changing clearance or polygon connect rules; Altium does not repour by
    itself. The whole repour is one undo step.

    Filters combine; with none, every polygon on the board is repoured.

    Args:
        names (list): Polygon names, any case. Names need not be unique (a
            "GND" pour on each layer is common), so add layer to pick one.
        net (str): Only polygons on this net.
        layer (str): Only polygons on this signal layer, by stack name or
            Altium's name ("Top Layer").
        area (list): [x1, y1, x2, y2] in mils from the board origin: only
            polygons overlapping it, e.g. around an edit. Overlapping, so a
            whole-board pour counts for any area on it.
        include_shelved (bool): Also repour shelved polygons, which
            unshelves them. By default they are left shelved and listed.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with how many polygons were repoured and, for each, its
             name, layer, net and poured_regions (separate pieces of
             copper) and hatch_tracks. shelved_skipped lists the shelved
             polygons that matched and were left alone.
    """
    import pcb_shapes

    board_path = long_path(board_path)
    names, encoded, error = pcb_shapes.polygon_names(names)
    if error:
        return json.dumps({"success": False, "error": error})
    box, error = pcb_shapes.area_box(area)
    if error:
        return json.dumps({"success": False, "error": error})
    logger.info(f"Repouring polygons (names={names or 'any'}, net={net or 'any'}, layer={layer or 'any'})")
    response = await altium_bridge.execute_command("repour_polygons", {
        "names": encoded, "net": net, "layer": layer, "area": box,
        "include_shelved": "true" if include_shelved else "false", "board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False,
                           "error": f"Failed to repour: {response.get('error', 'unknown error')}"})
    result = response.get("result", {})
    if isinstance(result, str):
        return result
    missing = pcb_shapes.unmatched_names(names, result)
    if missing:
        result["names_not_matched"] = missing
    if not result.get("repoured") and not result.get("shelved_skipped"):
        result["warning"] = "No polygon matched the filters."
    return json.dumps(result, indent=2)

# Change the design: a timeout leaves their outcome unknown, so no blind retry
MUTATING_COMMANDS.update({"create_polygon_pour", "create_cutout", "repour_polygons"})

@_tool(read_only=True)
async def get_pour_report(ctx: Context, names: list = None, net: str = "", layer: str = "",
                          area: list = None, sliver_sq_mils: float = 100, board_path: str = "") -> str:
    """
    Check what polygon pours poured: islands, slivers, and pours with no net
    or no copper. Read only; repour first (repour_polygons) to check the
    copper as the rules now make it.

    Each polygon is listed with its pieces of solid copper and their sizes,
    and flags:
      * islands - poured into more than one separate piece;
      * slivers - a piece smaller than sliver_sq_mils;
      * no_net - the polygon has no net (dead copper);
      * no_copper - poured nothing (no room, or all removed as dead copper);
      * shelved - shelved, so it has no copper now.
    A piece's area is its outline, holes not subtracted: an upper bound.

    Args:
        names, net, layer, area: Filters, as for repour_polygons; with none,
            every polygon on the board.
        sliver_sq_mils (float): A piece below this area is a sliver
            (default 100 sq mil).
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with each polygon (name, layer, net, pieces, smallest
             piece, copper area, slivers, flags) and the flagged ones first.
    """
    import pcb_shapes

    names, encoded, error = pcb_shapes.polygon_names(names)
    if error:
        return json.dumps({"success": False, "error": error})
    box, error = pcb_shapes.area_box(area)
    if error:
        return json.dumps({"success": False, "error": error})
    if (not isinstance(sliver_sq_mils, (int, float)) or isinstance(sliver_sq_mils, bool)
            or not sliver_sq_mils >= 0 or sliver_sq_mils == float("inf")):
        return json.dumps({"success": False, "error": "sliver_sq_mils must be a number of at least 0"})
    response = await altium_bridge.execute_command("pour_report", {
        "names": encoded, "net": net, "layer": layer, "area": box,
        # Altium reads it as a 32-bit integer; no piece of copper is near this
        "sliver_sq_mils": int(round(min(sliver_sq_mils, 2e9))), "board_path": long_path(board_path)})
    if not response.get("success", False):
        return json.dumps({"success": False, "error": response.get("error", "unknown error")})
    result = response.get("result", {})
    if isinstance(result, str):
        return result
    polys = result.get("polygons", [])
    polys.sort(key=lambda p: (not p.get("flags"), p.get("layer", ""), p.get("name", "")))
    result["flagged"] = sum(1 for p in polys if p.get("flags"))
    return json.dumps(result, indent=2, ensure_ascii=False)

async def _edit_pcb_objects(params: dict, board_path: str) -> str:
    response = await altium_bridge.execute_command("edit_pcb_objects", {**params, "board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False, "error": response.get("error", "unknown error")})
    result = response.get("result", {})
    if isinstance(result, str):
        return result
    if not result.get("matched"):
        result["warning"] = "No object matched the filters."
    elif result.get("matched", 0) > len(result.get("objects", [])):
        result["note"] = f"objects lists the first {len(result.get('objects', []))} of {result['matched']}."
    return json.dumps(result, indent=2)

@_tool()
async def delete_pcb_objects(ctx: Context, kinds: list = None, net: str = "", layer: str = "",
                             area: list = None, designators: list = None, margin_mils: float = 40,
                             include_locked: bool = False, dry_run: bool = False, board_path: str = "") -> str:
    """
    Delete copper from a PCB: tracks, arcs, vias, polygon pours, copper
    regions, fills or pour cutouts. Use it to rip up routing.

    Objects are picked by every filter given: kinds, net, layer and area,
    or a group's copper by designators. At least one must narrow the match;
    deleting all the copper on the board is refused. Only copper is ever
    touched: never pads, anything belonging to a component, keepouts, or
    objects on other layers (board outline, silkscreen, mechanical). The
    copper a pour poured goes with its pour. Locked objects are left alone
    and listed, unless include_locked. One undo step in Altium. Use dry_run
    first to see what would go.

    Deleting copper inside a pour leaves the pour as it was: repour it.
    Remove a via stitching group with Altium's own command rather than
    here, so the group goes too.

    Args:
        kinds (list): Some of "track", "arc", "via", "polygon", "region",
            "fill", "cutout" (a pour cutout). Empty: all but cutouts.
        net (str): Only objects on this net.
        layer (str): Only objects on this copper layer, by stack name or
            Altium's name ("Top Layer"); a via matches every layer it spans.
        area (list): [x1, y1, x2, y2] in mils from the board origin; only
            objects lying inside it.
        designators (list): Rip up a group's copper, as get_layout lists it:
            what lies inside the group's extent (grown by margin_mils, or
            area when given) plus the copper of its own nets (nets with no
            pad on another part) wherever it runs.
        margin_mils (float): See designators (default 40).
        include_locked (bool): Delete locked objects too.
        dry_run (bool): List what matches without deleting.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with matched, deleted, the first 50 objects (kind, net,
             layer, position in mils), and locked_skipped with the first
             20 locked objects left alone.
    """
    import pcb_edit

    board_path = long_path(board_path)
    params, error = pcb_edit.filters(kinds, net, layer, area, designators, margin_mils, include_locked)
    if error:
        return json.dumps({"success": False, "error": error})
    if not pcb_edit.narrowed(kinds, net, layer, area, designators):
        return json.dumps({"success": False, "error": (
            "Give at least one filter (kinds, net, layer, area or designators): this would delete all the "
            "copper on the board.")})
    logger.info(f"Deleting PCB objects {params} (dry run: {dry_run})")
    return await _edit_pcb_objects({**params, "action": "delete", "dry_run": "true" if dry_run else "false"},
                                   board_path)

@_tool()
async def modify_pcb_objects(ctx: Context, kinds: list = None, net: str = "", layer: str = "",
                             area: list = None, designators: list = None, margin_mils: float = 40,
                             width_mils: float = None, via_diameter_mils: float = None,
                             via_hole_mils: float = None, new_net: str = None, new_layer: str = "",
                             include_locked: bool = False, dry_run: bool = False, board_path: str = "") -> str:
    """
    Change copper on a PCB: the width of tracks and arcs, the size of vias,
    the net, or the layer.

    Objects are picked as for delete_pcb_objects, and at least one filter
    must narrow the match. Each change applies where it makes sense:
    width_mils to tracks and arcs, via_diameter_mils and via_hole_mils to
    vias, new_layer to tracks, arcs, fills and regions, new_net to all ("" removes
    the net). A via whose hole would not fit inside its diameter is left as
    it is and counted. A polygon given another net pours again. Locked
    objects are left alone unless include_locked. One undo step in Altium.

    Changed copper inside a pour leaves the pour as it was: repour it, and
    run DRC after changing widths or via sizes.

    Args:
        kinds, net, layer, area, designators, margin_mils, include_locked:
            The filters, as for delete_pcb_objects.
        width_mils (float): New width of tracks and arcs.
        via_diameter_mils, via_hole_mils (float): New via size; either alone
            is checked against each via's other size.
        new_net (str): New net; "" removes the net; leave out to keep it.
        new_layer (str): Copper layer to move tracks, arcs, fills and
            regions to.
        dry_run (bool): List what matches without changing it.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with matched, changed, unchanged (matched objects none of
             the changes applies to), vias_left_as_hole_would_not_fit,
             locked_skipped, and the first 50 objects as they were.
    """
    import pcb_edit

    board_path = long_path(board_path)
    params, error = pcb_edit.filters(kinds, net, layer, area, designators, margin_mils, include_locked)
    if error:
        return json.dumps({"success": False, "error": error})
    if not pcb_edit.narrowed(kinds, net, layer, area, designators):
        return json.dumps({"success": False, "error": (
            "Give at least one filter (kinds, net, layer, area or designators): this would change all the "
            "copper on the board.")})
    change, error = pcb_edit.changes(width_mils, via_diameter_mils, via_hole_mils, new_net, new_layer)
    if error:
        return json.dumps({"success": False, "error": error})
    logger.info(f"Modifying PCB objects {params}: {change} (dry run: {dry_run})")
    return await _edit_pcb_objects({**params, **change, "action": "modify",
                                    "dry_run": "true" if dry_run else "false"}, board_path)

MUTATING_COMMANDS.add("edit_pcb_objects")

async def _run_query(command: str, params: dict) -> Tuple[Optional[dict], str]:
    """Run a query command, answering Altium's parse error dialog if one opens.

    The dialogs are watched only while the command holds the bridge, and a
    query the watcher gives up on is stopped before the bridge is released
    (see AltiumBridge.execute_command). A stopped query leaves its temporary
    rule on the board, so query_restore takes that off after it.

    Altium's message loses its "at Line:n, Char:m": a position in the
    server's own query text, which wraps the expression given (A126)."""
    import pcb_query

    errors: list = []
    result, error = await _bridge_json(command, params, timeout=300,
                                       watcher=lambda abort: pcb_query.watch_errors(errors, abort))
    errors = [re.sub(r"\s*at Line:\s*\d+,\s*Char:\s*\d+", "", e) for e in errors]
    if errors and result is None:
        # Stopped mid-query (or failed after a dialog): take the temporary rule off
        _, restore_error = await _bridge_json("query_restore", {"board_path": params.get("board_path", "")})
        message = "Altium could not evaluate the expression: " + errors[0]
        if restore_error:
            message += (f". The temporary rule \"MCP query (temporary)\" could not be taken off the board "
                        f"({restore_error}); the next query call takes it off")
        return None, message
    if errors:
        return None, "Altium could not read the expression: " + "; ".join(errors)
    return result, error

@_tool(read_only=True)
async def query_objects(ctx: Context, expression: str, area: list = None, unit: str = "mil", limit: int = 200,
                        board_path: str = "") -> str:
    """
    Find PCB objects with Altium's own query language, as the PCB Filter
    panel and rule scopes use it.

    Examples: "IsVia And InNet('GND')", "IsTrack And OnTopLayer And
    (Width < 6mil)", "InComponent('U1') And IsPad", "IsPolygon",
    "InNetClass('Power')". A component is found by Name ("IsComponent And
    (Name = 'U1')"; there is no Designator property) and a pad by its full
    name ("IsPad And (Name = 'U1-3')"). Text is quoted with ' and compared
    as text: Name = 1 fails where Name = '1' works. Put each comparison in
    brackets: IsComponent And Footprint = 'X' is read as
    (IsComponent And Footprint) = 'X' and fails.

    An expression Altium cannot read or evaluate comes back as an error with
    Altium's message; the dialog it raises is answered, so Altium is not
    left waiting.

    Layers are named as the board names them in its layer stack
    (OnLayer('GND1')); Altium's generic names ('Mid Layer 1', 'Mechanical
    17') given to OnLayer(), ExistsOnLayer() or Layer = are translated to
    the board's, so both work. Each object gives both: layer (generic) and
    layer_name (the board's, when it has its own).

    The engine has no position properties (X, Y): give a box as area
    instead (clamped to Altium's design space, +-100,000 mil). It keeps the
    objects whose bounds touch the box, so a pour larger than the box is
    kept wherever its copper is.

    Give sizes with a unit (6mil, 0.15mm). The engine reads bare numbers in
    its own unit, which is not always the board's display unit, and a unit
    written inside the query is a syntax error; so each value with a unit is
    converted to the unit the engine uses on this board before the query
    runs. Decimals take a dot. Quoted text is sent as written, units and
    commas included (InNet('D0,1'), Comment = '4.7uF 2.2mm').

    The user's selection and an applied filter are left alone. The engine
    is asked through a disabled design rule named "MCP query (temporary)"
    that carries the expression as its scope and is on the board only while
    the call runs; the board's modified flag is put back. (The PCB Filter
    panel's own process is not used: with script projects installed
    globally it costs Altium about a hundred window handles a query, never
    freed.) As in the Filter panel, a polygon pour is matched too when one
    of its poured regions is. A comparison Altium cannot make (Name = 1,
    or one without brackets) matches nothing instead of failing.

    Args:
        expression (str): The query.
        area (list): Only objects touching [x1, y1, x2, y2], from the board
            origin in unit. Default the whole board.
        unit (str): "mil" (default) or "mm", for area.
        limit (int): How many objects to list in full, 0 to 1,000,000
            (0 lists none); matched counts all.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with matched, by_kind counts, and the objects: kind, name
             (component designator, pad, polygon, rule, net), net, layer,
             layer_name and bounds in mils from the board origin.
             expression_run is what the engine ran.
             copper_polygons_without_net counts matched pours with no net,
             which InNet() cannot find.
    """
    import pcb_query

    error = pcb_query.check(expression) or pcb_query.check_limit(limit)
    box, area_error = pcb_query.area_text(area, unit)
    if error or area_error:
        return json.dumps({"success": False, "error": error or area_error})
    in_mm, in_mil, values = pcb_query.with_units(pcb_query.layer_arguments(expression))
    result, error = await _run_query("query_objects", {
        "expr_mm": in_mm, "expr_mil": in_mil, "limit": int(limit), "area": box,
        "board_path": long_path(board_path)})
    if result is None:
        return json.dumps({"success": False, "error": error})
    # Altium gives some objects ObjectId 0, no kind, which the script can
    # only number (A161)
    by_kind = result.get("by_kind", {})
    if "object 0" in by_kind:
        by_kind["no object kind"] = by_kind.pop("object 0")
    for item in result.get("objects", []):
        if item.get("kind") == "object 0":
            item["kind"] = "no object kind"
    bare = pcb_query.bare_numbers(expression)
    if bare:
        result["warning"] = (f"{', '.join(bare)} has no unit, so the engine read it in "
                             f"{result.get('engine_unit') or 'its own unit'}. Give sizes with a unit.")
    if result.get("copper_polygons_without_net"):
        result["polygon_warning"] = (f"{result['copper_polygons_without_net']} copper polygon(s) have no net: "
                                     "InNet() and net filters cannot find them, and a repour removes their "
                                     "copper as dead copper if Remove Dead Copper is on.")
    if not result.get("matched"):
        result["note"] = ("Nothing matched. A comparison Altium cannot make also matches nothing: text is "
                          "quoted (Name = '1', not Name = 1) and each comparison goes in brackets "
                          "(IsComponent And (Footprint = 'X')).")
    return json.dumps(result, indent=2, ensure_ascii=False)

@_tool(read_only=True)
async def which_rule(ctx: Context, object_a: str, object_b: str = "", rule_kind: str = "clearance",
                     area_a: list = None, area_b: list = None, unit: str = "mil", board_path: str = "") -> str:
    """
    Which design rule applies to a PCB object, or between two, and whether
    they pass it: the rule the DRC picks (FindDominantRuleForObject or
    ...ForObjectPair) and the DRC's own test of it (Rule.ActualCheck, on
    a pair both ways round), so net scope and the clearance matrix count as
    they do in a DRC.

    Each object is a query expression (as for query_objects) that must match
    exactly one object, e.g. "IsPad And (Name = 'U1-3')". The engine has no
    X or Y, so narrow one down by position with area_a / area_b, e.g.
    object_a="IsVia And InNet('GND')", area_a=[1245, 795, 1255, 805].

    Args:
        object_a (str): Query expression for the object.
        object_b (str): Query expression for the other object of a pair
            rule; leave empty for a one-object rule (width, hole_size,
            routing_via, solder_mask_expansion, paste_mask_expansion,
            plane_connect).
        rule_kind (str): clearance (default), short_circuit, hole_to_hole,
            silk_to_silk, silk_to_mask, component_clearance, polygon_connect
            (pairs); or one of the one-object kinds above.
        area_a, area_b (list): Only objects touching [x1, y1, x2, y2] from the
            board origin, in unit, count for object_a / object_b.
        unit (str): "mil" (default) or "mm", for the areas.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with the object(s), distance_mils (edge to edge) for a
             pair, and the rule: name, descriptor, priority, enabled,
             scopes, gap_mils for clearance, and passes (Altium's own check)
             for the kinds the DRC tests.
    """
    import drc
    import pcb_query

    kind = rule_kind.strip().lower()
    error = pcb_query.check_rule_kind(kind, object_b)
    if error:
        return json.dumps({"success": False, "error": error})
    for expr in (object_a, object_b) if object_b.strip() else (object_a,):
        error = pcb_query.check(expr)
        if error:
            return json.dumps({"success": False, "error": error})
    box_a, error_a = pcb_query.area_text(area_a, unit)
    box_b, error_b = pcb_query.area_text(area_b, unit)
    if error_a or error_b:
        return json.dumps({"success": False, "error": error_a or error_b})
    a_mm, a_mil, _ = pcb_query.with_units(pcb_query.layer_arguments(object_a))
    b_mm, b_mil, _ = pcb_query.with_units(pcb_query.layer_arguments(object_b.strip()))
    result, error = await _run_query("which_rule", {
        "a_mm": a_mm, "a_mil": a_mil, "b_mm": b_mm, "b_mil": b_mil, "area_a": box_a, "area_b": box_b,
        "rule_kind": kind, "board_path": long_path(board_path)})
    if result is None:
        return json.dumps({"success": False, "error": error})
    drc.rule_distance(kind, result)
    note = pcb_query.rule_note(kind, result)
    if note:
        result["note"] = note
    return json.dumps(result, indent=2, ensure_ascii=False)

@_tool()
async def route_track(ctx: Context, net_name: str, layer: str, width_mils: float, points: list,
                      diagonal_first: bool = False, corner_chamfer_mils: float = 0,
                      dry_run: bool = False) -> str:
    """
    Add a routed track through waypoints on the focused PCB, every segment
    exactly 0, 45 or 90 degrees.

    Between two waypoints that are not in line, the track takes a straight
    leg and a 45 degree diagonal. The diagonal is computed from its own
    start point, so its x and y runs are equal: nothing is snapped on its
    own, which is what leaves stubs a few degrees off 45. Use this instead
    of placing track segments from run_altium_script, and run
    check_routing afterwards. It adds tracks only: no vias, and no DRC.

    Args:
        net_name (str): Net of the track; it must exist on the board.
        layer (str): Layer name as get_component_pins and check_routing
            report it, e.g. "Top Layer" or "Bottom Layer".
        width_mils (float): Track width in mils.
        points (list): Waypoints [[x, y], ...] in mils relative to the
            board origin, at least two: usually a pad centre, any bends,
            and the far pad or via centre.
        diagonal_first (bool): Put the diagonal at the start of each
            stretch instead of its end (default: straight, then diagonal).
        corner_chamfer_mils (float): Cut each right-angle corner between two
            straight legs with a 45 degree segment, setting back this far on
            each leg (at most half the shorter leg). 0 leaves them square.
        dry_run (bool): Only compute and return the segments.

    Returns:
        str: JSON with the segments in mils ([x1, y1, x2, y2]) and, unless
             dry_run, how many tracks were added.
    """
    logger.info(f"Routing {net_name} on {layer} through {len(points or [])} points")

    def coord(v):
        return int(round(float(v) * routing.COORD_PER_MIL))

    try:
        waypoints = [(coord(p[0]), coord(p[1])) for p in points]
    except (TypeError, ValueError, IndexError):
        return json.dumps({"success": False, "error": "points must be a list of [x, y] pairs in mils"})
    if len(waypoints) < 2:
        return json.dumps({"success": False, "error": "points needs at least two waypoints"})
    if width_mils <= 0:
        return json.dumps({"success": False, "error": "width_mils must be positive"})

    segments = routing.route(waypoints, diagonal_first, coord(corner_chamfer_mils))
    if not segments:
        return json.dumps({"success": False, "error": "the waypoints are all the same point"})
    result = {"segments_mils": [[routing.to_mils(v) for v in s] for s in segments]}
    if dry_run:
        return json.dumps({"success": True, "dry_run": True, **result}, indent=2)

    response = await altium_bridge.execute_command("create_route_tracks", {
        "net_name": net_name,
        "layer": layer,
        "width": coord(width_mils),
        "segments": ";".join("|".join(str(v) for v in s) for s in segments),
    })
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error routing track: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to add the track: {error_msg}", **result})

    created = response.get("result", {})
    if isinstance(created, dict):
        result.update({k: v for k, v in created.items() if k != "success"})
    return json.dumps({"success": True, **result}, indent=2)


# Board snapshot for the silkscreen tools. An export takes a few seconds, so
# views and option queries reuse it. Moves made through
# set_designator_positions are written into it, check_silkscreen always
# refreshes it, and it is re-exported once older than SILK_SNAPSHOT_SECONDS.
# Edits made by hand in Altium are seen after that, or with refresh=True.
SILK_SNAPSHOT_SECONDS = 900
_silk_snapshot = {"board": None, "time": 0.0}

async def _silk_board(refresh: bool = False):
    """The board's silkscreen geometry, exported from Altium when needed."""
    snap = _silk_snapshot
    if refresh or snap["board"] is None or time.time() - snap["time"] > SILK_SNAPSHOT_SECONDS:
        response = await altium_bridge.execute_command("export_silkscreen_data", {})
        if not response.get("success", False):
            raise RuntimeError(response.get("error", "Unknown error"))
        result = response.get("result", {})
        if isinstance(result, str):
            result = json.loads(result)
        text = read_altium_text(result["file"])
        snap["board"], snap["time"] = silkscreen.Board(text), time.time()
    return snap["board"]

async def _check_silk_drc(designators: list = None) -> dict:
    import drc

    params = {"designators": designators} if designators else {}
    response = await altium_bridge.execute_command("check_silkscreen", params)
    if not response.get("success", False):
        raise RuntimeError(response.get("error", "Unknown error"))
    result = response.get("result", {})
    result = json.loads(result) if isinstance(result, str) else result
    drc.silk_distances(result.get("violations", []))
    return result

def _group_silk_violations(drc: dict) -> dict:
    """Altium's per-object silk violations as {designator: [description]}."""
    grouped = {}
    for v in drc.get("violations", []):
        what = v.get("object", "")
        if v.get("owner"):
            what += f" {v['owner']}" + (f"-{v['detail']}" if v.get("object") == "Pad" and v.get("detail") else "")
        elif v.get("detail"):
            what += f" '{v['detail']}'"
        if "distance_mils" in v:
            what += f" ({v['distance_mils']} mil)"
        grouped.setdefault(v["designator"], []).append(f"{v['rule']}: {what}")
    return dict(sorted(grouped.items()))

def _silk_side(side, designators, board) -> str:
    """'T' or 'B' from a side argument, else from the first designator."""
    if side:
        s = str(side).strip().lower()
        if s in ("top", "t"):
            return "T"
        if s in ("bottom", "b", "bot"):
            return "B"
        raise ValueError("side must be 'top' or 'bottom'")
    for d in designators or ():
        c = board.components.get(d)
        if c is not None and c.side in ("T", "B"):
            return c.side
    return "T"

def _current_boxes(board, side=None) -> dict:
    return {d: (c.text_box, c.text_rotation) for d, c in board.components.items()
            if c.visible and c.side in ("T", "B") and (side is None or c.side == side)}

def _focus_around(board, designators, side, min_size=300.0):
    """Area showing the parts, their current labels, and some surroundings."""
    bb = silkscreen.focus_box(board, designators, side)
    if bb is None:
        return None
    for d in designators:
        c = board.components.get(d)
        if c is not None and c.side == side and c.visible:
            bb = silkscreen._union(bb, c.text_box)
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    hw, hh = max((bb[2] - bb[0]) / 2, min_size / 2), max((bb[3] - bb[1]) / 2, min_size / 2)
    return (cx - hw, cy - hh, cx + hw, cy + hh)

def _box_info(rect, rotation) -> dict:
    return {"x": round((rect[0] + rect[2]) / 2, 2), "y": round((rect[1] + rect[3]) / 2, 2),
            "rotation": round(rotation) % 360,
            "width": round(rect[2] - rect[0], 1), "height": round(rect[3] - rect[1], 1)}

SILK_VIEW_LEGEND = ("grid lines labelled in mils (board origin); copper = solder mask openings "
                    "(dark = vias); white = silk; grey names = part centres; yellow = designators; "
                    "red = designators with problems; cyan = the designators asked about, with a line "
                    "to their part; green numbered = options")

AUTOPLACE_POSITIONS = ["TopCenter", "CenterRight", "BottomCenter", "CenterLeft",
                       "TopLeft", "TopRight", "BottomLeft", "BottomRight"]
AUTOPLACE_ROTATIONS = {"component": 0, "horizontal": 1, "along_side": 2,
                       "along_axis": 3, "along_pins": 4, "klc": 5}
# The script's GUI defaults, used when there is no saved settings file
AUTOPLACE_DEFAULTS = {
    "failed_action": "center", "avoid_vias": True, "rotation_strategy": 5,
    "try_altered_rotation": True, "second_pass": True, "unhide_all": False,
    "auto_hide": [], "text_height_mils": 31.496, "stroke_width_mils": 5.906,
    "position_delta_mils": 16.535, "positions": AUTOPLACE_POSITIONS[:4],
}

def _to_mils(text: str):
    """'30mil', '0.8mm', '0.05in' or a bare number (mils) -> mils."""
    m = re.match(r"\s*([-+]?\d*\.?\d+)\s*(mil|mm|in)?\s*$", str(text), re.I)
    if not m:
        return None
    value, unit = float(m.group(1)), (m.group(2) or "mil").lower()
    return value * {"mil": 1.0, "mm": 1000 / 25.4, "in": 1000.0}[unit]

def _saved_autoplacer_settings() -> dict:
    """Options saved by the AutoPlaceSilkscreen GUI (AutoPlaceSilkscreen.ini in
    Altium's application data folder), in this tool's terms. Empty if none."""
    import configparser
    files = glob.glob(os.path.join(os.environ.get("APPDATA", ""), "Altium", "*", "AutoPlaceSilkscreen.ini"))
    if not files:
        return {}
    ini = configparser.ConfigParser()
    try:
        ini.read(max(files, key=os.path.getmtime))
        g = ini["General"]
    except (configparser.Error, KeyError):
        return {}
    flag = lambda key, default: g.get(key, "1" if default else "0").strip() in ("1", "true", "True")
    out = {
        "failed_action": {"0": "center", "1": "hide", "2": "restore"}.get(g.get("FailedPlacementOptions", "0"), "center"),
        "avoid_vias": flag("AvoidVias", True),
        "rotation_strategy": int(g.get("RotationStrategy", "5")),
        "try_altered_rotation": flag("TryAlteredRotation", True),
        "second_pass": flag("WiggleEnabled", True),
        "unhide_all": flag("UnhideAllDesignators", False),
        "auto_hide": [x.strip() for x in g.get("AutoHideList", "").split(",") if x.strip()]
                     if flag("AutoHideEnabled", False) else [],
        "text_height_mils": (_to_mils(g.get("FixedSize", "")) or 0) if flag("FixedSizeEnabled", True) else 0,
        "stroke_width_mils": (_to_mils(g.get("FixedWidth", "")) or 0) if flag("FixedWidthEnabled", True) else 0,
        "position_delta_mils": _to_mils(g.get("PositionDelta", "")) or AUTOPLACE_DEFAULTS["position_delta_mils"],
        "positions": [p for i, p in enumerate(AUTOPLACE_POSITIONS, 1) if flag(f"Position{i}", i <= 4)],
    }
    return out

@_tool()
async def auto_place_silkscreen(ctx: Context, designators: list = None, selected_only: bool = False,
                                failed_action: str = None, avoid_vias: bool = None,
                                rotation_strategy: str = None, positions: list = None,
                                try_altered_rotation: bool = None, second_pass: bool = None,
                                unhide_all: bool = None, auto_hide: list = None,
                                allow_under: list = None, text_height_mils: float = None,
                                stroke_width_mils: float = None, position_delta_mils: float = None,
                                component_outline_layer: str = None,
                                use_saved_settings: bool = True) -> str:
    """
    Bulk-place designators with the Silkscreen Auto Placer script - step 1 of
    silkscreen cleanup. Then finish by hand with the other silkscreen tools.

    Runs a headless port of the AutoPlaceSilkscreen script inside Altium. For
    every part, smallest first, it tries the enabled autopositions on an
    offset grid with shrinking text, then a retry pass (rotation flip, wider
    grid) and a 2nd-pass "wiggle" search up to 100 mil out. It avoids pads,
    component bodies, other silk and (optionally) vias, and keeps the Board
    Outline Clearance rule's distance from the board edge. Typically 80-95%
    of designators end up placed; the rest are handled per failed_action.
    Everything is one undo step. A whole-board run moves every designator:
    ask the user to save the board first.

    It is fast and good at the bulk, but it does not judge readability:
    labels can land far from their part (2nd-pass label blocks), next to a
    neighbour, or over open vias when avoid_vias is off. Always follow up:
    1. check_silkscreen - lists what needs work (failed designators, DRC,
       ambiguous or distant labels).
    2. view_silkscreen / get_designator_options - look at each problem area
       and find legal spots.
    3. set_designator_positions - place them (dry_run first for neighbours).

    Options default to the settings last saved by the script's GUI
    (AutoPlaceSilkscreen.ini) when use_saved_settings is on, else the GUI's
    defaults. Any argument given here overrides them.

    Args:
        designators (list, optional): Only place these designators. Omit for
            the whole board (or the selection with selected_only).
        selected_only (bool): Place only the components selected in Altium.
        failed_action (str): What to do with designators that could not be
            placed: "center" (centre them on their part, where
            check_silkscreen flags them), "hide", or "restore" (put them back
            where they were).
        avoid_vias (bool): Treat vias as obstacles.
        rotation_strategy (str): "component", "horizontal", "along_side",
            "along_axis", "along_pins" or "klc" (KLC style).
        positions (list): Autopositions to try, in order: TopCenter,
            CenterRight, BottomCenter, CenterLeft, TopLeft, TopRight,
            BottomLeft, BottomRight.
        try_altered_rotation (bool): Also try the text turned 90 degrees.
        second_pass (bool): Run the wider "wiggle" search for failures.
        unhide_all (bool): Show hidden designators first so they get placed;
            without it they are not tried (hidden_count).
        auto_hide (list): Designator prefixes to hide instead of placing,
            e.g. ["TP", "MT", "FID"]; [] hides none.
        allow_under (list): Designators whose bodies silk may cover.
        text_height_mils (float): Fixed text height; 0 = size from the part
            (shrinks to 25 mil when needed).
        stroke_width_mils (float): Fixed stroke width; 0 = from the height.
        position_delta_mils (float): Extra gap between autoposition and part.
        component_outline_layer (str): Mechanical layer holding component
            bodies (default "Mechanical 13" or a "Component Outline" layer).
        use_saved_settings (bool): Start from the GUI's saved settings.

    Returns:
        str: JSON with placed/failed counts per pass, the failed designators,
             the settings used and the next step.
    """
    settings = dict(AUTOPLACE_DEFAULTS)
    source = "script defaults"
    if use_saved_settings:
        saved = _saved_autoplacer_settings()
        if saved:
            settings.update(saved)
            source = "saved GUI settings (AutoPlaceSilkscreen.ini)"
    overrides = {"failed_action": failed_action, "avoid_vias": avoid_vias,
                 "try_altered_rotation": try_altered_rotation, "second_pass": second_pass,
                 "unhide_all": unhide_all, "auto_hide": auto_hide,
                 "text_height_mils": text_height_mils, "stroke_width_mils": stroke_width_mils,
                 "position_delta_mils": position_delta_mils, "positions": positions}
    settings.update({k: v for k, v in overrides.items() if v is not None})
    if rotation_strategy is not None:
        key = str(rotation_strategy).strip().lower().replace(" ", "_")
        if key.isdigit() and 0 <= int(key) <= 5:
            settings["rotation_strategy"] = int(key)
        elif key in AUTOPLACE_ROTATIONS:
            settings["rotation_strategy"] = AUTOPLACE_ROTATIONS[key]
        else:
            return json.dumps({"success": False, "error": f"rotation_strategy must be one of {list(AUTOPLACE_ROTATIONS)}"})
    if settings["failed_action"] not in ("center", "hide", "restore"):
        return json.dumps({"success": False, "error": "failed_action must be center, hide or restore"})
    order = {p.lower(): p for p in AUTOPLACE_POSITIONS}
    try:
        settings["positions"] = [order[str(p).strip().lower()] for p in settings["positions"]]
    except KeyError as e:
        return json.dumps({"success": False, "error": f"unknown position {e}; use {AUTOPLACE_POSITIONS}"})
    if not settings["positions"]:
        return json.dumps({"success": False, "error": "enable at least one position"})

    params = {k: v for k, v in settings.items() if k not in ("auto_hide", "positions",
                                                             "text_height_mils", "stroke_width_mils")}
    params.update({
        "positions": settings["positions"],
        "fixed_size_mils": float(settings["text_height_mils"] or 0),
        "fixed_width_mils": float(settings["stroke_width_mils"] or 0),
        "selected_only": bool(selected_only),
    })
    # Arrays are only sent when non-empty: the script reads '"key": []' as absent
    for key, value in (("designators", designators), ("auto_hide", settings["auto_hide"]),
                       ("allow_under", allow_under)):
        if value:
            params[key] = [str(v) for v in value]
    if component_outline_layer:
        params["outline_layer"] = component_outline_layer

    logger.info(f"auto_place_silkscreen ({source}): {params}")
    response = await altium_bridge.execute_command("auto_place_silkscreen", params, timeout=1800)
    _silk_snapshot["board"] = None      # every designator may have moved
    if not response.get("success", False):
        return json.dumps({"success": False, "error": f"Auto placer failed: {response.get('error', 'Unknown error')}"})
    result = response.get("result", {})
    if isinstance(result, str):
        result = json.loads(result)
    if not result.get("outline_layer_found"):
        result["warning"] = ("no component outline layer found - component bodies were not treated "
                             "as obstacles; pass component_outline_layer")
    result.pop("outline_layer_found", None)
    names = {v: k for k, v in AUTOPLACE_ROTATIONS.items()}
    result["settings"] = dict(settings, rotation_strategy=names[settings["rotation_strategy"]], source=source)
    result["next"] = ("Run check_silkscreen, then fix what it lists with view_silkscreen, "
                      "get_designator_options and set_designator_positions.")
    return json.dumps(result, indent=2)

@_tool(read_only=True)
async def check_silkscreen(ctx: Context, designators: list = None, preview: bool = False):
    """
    Find the designators that need work. Start and finish silkscreen cleanup
    with this.

    Two parts:
    - drc: each designator is tested with Altium's own Silk To Silk
      Clearance, Silk To Solder Mask Clearance and Board Outline Clearance
      rules (Rule.ActualCheck, the test a batch DRC runs) against nearby
      silk, copper, mask objects and the board edge. Ground truth for
      fabrication.
    - quality: problems DRC does not flag - text far from its part or closer
      to another part of the same type, over another part's body or under its
      own (e.g. left on top of its part by an auto-placer), off the board, or
      rotated to read upside down.
    needs_attention lists every designator with either kind of problem;
    hidden_count counts designators whose display is turned off; "hidden"
    names them when designators are given.

    Args:
        designators (list, optional): Designators to check. Omit for all.
        preview (bool): Also return a whole-board view with the problem
            designators in red (default False).

    Returns:
        JSON with needs_attention, drc and quality (both grouped by
        designator), hidden_count, plus optional view image(s).
    """
    try:
        drc = await _check_silk_drc(designators)
        board = await _silk_board(refresh=True)
    except Exception as e:
        return json.dumps({"success": False, "error": f"Failed to check silkscreen: {e}"})

    scope = designators or list(board.components)
    boxes = {d: b for d, b in _current_boxes(board).items() if d in scope}
    quality = {d: p for d, p in silkscreen.evaluate(board, boxes, geometry=False).items() if p}
    # Labels in an intact label block are linked to their parts: distance and
    # "reads as" problems do not apply. A disturbed block is a problem itself.
    blocks = []
    for rec in _load_blocks(board.file):
        broken = label_blocks.check_record(board, rec)
        blocks.append({"parts": rec["members"], "link": rec["link"], "intact": not broken,
                       **({"marker": rec["marker"]} if rec.get("marker") else {}),
                       **({"problems": broken} if broken else {})})
        for d in rec["members"]:
            if d not in scope:
                continue
            if broken:
                quality.setdefault(d, []).append("label block broken: " + "; ".join(broken))
            elif d in quality:
                keep = [p for p in quality[d] if not label_blocks.is_association_problem(p)]
                if keep:
                    quality[d] = keep
                else:
                    del quality[d]
    grouped = _group_silk_violations(drc)
    attention = sorted(set(grouped) | set(quality))
    summary = {
        "board": board.file,
        "checked_count": drc.get("checked_count"),
        "needs_attention_count": len(attention),
        "needs_attention": attention,
        "drc_violation_count": drc.get("violation_count"),
        "drc": grouped,
        "quality": quality,
    }
    hidden = sorted(d for d in scope if d in board.components and not board.components[d].visible)
    summary["hidden_count"] = len(hidden)
    if designators and hidden:
        summary["hidden"] = hidden
    unchecked = [name for tag, name in silkscreen.SILK_RULES.items() if tag not in board.silk_rules_on]
    if unchecked:       # the board has no enabled rule of these
        summary["drc_not_checked"] = unchecked
    if blocks:
        summary["label_blocks"] = blocks
    if drc.get("missing_designators"):
        summary["missing_designators"] = drc["missing_designators"]
    text = json.dumps(summary, indent=2)
    if not preview:
        return text
    images = []
    for side in ("T", "B"):
        side_boxes = {d: b for d, b in boxes.items() if board.components[d].side == side}
        if side_boxes:
            images.append(MCPImage(data=silkscreen.render_view(
                board, side_boxes, side=side, problems=attention, max_px=1600), format="png"))
    return [text] + images

@_tool(read_only=True)
async def view_silkscreen(ctx: Context, designators: list = None, region: list = None,
                          side: str = None, grid_mils: float = 0, refresh: bool = False):
    """
    Look at the silkscreen around some designators or in a region.

    Renders one board side cleanly - no Altium UI, no copper clutter - with a
    grid labelled in mils (board-origin coordinates, the same ones
    set_designator_positions takes), so a free spot can be read straight off
    the image. Shows solder mask openings, silk, part names at their centres,
    every designator box, and marks designators whose current spot has a
    problem in red. The designators asked about are cyan with a line to
    their part.

    Uses the board snapshot (refreshed by check_silkscreen, updated by
    set_designator_positions, at most 5 minutes old). Pass refresh=True after
    editing the board by hand in Altium.

    Args:
        designators (list, optional): Zoom to these parts and highlight them.
        region (list, optional): [x_min, y_min, x_max, y_max] in mils to show
            instead. Omit both for the whole board.
        side (str, optional): "top" or "bottom". Default: the side of the
            first designator, else top.
        grid_mils (float): Grid spacing; 0 picks one to suit the zoom.
        refresh (bool): Re-export the board from Altium first.

    Returns:
        JSON (view bounds, grid, legend, problems of the designators in view)
        plus the image.
    """
    try:
        board = await _silk_board(refresh)
        s = _silk_side(side, designators, board)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})

    if region:
        if len(region) != 4:
            return json.dumps({"success": False, "error": "region must be [x_min, y_min, x_max, y_max]"})
        x0, y0, x1, y1 = (float(v) for v in region)
        focus, margin = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), 0.0
    elif designators:
        focus, margin = _focus_around(board, designators, s), 60.0
        if focus is None:
            return json.dumps({"success": False, "error": f"none of {designators} is on the {s} side"})
    else:
        focus, margin = None, 40.0

    boxes = _current_boxes(board, s)
    if focus is not None:
        view = (focus[0] - margin, focus[1] - margin, focus[2] + margin, focus[3] + margin)
        boxes = {d: b for d, b in boxes.items()
                 if not (b[0][2] < view[0] or b[0][0] > view[2] or b[0][3] < view[1] or b[0][1] > view[3])}
    problems = _block_exempt(board, {d: p for d, p in silkscreen.evaluate(board, boxes).items() if p})
    png = silkscreen.render_view(board, _current_boxes(board, s), focus=focus, side=s,
                                 targets=designators or (), problems=problems,
                                 margin=margin, grid=grid_mils or None)
    info = {
        "side": "top" if s == "T" else "bottom",
        "designators_in_view": len(boxes),
        "legend": SILK_VIEW_LEGEND,
        "problems": problems,
    }
    if focus is not None:
        info["view_mils"] = [round(v, 1) for v in view]
    return [json.dumps(info, indent=2), MCPImage(data=png, format="png")]

@_tool(read_only=True)
async def get_designator_options(ctx: Context, designators: list, count: int = 5,
                                 max_gap_mils: float = 50, min_height_mils: float = 0,
                                 refresh: bool = False):
    """
    Legal spots for designators, ranked, drawn as numbered boxes.

    For each designator: its current spot and what is wrong with it, then up
    to `count` distinct legal positions around its part - clear of silk, solder
    mask openings, untented vias, the board edge and every other designator
    where it is now, readable, and nearer its own part than any other part of
    the same type. Ranked by: close to the part, above > left/right > below,
    text along the part's long axis, centred. Pick one (or use the image to
    judge a better spot) and apply it with set_designator_positions using the
    option's x, y and rotation.

    The designators asked about are not obstacles to each other: when placing
    neighbours, check the chosen spots together with
    set_designator_positions(dry_run=True) first. When a designator has no
    legal spot, blocked_by says what is in the way: ask again together with
    the neighbouring designators (so they can move to make room), allow
    smaller text (min_height_mils), or place its row's designators as a
    block with get_label_block_options. Do not hide designators to get rid
    of problems; only mounting holes and fiducials go without one.

    Args:
        designators (list): Designators to find spots for.
        count (int): Options per designator (default 5).
        max_gap_mils (float): Furthest the text may sit from its part's pads
            and silk (default 50).
        min_height_mils (float): Also offer smaller text, down to this height,
            in 5 mil steps (0 = current size only).
        refresh (bool): Re-export the board from Altium first.

    Returns:
        JSON per designator (current spot + problems, options with n, x, y,
        rotation, side, gap_mils and height when reduced, or blocked_by) plus
        an image per board side with the options numbered.
    """
    try:
        board = await _silk_board(refresh)
    except Exception as e:
        return json.dumps({"success": False, "error": f"Failed to export silkscreen data: {e}"})
    scope, skipped = silkscreen.split_scope(board, designators or [])
    if not scope:
        return json.dumps({"success": False, "error": "no placeable designators", "skipped": skipped})

    opts = silkscreen.Options(max_gap=max_gap_mils, min_height=min_height_mils or None)
    found = silkscreen.options_for(board, scope, count=max(1, count), options=opts)
    current = silkscreen.evaluate(board, {d: (board.components[d].text_box,
                                              board.components[d].text_rotation) for d in scope})
    result = {}
    for d in scope:
        c = board.components[d]
        entry = {"current": dict(_box_info(c.text_box, c.text_rotation), problems=current[d])}
        entry["options"] = []
        for i, cand in enumerate(found[d]["options"], 1):
            o = {"n": i, "x": round(cand.center[0], 2), "y": round(cand.center[1], 2),
                 "rotation": round(cand.rotation) % 360,
                 "side": silkscreen.SIDE_NAMES.get(cand.side_name, cand.side_name),
                 "gap_mils": round(silkscreen._rect_rect_dist(cand.rect, c.extent), 1)}
            if cand.note == "reduced height":
                o["height"] = cand.height
                o["stroke_width"] = cand.stroke
            entry["options"].append(o)
        if found[d]["blocked_by"]:
            entry["blocked_by"] = found[d]["blocked_by"]
        result[d] = entry
    out = {"designators": result, "legend": SILK_VIEW_LEGEND}
    if skipped:
        out["skipped"] = skipped
    images = []
    for side in ("T", "B"):
        on_side = [d for d in scope if board.components[d].side == side]
        if not on_side:
            continue
        png = silkscreen.render_view(board, _current_boxes(board, side),
                                     focus=_focus_around(board, on_side, side), margin=60.0, side=side,
                                     targets=on_side, problems=[d for d in on_side if current[d]],
                                     options={d: found[d]["options"] for d in on_side})
        images.append(MCPImage(data=png, format="png"))
    return [json.dumps(out, indent=2)] + images

@_tool()
async def set_designator_positions(ctx: Context, placements: list, dry_run: bool = False,
                                   verify: bool = True) -> str:
    """
    Place designators - by coordinates or relative to their part - and get a
    verdict for each.

    Each placement is either
    - absolute: x, y = centre of the text box in mils (board origin), as read
      off view_silkscreen or taken from get_designator_options, or
    - relative: side = "above" | "below" | "left" | "right" | "inside" of its
      own part, with gap (mils from the part's pads/silk; default just clear
      of them) and offset (slide along that side, +x or +y).
    Optional on both: rotation (0/90 top, 0/270 bottom read correctly;
    default keeps a readable current rotation), height and stroke_width
    (mils), visible (show/hide - hide only mounting holes and fiducials;
    designators with no room go in a label block, see
    get_label_block_options). A placement with only visible changes
    nothing else; only rotation/height keeps the current centre.

    dry_run=True changes nothing: every placement is checked against silk,
    mask openings, the board edge, other designators where they are now and
    each other, plus placement quality. Use it to test a set of neighbours
    together before applying.

    Otherwise all moves are one undo step, and with verify (default) each
    moved designator is then checked with Altium's own silk rules and for
    quality. ok=true means clean. The moves only go to the board the
    snapshot was read from: if another PCB has been focused since, nothing
    moves and the error names both boards.

    Args:
        placements (list): Dicts with designator plus x/y or side (gap,
            offset), and optional rotation, height, stroke_width, visible.
        dry_run (bool): Only check the placements.
        verify (bool): After moving, run Altium's silk DRC on the moved
            designators (default True).

    Returns:
        str: JSON with one verdict per designator: final x, y, rotation,
             ok and problems.
    """
    try:
        board = await _silk_board()
    except Exception as e:
        return json.dumps({"success": False, "error": f"Failed to export silkscreen data: {e}"})

    errors, resolved, entries = [], {}, []
    for idx, p in enumerate(placements or []):
        des = str(p.get("designator", "")).strip() if isinstance(p, dict) else ""
        if not des or des not in board.components:
            errors.append(f"placements[{idx}]: unknown designator {des!r}")
            continue
        if "|" in des:
            errors.append(f"placements[{idx}]: designator must not contain '|'")
            continue
        if board.components[des].side not in ("T", "B"):
            # as get_designator_options reports it: the checks know only the two overlays
            errors.append(f"placements[{idx}]: {des}: designator not on an overlay layer")
            continue
        if ("x" in p) != ("y" in p):
            errors.append(f"placements[{idx}]: give both x and y, or neither")
            continue
        try:
            rect, rot, height, stroke = silkscreen.resolve_placement(board, p)
        except (TypeError, ValueError) as e:
            errors.append(f"placements[{idx}]: {e}")
            continue
        visible = p.get("visible")
        resolved[des] = (rect, rot, visible)
        cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
        size = f"{height:g}" if p.get("height") is not None else ""
        width = f"{stroke:g}" if p.get("height") is not None or p.get("stroke_width") is not None else ""
        vis = "" if visible is None else ("1" if visible else "0")
        if silkscreen.only_visibility(p):
            # Altium leaves the text where and as it is (A123)
            entries.append(f"{des}||||||{vis}")
            continue
        entries.append(f"{des}|{cx:.3f}|{cy:.3f}|{rot:g}|{size}|{width}|{vis}")
    if errors:
        return json.dumps({"success": False, "error": "; ".join(errors)})
    if not entries:
        return json.dumps({"success": False, "error": "No placements provided"})

    shown = {d: (r, rot) for d, (r, rot, vis) in resolved.items()
             if vis is not False and (vis or board.components[d].visible)}
    if dry_run:
        problems = silkscreen.evaluate(board, shown, hiding=set(resolved) - set(shown))
        verdicts = {d: dict(_box_info(r, rot), ok=not problems.get(d), problems=problems.get(d, []))
                    for d, (r, rot) in shown.items()}
        for d in set(resolved) - set(shown):
            verdicts[d] = {"hidden": True}
        return json.dumps({"dry_run": True, "all_ok": all(v.get("ok", True) for v in verdicts.values()),
                           "designators": verdicts}, indent=2)

    params = {"placements": entries}
    if board.file:
        # Altium refuses the moves if another PCB is focused by now
        params["board"] = board.file.replace("\\", "/")
    response = await altium_bridge.execute_command("place_designators", params)
    if not response.get("success", False):
        return json.dumps({"success": False, "error": f"Failed to move designators: {response.get('error', 'Unknown error')}"})
    result = response.get("result", {})
    if isinstance(result, str):
        result = json.loads(result)

    # Keep the snapshot in step with what Altium reports
    final = {}
    for item in result.get("designators", []):
        c = board.components.get(item["designator"])
        if c is None:
            continue
        cx, cy, w, h = item["cx"], item["cy"], item["width"], item["height"]
        c.text_rotation = item["rotation"]
        c.text_height = item.get("text_height", c.text_height)
        c.stroke = item.get("stroke_width", c.stroke)
        c.text_box = silkscreen.ink_box((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
                                        c.stroke, c.truetype)
        c.visible = item.get("visible", c.visible)
        c.autopos = 0
        final[c.designator] = c

    verdicts = {}
    moved = sorted(d for d, c in final.items() if c.visible)
    grouped = {}
    if verify and moved:
        try:
            grouped = _group_silk_violations(await _check_silk_drc(moved))
        except Exception as e:
            grouped = {d: [f"DRC check failed: {e}"] for d in moved}
    quality = silkscreen.evaluate(board, {d: (final[d].text_box, final[d].text_rotation) for d in moved},
                                  geometry=False)
    for d, c in sorted(final.items()):
        if not c.visible:
            verdicts[d] = {"hidden": True}
            continue
        problems = grouped.get(d, []) + quality.get(d, [])
        verdicts[d] = dict(_box_info(c.text_box, c.text_rotation), ok=not problems, problems=problems)
        if c.text_height:
            verdicts[d]["text_height"] = c.text_height
    out = {"moved_count": len(final), "verified": bool(verify),
           "all_ok": all(v.get("ok", True) for v in verdicts.values()), "designators": verdicts}
    if result.get("missing_designators"):
        out["missing_designators"] = result["missing_designators"]
    return json.dumps(out, indent=2)

# Label blocks applied with place_label_block, per board file, so that
# check_silkscreen can tell a block's labels from labels that wandered off.
# Kept in the exchange folder, never next to the board.
SILK_BLOCKS_FILE = EXCHANGE_DIR / "silk_label_blocks.json"
_block_options_cache = {}

def _load_blocks(board_file: str) -> list:
    try:
        data = json.loads(SILK_BLOCKS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return data.get(board_file.lower(), [])

def _save_blocks(board_file: str, records: list):
    try:
        data = json.loads(SILK_BLOCKS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data[board_file.lower()] = records
    SILK_BLOCKS_FILE.write_text(json.dumps(data, indent=1), encoding="utf-8")

def _update_snapshot_graphics(removed_records: list, added_option):
    """Keep the board snapshot in step with link graphics just drawn or
    deleted, instead of exporting the whole board again (every export leaks
    memory in Altium's script engine)."""
    board = _silk_snapshot["board"]
    if board is None:
        return
    for r in removed_records:
        label_blocks.drop_graphics(board, r["side"], r["graphics"])
    if added_option is not None and added_option.graphics:
        board._parse("\n".join(label_blocks.graphics_lines(added_option.side, added_option.graphics)))

def _replaced_graphics(records: list, members: list) -> list:
    """Link graphics of earlier blocks of these parts (placing replaces them)."""
    return [g for r in records if set(r["members"]) & set(members) for g in r["graphics"]]

def _block_members(board, designators: list, whole_row: bool = True) -> list:
    """The parts of a block: one designator stands for its whole row unless
    whole_row is off."""
    names = [str(d).strip() for d in designators or []]
    missing = [d for d in names if d not in board.components]
    if missing:
        raise ValueError(f"not on the board: {missing}")
    if len(names) == 1 and whole_row:
        return label_blocks.find_row(board, names[0])[1]
    return names

def _block_exempt(board, problems: dict) -> dict:
    """problems without the distance and "reads as" problems of labels in
    intact label blocks (their link answers those)."""
    out = dict(problems)
    for rec in _load_blocks(board.file):
        if label_blocks.check_record(board, rec):
            continue
        for d in rec["members"]:
            if d in out:
                keep = [p for p in out[d] if not label_blocks.is_association_problem(p)]
                if keep:
                    out[d] = keep
                else:
                    del out[d]
    return out

def _block_image(board, option) -> bytes:
    side = option.side
    boxes = {d: b for d, b in _current_boxes(board, side).items() if d not in option.members}
    for d, (rect, rot, _, _) in option.labels.items():
        boxes[d] = (rect, rot)
    focus = label_blocks._bounds(
        [label_blocks._bounds(board.components[d].extent for d in option.members), option.rect] +
        [r for g in option.graphics for r in label_blocks._graphic_rects(g)])
    return silkscreen.render_view(board, boxes, focus=focus, side=side, targets=option.members,
                                  margin=60.0, graphics=option.graphics)

@_tool(read_only=True)
async def get_label_block_options(ctx: Context, designators: list, count: int = 3,
                                  min_height_mils: float = 25, max_distance_mils: float = 500,
                                  link: str = "auto", whole_row: bool = True, refresh: bool = False):
    """
    Place a row of parts' designators together as a block, when they do not
    fit next to their parts one by one. Use this instead of hiding
    designators (only mounting holes and fiducials go without one).

    Parts in a row get their designators in a row too, in the same order,
    even some way off. Give one designator to use the whole row it belongs
    to (parts side by side along x or y, similar size across the row, gaps
    up to 50 mil), or list the parts yourself. For a block of just one part
    (its label alone, linked to it), give it with whole_row=False.

    Each option is a block of labels - across the row (in line with each
    part when the pitch allows, else side by side) or end to end along it -
    clear of silk, mask openings, the board edge, other designators and part
    bodies, plus a link when it is not right against the row:
    - leader: a silk line with an arrowhead from the block to the parts;
    - index: matching markers - a capital letter in a circle (then square,
      then triangle) - next to the block and next to the parts.
    Ranked: no link, then leader, then index; nearer and larger text first.
    Apply one with place_label_block.

    Args:
        designators (list): One designator (its row is used) or the block's parts.
        count (int): Options to return (default 3).
        min_height_mils (float): Smallest text allowed (default 25).
        max_distance_mils (float): Furthest the block may sit from the parts (default 500).
        link (str): "auto" (cheapest), "none", "leader" or "index".
        whole_row (bool): With one designator, use its whole row (default)
            or just that part.
        refresh (bool): Re-export the board from Altium first.

    Returns:
        JSON with the parts in order and the numbered options, plus an image
        per option (block labels cyan with lines to their parts, link magenta).
    """
    if link not in ("auto", "none", "leader", "index"):
        return json.dumps({"success": False, "error": "link must be auto, none, leader or index"})
    try:
        board = await _silk_board(refresh)
        members = _block_members(board, designators, whole_row)
        records = _load_blocks(board.file)
        used = label_blocks.used_markers(board, records)
        axis, members, options = label_blocks.block_options(
            board, members, count=max(1, count), min_height=min_height_mils,
            max_distance=max_distance_mils, link=link, used_markers=used,
            ignore=_replaced_graphics(records, members))
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    _block_options_cache[(board.file.lower(), tuple(members))] = {
        "time": _silk_snapshot["time"], "options": options,
        "params": dict(min_height=min_height_mils, max_distance=max_distance_mils, link=link)}
    out = {"parts": members, "row_axis": axis,
           "options": [o.to_dict(i) for i, o in enumerate(options, 1)]}
    if not options:
        out["note"] = ("no block fits; allow a longer max_distance_mils or smaller text, or move "
                       "other designators out of the way first")
    return [json.dumps(out, indent=2)] + [MCPImage(data=_block_image(board, o), format="png") for o in options]

@_tool()
async def place_label_block(ctx: Context, designators: list, option: int = 1,
                            whole_row: bool = True) -> str:
    """
    Apply a label block from get_label_block_options: move the parts'
    designators into the block (shown, at the block's text size) and draw
    its link on the silkscreen, then check both with Altium's rules. An
    earlier block of any of these parts is replaced (its link removed).

    Args:
        designators (list): The same designators given to get_label_block_options.
        option (int): Which option (default 1).
        whole_row (bool): As given to get_label_block_options.

    Returns:
        JSON: the block's parts, link and marker, ok, and any Altium
        violations of the labels or the link graphics.
    """
    try:
        board = await _silk_board()
        members = _block_members(board, designators, whole_row)
        axis = label_blocks.row_axis(board, members)
        members = sorted(members, key=lambda d: label_blocks._reading_key(board.components[d], axis))
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    records = _load_blocks(board.file)
    key = (board.file.lower(), tuple(members))
    cached = _block_options_cache.get(key)
    note = None
    if cached is None or cached["time"] != _silk_snapshot["time"]:
        params = cached["params"] if cached else {}
        _, _, options = label_blocks.block_options(
            board, members, count=max(3, option), used_markers=label_blocks.used_markers(board, records),
            ignore=_replaced_graphics(records, members), **params)
        note = "board changed since the options were listed - recomputed them"
    else:
        options = cached["options"]
    if not 1 <= option <= len(options):
        return json.dumps({"success": False, "error": f"option {option} does not exist ({len(options)} options)",
                           "note": note})
    opt = options[option - 1]

    old = [r for r in records if set(r["members"]) & set(members)]
    items = []
    for r in old:
        items += label_blocks.to_items(r["side"], r["graphics"], "-")
    items += label_blocks.to_items(opt.side, opt.graphics, "+")

    moved = json.loads(await set_designator_positions(ctx, opt.placements(), verify=False))
    if "designators" not in moved:
        return json.dumps({"success": False, "error": moved.get("error", "moving the labels failed")})
    graphic_problems = []
    if items:
        response = await altium_bridge.execute_command(
            "edit_silk_graphics", {"items": items, "board": board.file.replace("\\", "/")})
        if not response.get("success", False):
            _silk_snapshot["board"] = None
            return json.dumps({"success": False, "error": f"labels moved, but drawing the link failed: "
                                                          f"{response.get('error', 'Unknown error')}"})
        result = response.get("result", {})
        if isinstance(result, str):
            result = json.loads(result)
        graphic_problems = [f"{v['rule']}: {v['object']} {v.get('owner', '')} {v.get('detail', '')}".strip()
                            for v in result.get("violations", [])]
        if result.get("not_found"):
            graphic_problems.append(f"old link graphics not found: {result['not_found']}")
        _update_snapshot_graphics(old, opt)
    try:
        label_problems = _group_silk_violations(await _check_silk_drc(list(members)))
    except Exception as e:
        label_problems = {d: [f"DRC check failed: {e}"] for d in members}

    records = [r for r in records if r not in old] + [label_blocks.record(opt)]
    _save_blocks(board.file, records)
    out = {"parts": members, "summary": opt.summary, "link": opt.link,
           "ok": not label_problems and not graphic_problems,
           "label_problems": label_problems, "link_problems": graphic_problems}
    if opt.marker:
        out["marker"] = {"letter": opt.marker[0], "shape": opt.marker[1]}
    if old:
        out["replaced_blocks"] = [r["members"] for r in old]
    if note:
        out["note"] = note
    return json.dumps(out, indent=2)

@_tool()
async def remove_label_block(ctx: Context, designators: list) -> str:
    """
    Remove the label block of these parts: its link graphics (leader or
    index markers) are deleted; the designators stay where they are, ready
    to be placed again.

    Args:
        designators (list): Any of the block's parts.

    Returns:
        JSON with the removed block's parts and link.
    """
    try:
        board = await _silk_board()
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    records = _load_blocks(board.file)
    names = {str(d).strip() for d in designators or []}
    old = [r for r in records if names & set(r["members"])]
    if not old:
        return json.dumps({"success": False, "error": f"no label block holds any of {sorted(names)}"})
    items = [i for r in old for i in label_blocks.to_items(r["side"], r["graphics"], "-")]
    if items:
        response = await altium_bridge.execute_command(
            "edit_silk_graphics", {"items": items, "board": board.file.replace("\\", "/")})
        if not response.get("success", False):
            _silk_snapshot["board"] = None
            return json.dumps({"success": False, "error": response.get("error", "Unknown error")})
        _update_snapshot_graphics(old, None)
    _save_blocks(board.file, [r for r in records if r not in old])
    return json.dumps({"removed": [{"parts": r["members"], "link": r["link"]} for r in old]}, indent=2)

@_tool()
async def place_vias(ctx: Context, vias: list, diameter_mils: float, hole_mils: float,
                     net: str = "", start_layer: str = "Top Layer", end_layer: str = "Bottom Layer",
                     board_path: str = "") -> str:
    """
    Add vias to a PCB: stitching, fan-out, or a via at the end of a track.

    Args:
        vias (list): Via positions in mils relative to the board origin,
            each [x, y] or an object {"x": .., "y": .., "net": ..,
            "diameter_mils": .., "hole_mils": .., "start_layer": ..,
            "end_layer": ..} whose keys override the defaults below for
            that via.
        diameter_mils (float): Via pad diameter.
        hole_mils (float): Drill diameter, smaller than diameter_mils.
        net (str): Net of the vias; it must exist on the board. Empty for
            vias without a net.
        start_layer (str): Layer the via starts on, e.g. "Top Layer".
        end_layer (str): Layer it ends on, e.g. "Bottom Layer". Set both for
            a blind or buried via.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Every net and layer is checked before anything is added, so a bad entry
    adds nothing. Run run_drc afterwards: a via is not checked against
    clearance when it is placed.

    Returns:
        str: JSON with how many vias were added.
    """
    board_path = long_path(board_path)
    records, error = routing.via_records(vias, diameter_mils, hole_mils, net, start_layer, end_layer)
    if error:
        return json.dumps({"success": False, "error": error})

    logger.info(f"Placing {len(records)} vias")
    response = await altium_bridge.execute_command("create_vias", {
        "vias": ";".join(records), "board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False,
                           "error": f"Failed to add the vias: {response.get('error', 'unknown error')}"})
    result = response.get("result", {})
    return json.dumps(result, indent=2) if not isinstance(result, str) else result

# Changes the design: a timeout leaves its outcome unknown, so no blind retry
MUTATING_COMMANDS.add("create_vias")


def _check_area(area, what="area"):
    """[x1, y1, x2, y2] in mils as floats, or an error message."""
    if not isinstance(area, (list, tuple)) or len(area) != 4:
        return None, f"{what} must be [x1, y1, x2, y2] in mils"
    try:
        a = [float(v) for v in area]
    except (TypeError, ValueError):
        return None, f"{what} must hold four numbers"
    if not all(math.isfinite(v) and abs(v) <= pcb_layout.LIMIT_MILS for v in a):
        return None, f"{what} must lie within ±{pcb_layout.LIMIT_MILS} mil"
    if a[0] >= a[2] or a[1] >= a[3]:
        return None, f"{what} must have x1 < x2 and y1 < y2"
    return a, ""


def _names(values, what):
    """A list of names as strings, or an error message."""
    if values is None:
        return [], ""
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
        return None, f"{what} must be a list of names"
    if any(";" in v or "|" in v for v in values):
        return None, f"{what} may not contain ';' or '|'"
    return [v.strip() for v in values], ""


@_tool(read_only=True)
async def get_layout(ctx: Context, designators: list = None, area: list = None, margin_mils: float = 40,
                     include_touching: bool = False, include_local_nets: bool = True, include_pads: bool = False,
                     full_outlines: bool = False, board_path: str = "", out_file: str = "") -> str:
    """
    Read the layout of a group of components or of an area: the components'
    placement and the copper around them (tracks, arcs, vias, fills, copper
    regions and polygon pours, each pour with its full outline, arc edges
    included, and its pour settings). Read-only.

    The result is in exactly the form place_copper takes, so it can be
    edited and placed again, on this board or moved with place_copper's
    transform (to repeat a channel, for example). The components come in
    place_components' form.

    Args:
        designators (list): Components to read, e.g. ["U5", "C13", "Y1"].
            Without an area, the area is their extent (pads and bodies)
            grown by margin_mils.
        area (list): [x1, y1, x2, y2] in mils from the board origin. With
            no designators, the components wholly inside it are listed.
        margin_mils (float): How far the area reaches beyond the components
            (default 40).
        include_touching (bool): Also list copper that only reaches into the
            area, such as a track leaving the group. By default only copper
            wholly inside the area is listed: the group's own routing. A
            pour, region or cutout that reaches beyond the area (a
            board-wide ground pour, say) is then given in beyond_area, by
            its net, layer and bounding box, not with its outline.
        include_local_nets (bool): With designators, also list the copper of
            their own nets (nets with no pad on any other part) wherever it
            runs, such as a route between two of them that leaves the area
            (default true).
        include_pads (bool): Also list every pad reaching into the area
            (designator, pad, x, y, layer, shape, size [x, y], rotation,
            hole, net), e.g. to see what new copper must keep clear of.
        full_outlines (bool): With include_touching, give the pours, regions
            and cutouts that reach beyond the area whole, in their lists,
            as before (default false).
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.
        out_file (str): Write the layout to this JSON file and return only a
            summary; for large areas.

    Never listed: copper that belongs to a component or that a pour poured
    (the pour itself is), keepouts, and objects on non-copper layers
    (counted in skipped).

    To see everything in a box, on any layer and with refs that clearance
    and drag_copper take, use objects_in_area instead; get_layout is for
    reading copper to edit and place again.

    Returns:
        JSON: area; components (designator, x, y, rotation, layer, locked,
        footprint, designator_text and comment_text: {x, y, rotation,
        height, stroke_width, visible, autoposition}); tracks (net, layer,
        width, start, end); arcs (net, layer, width, center, radius,
        start_angle, end_angle: counter-clockwise from start to end); vias
        (net, x, y, diameter, hole, start_layer, end_layer); fills; regions;
        cutouts (layer, outline); pours (name, net, layer, hatch, pour_over,
        remove_dead_copper, remove_islands, island_area_sq_mils,
        remove_necks, neck_width_mils, grid, track_width, arc_approximation,
        pour_index, locked, obey_cutouts, optimal_void_rotation, outline:
        vertices {x, y} with "arc" {center, radius, start_angle, end_angle}
        when the edge to the next vertex is an arc); beyond_area (type
        "pour", "region" or "cutout", name, net, layer, bbox [x1, y1, x2,
        y2], vertices: the count), not in place_copper's form and not read
        by it; counts and missing_designators. All in mils and degrees.
    """
    names, err = _names(designators, "designators")
    if err:
        return json.dumps({"success": False, "error": err})
    box = None
    if area is not None:
        box, err = _check_area(area)
        if err:
            return json.dumps({"success": False, "error": err})
    if not names and box is None:
        return json.dumps({"success": False, "error": "Give designators, an area, or both"})
    try:
        margin = float(margin_mils)
        if not math.isfinite(margin) or not 0 <= margin <= 10000:
            raise ValueError
    except (TypeError, ValueError):
        return json.dumps({"success": False, "error": "margin_mils must be a number from 0 to 10000"})
    params = {"layout_designators": ";".join(names), "layout_margin": int(round(margin * pcb_layout.COORD_PER_MIL)),
              "layout_touching": bool(include_touching), "layout_local_nets": bool(include_local_nets),
              "layout_pads": bool(include_pads),
              "layout_area": "" if box is None else "|".join(str(int(round(v * pcb_layout.COORD_PER_MIL))) for v in box)}
    if board_path:
        params["board_path"] = long_path(board_path)
    response = await altium_bridge.execute_command("get_layout", params)
    if not response.get("success", False):
        return json.dumps({"success": False, "error": f"Failed to read the layout: {response.get('error', 'unknown error')}"})
    text = response.get("result", "")
    if not isinstance(text, str) or text.startswith("ERROR"):
        return json.dumps({"success": False, "error": str(text)[:500]})
    layout = pcb_layout.parse_layout(text)
    if include_touching and not full_outlines:
        pcb_layout.set_aside_beyond_area(layout)
    else:
        layout["beyond_area"] = []
    found = {d.upper() for d in layout.pop("found")}
    layout["missing_designators"] = [d for d in names if d.upper() not in found]
    layout["counts"] = {k: len(layout[k]) for k in ("components", "tracks", "arcs", "vias", "fills", "regions", "cutouts",
                                                     "pours", "pads", "beyond_area")}
    if not include_pads:
        layout.pop("pads")
        layout["counts"].pop("pads")
    layout["success"] = True
    if out_file:
        path = Path(out_file)
        try:
            path.write_text(json.dumps(layout, indent=1), encoding="utf-8")
        except OSError as e:
            return json.dumps({"success": False, "error": f"Could not write {out_file}: {e}"})
        return json.dumps({"success": True, "out_file": str(path), "area": layout["area"], "counts": layout["counts"],
                           "missing_designators": layout["missing_designators"], "board": layout["board"]}, indent=2)
    return json.dumps(layout, indent=1)


@_tool()
async def place_copper(ctx: Context, tracks: list = None, arcs: list = None, vias: list = None, fills: list = None,
                       regions: list = None, cutouts: list = None, pours: list = None, layout: dict = None,
                       transform: dict = None,
                       rename_nets: dict = None, board_path: str = "") -> str:
    """
    Add copper to a PCB in one undo step: tracks and arcs at any angle, vias,
    fills, copper regions and polygon pours (arc edges, island and neck
    removal, pour order). Everything is checked first (each net must exist,
    each layer must be a signal layer), so a bad entry adds nothing. Pours go
    in last, in pour_index order, and are poured around the copper added
    with them. The connections of the nets the copper is on are rebuilt
    afterwards, so the ratsnest is current: the ones the copper closes go,
    the ones it leaves open stay. Run run_drc or get_unrouted_connections
    afterwards.

    Each list takes entries in get_layout's form (mils, degrees):
        tracks: {net, layer, width, start: [x, y], end: [x, y]}
        arcs:   {net, layer, width, center: [x, y], radius, start_angle,
                 end_angle}  (counter-clockwise from start to end)
        vias:   {net, x, y, diameter, hole, start_layer, end_layer}
                (layers default to Top Layer and Bottom Layer)
        fills:  {net, layer, corner1: [x, y], corner2: [x, y], rotation}
        regions: {net, layer, outline: [[x, y], ...]}
        cutouts: {layer, outline}  a polygon pour cutout, on a signal layer
                 or "Multi Layer" (all of them); pours with obey_cutouts
                 leave it free
        pours:  {net, layer, outline, name, hatch ("solid", "hatched_45",
                 "hatched_90", "vertical", "horizontal", "none"), pour_over
                 ("same_net", "same_net_polygons", "none"),
                 remove_dead_copper, remove_islands (below island_area_sq_mils,
                 default 2500), remove_necks (narrower than neck_width_mils,
                 default 5), grid, track_width, arc_approximation,
                 pour_index, locked, obey_cutouts (default true),
                 optimal_void_rotation (default false)}
                outline vertices are [x, y] or {x, y, arc: {center, radius,
                start_angle, end_angle}} for an arc edge to the next vertex.
    net "" is no net. Coordinates are mils from the board origin.

    Args:
        tracks, arcs, vias, fills, regions, cutouts, pours (list): Copper
            to add.
        layout (dict): A whole get_layout result; its copper lists are added
            too (its components are not moved: use place_components).
        transform (dict): Move everything: {"dx", "dy", "rotation" (degrees,
            about "about": [x, y], default the origin), "mirror" (mirror x
            before rotating)}. Fills only shift.
        rename_nets (dict): {old net: new net}, e.g. to repeat a channel.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        JSON: counts added (tracks, arcs, vias, fills, regions, cutouts) and each pour
        with the pieces of copper it poured (0 means it poured nothing), or
        the problems that stopped it.
    """
    merged = {k: list(v or []) for k, v in (("tracks", tracks), ("arcs", arcs), ("vias", vias), ("fills", fills),
                                            ("regions", regions), ("cutouts", cutouts), ("pours", pours))}
    if layout is not None:
        if not isinstance(layout, dict):
            return json.dumps({"success": False, "error": "layout must be a get_layout result"})
        for k in merged:
            merged[k].extend(layout.get(k) or [])
    if transform is not None and not isinstance(transform, dict):
        return json.dumps({"success": False, "error": "transform must be an object {dx, dy, rotation, about, mirror}"})
    if rename_nets is not None and not isinstance(rename_nets, dict):
        return json.dumps({"success": False, "error": "rename_nets must be an object {old: new}"})
    try:
        lines = pcb_layout.encode_copper(merged, transform, rename_nets)
    except (pcb_layout.LayoutError, KeyError, TypeError) as e:
        what = f"missing field {e}" if isinstance(e, KeyError) else str(e)
        return json.dumps({"success": False, "error": f"Nothing was added: {what}"})
    if not lines:
        return json.dumps({"success": False, "error": "Nothing to add"})
    fd, spec = tempfile.mkstemp(prefix="copper_spec_", suffix=".txt", dir=EXCHANGE_DIR)
    os.close(fd)
    try:
        write_altium_text(spec, "\n".join(lines) + "\n")
        params = {"copper_spec_file": spec}
        if board_path:
            params["board_path"] = long_path(board_path)
        response = await altium_bridge.execute_command("place_copper", params,
                                                       timeout=max(RESPONSE_TIMEOUT, 60 + len(lines) / 20))
    finally:
        try:
            os.remove(spec)
        except OSError:
            pass
    if not response.get("success", False):
        return json.dumps({"success": False, "error": f"Failed to add the copper: {response.get('error', 'unknown error')}"})
    result = response.get("result", {})
    return json.dumps(result, indent=2) if not isinstance(result, str) else result

# Changes the design: a timeout leaves its outcome unknown, so no blind retry
MUTATING_COMMANDS.add("place_copper")


@_tool()
async def get_unrouted_connections(ctx: Context, designators: list = None, nets: list = None, area: list = None,
                                   margin_mils: float = 40, max_connections: int = 200,
                                   board_path: str = "") -> str:
    """
    List the connections still to be routed (Altium's ratsnest lines): for a
    group of components, some nets, or the whole board. Unlike run_drc it
    has no 500-violation limit and needs no DRC run: the quick way to see
    what a group lacks.

    Args:
        designators (list): Components whose nets to check. Unless area is
            given, the area is their pads' extent grown by margin_mils. The
            pad under an end is named (from_pad, to_pad) however you read.
        nets (list): Nets to check (exact names, any case). With neither
            designators nor nets, every net.
        area (list): [x1, y1, x2, y2] in mils from the board origin; each
            connection says whether both its ends lie in it (inside).
        margin_mils (float): See designators (default 40).
        max_connections (int): Most connections listed (default 200); the
            counts cover all.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    With designators, only connections that end at one of their pads or lie
    wholly inside the area are listed: a group's own connections and the
    ones leaving it, not the rest of a board-wide net such as GND.

    The connections of the nets read are rebuilt from their copper first,
    on any board (a board closed and reopened in the same Altium keeps the
    connections it had in memory). Rebuilding changes no copper, and a board
    with no unsaved change is left unmodified.

    Returns:
        JSON: connection_count, inside_count (both ends in the area),
        net_count, by_net (counts of the 10 nets with most), area, and
        connections (net, from, to, from_pad, to_pad, length in mils,
        inside), longest first.
    """
    names, err = _names(designators, "designators")
    if err:
        return json.dumps({"success": False, "error": err})
    net_names, err = _names(nets, "nets")
    if err:
        return json.dumps({"success": False, "error": err})
    box = None
    if area is not None:
        box, err = _check_area(area)
        if err:
            return json.dumps({"success": False, "error": err})
    try:
        margin = float(margin_mils)
        limit = int(max_connections)
    except (TypeError, ValueError):
        return json.dumps({"success": False, "error": "margin_mils and max_connections must be numbers"})
    params = {"unrouted_nets": ";".join(net_names), "unrouted_designators": ";".join(names)}
    if board_path:
        params["board_path"] = long_path(board_path)
    response = await altium_bridge.execute_command("get_unrouted_connections", params)
    if not response.get("success", False):
        return json.dumps({"success": False, "error": f"Failed to read the connections: {response.get('error', 'unknown error')}"})
    text = response.get("result", "")
    if not isinstance(text, str) or text.startswith("ERROR"):
        return json.dumps({"success": False, "error": str(text)[:500]})
    all_pads, conns, board = pcb_layout.parse_unrouted(text)
    pads = [p for p in all_pads if not p["other"]]   # the named components' pads
    if box is None and pads:
        xs, ys = [p["x"] for p in pads], [p["y"] for p in pads]
        box = [min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin]
    labelled = pcb_layout.label_connections(all_pads, conns, box)
    if names:
        group = {f"{p['designator']}-{p['pad']}" for p in pads}
        labelled = [c for c in labelled if c["from_pad"] in group or c["to_pad"] in group or c["inside"]]
    labelled.sort(key=lambda c: -c["length"])
    by_net = {}
    for c in labelled:
        by_net[c["net"]] = by_net.get(c["net"], 0) + 1
    found = {p["designator"].upper() for p in pads}
    missing = [d for d in names if d.upper() not in found]
    reply = {"success": True, "board": board, "connection_count": len(labelled),
             "inside_count": sum(1 for c in labelled if c["inside"]), "net_count": len(by_net),
             "by_net": dict(sorted(by_net.items(), key=lambda kv: -kv[1])[:10])}
    if len(by_net) > 10:
        reply["by_net_note"] = f"by_net is the first 10 of {len(by_net)} nets, those with most connections"
    reply.update({"area": [round(v, 2) for v in box] if box else None,
                  "missing_designators": missing, "connections": labelled[:max(0, limit)]})
    return json.dumps(reply, indent=1)


def _exact_segments(layer, net, width, pts):
    """place_copper tracks through pts (mils), every segment exactly 0, 45 or
    90 degrees: routing.route adds a short leg where an end point snapped
    onto the grid leaves a bend off 45."""
    ipts = [(int(round(x * routing.COORD_PER_MIL)), int(round(y * routing.COORD_PER_MIL))) for x, y in pts]
    segs = routing.route(ipts)
    c = routing.COORD_PER_MIL
    return [{"net": net, "layer": layer, "width": width, "start": [x1 / c, y1 / c], "end": [x2 / c, y2 / c]}
            for x1, y1, x2, y2 in segs if (x1, y1) != (x2, y2)]


def _route_params(width_mils, clearance_mils, via_diameter_mils, via_hole_mils, grid_mils):
    for name, v in (("width_mils", width_mils), ("clearance_mils", clearance_mils),
                    ("via_diameter_mils", via_diameter_mils), ("via_hole_mils", via_hole_mils), ("grid_mils", grid_mils)):
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 < v < 1000:
            return f"{name} must be a positive number of mils"
    if via_hole_mils >= via_diameter_mils:
        return "via_hole_mils must be smaller than via_diameter_mils"
    if not 0.5 <= grid_mils <= 25:
        return "grid_mils must be from 0.5 to 25"
    return ""


async def _net_rules(nets, layer, board_path):
    """{net: {"min", "preferred", "max", "rule", "clearance"}} in mils, from the
    board's width and clearance rules for a track of each net on layer."""
    nets = sorted({n for n in nets if n and ";" not in n and "|" not in n})
    if not nets:
        return {}
    params = {"net_rules_nets": ";".join(nets), "net_rules_layer": layer}
    if board_path:
        params["board_path"] = long_path(board_path)
    response = await altium_bridge.execute_command("net_rules", params)
    text = response.get("result", "") if response.get("success") else ""
    out = {}
    for line in (text if isinstance(text, str) else "").splitlines():
        f = line.split("|")
        if f[0] == "N" and len(f) >= 7:
            mil = lambda v: int(v) / routing.COORD_PER_MIL if v.strip().lstrip("-").isdigit() else None
            out[f[1]] = {"min": mil(f[2]), "preferred": mil(f[3]), "max": mil(f[4]), "rule": f[5].strip(),
                         "clearance": mil(f[6]) if mil(f[6]) and mil(f[6]) > 0 else None}
    return out


@_tool()
async def route_connections(ctx: Context, designators: list = None, nets: list = None, area: list = None,
                            layers: list = None, width_mils: float = None, clearance_mils: float = None,
                            via_diameter_mils: float = 24, via_hole_mils: float = 12, grid_mils: float = 2.5,
                            include_leaving: bool = False, max_connections: int = 100, dry_run: bool = False,
                            board_path: str = "") -> str:
    """
    Route unrouted connections automatically: a maze router finds a path for
    each connection, every segment 0, 45 or 90 degrees, keeping the clearance
    from other nets' copper and changing layer through a via where a route
    needs it. For a group's local routing after it is placed (and fanned out
    with fanout_pads). Each net gets the preferred width of its width rule
    (the minimum where the preferred width finds no path) and the gap of
    its clearance rule, unless width_mils or clearance_mils is given. Wider
    nets are routed first, then shortest first; each route becomes an
    obstacle for the next. Polygon pours are not obstacles: they pour again
    around new copper (repour_polygons). Everything is added in one undo
    step; check with run_drc and get_unrouted_connections.

    Args:
        designators (list): Route the connections of these components that
            lie wholly inside their area (their pads' extent, as
            get_unrouted_connections gives it); include_leaving adds those
            leaving the group.
        nets (list): Route the connections of these nets (inside area when
            given).
        area (list): [x1, y1, x2, y2] in mils from the board origin.
        layers (list): The only layers routes use, e.g. ["Top Layer"] (default)
            or ["Top Layer", "Bottom Layer"]; with more than one, vias
            (through, Top to Bottom) change layer.
        width_mils (float): One width for every net, instead of the rules.
        clearance_mils (float): Gap to other nets' copper, instead of the
            largest clearance rule gap of the nets routed.
        via_diameter_mils, via_hole_mils (float): Size of a layer-change via.
        grid_mils (float): Routing grid (default 2.5); finer finds paths
            between fine-pitch pads but is slower.
        include_leaving (bool): See designators.
        max_connections (int): Most connections routed in one call.
        dry_run (bool): Find the routes and return them without adding them.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        JSON: routed and failed connections (net, from, to, pads, width, and
        why a route failed), tracks and vias added, the widths used per
        net, and the connections still unrouted afterwards. With dry_run,
        the tracks and vias themselves.
    """
    import router

    layers = layers or ["Top Layer"]
    if not isinstance(layers, list) or not all(isinstance(l, str) and l.strip() for l in layers):
        return json.dumps({"success": False, "error": "layers must be a list of layer names"})
    err = _route_params(width_mils or 6, clearance_mils or 6, via_diameter_mils, via_hole_mils, grid_mils)
    if err:
        return json.dumps({"success": False, "error": err})
    if not designators and not nets:
        return json.dumps({"success": False, "error": "Give designators or nets to route"})
    un = json.loads(await get_unrouted_connections(ctx, designators=designators, nets=nets, area=area,
                                                   max_connections=100000, board_path=board_path))
    if not un.get("success"):
        return json.dumps(un)
    conns = [c for c in un["connections"] if include_leaving or c["inside"] or (not designators and area is None)]
    conns.sort(key=lambda c: c["length"])
    conns = conns[:max(0, int(max_connections))]
    if not conns:
        return json.dumps({"success": True, "routed": 0, "failed": [], "note": "Nothing to route",
                           "unrouted": un.get("connection_count", 0)})
    rules = await _net_rules({c["net"] for c in conns}, layers[0], board_path)
    clearance = clearance_mils or max([r["clearance"] for r in rules.values() if r.get("clearance")] or [6.0])

    def widths(net):
        """The widths to try for a net: preferred, then minimum."""
        if width_mils:
            return [float(width_mils)]
        r = rules.get(net) or {}
        pref, low = r.get("preferred") or 6.0, r.get("min") or r.get("preferred") or 6.0
        return [pref] if abs(pref - low) < 1e-6 else [pref, low]

    xs = [p[0] for c in conns for p in (c["from"], c["to"])]
    ys = [p[1] for c in conns for p in (c["from"], c["to"])]
    margin = 150.0
    box = [min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin]
    lay = json.loads(await get_layout(ctx, area=box, include_touching=True, include_local_nets=False,
                                      include_pads=True, full_outlines=True, board_path=board_path))
    if not lay.get("success"):
        return json.dumps(lay)
    signal = sorted({p["layer"] for p in lay["pads"] if p["layer"] != "Multi Layer"} |
                    {t["layer"] for t in lay["tracks"]} | {a["layer"] for a in lay["arcs"]} | set(layers))
    base_shapes = router.shapes_from_layout(lay, signal)

    def end_layers(layer):
        return list(layers) if layer == "Multi Layer" else [layer]

    def attempt(order):
        """One routing pass over the connections in this order, in memory."""
        new_shapes, routed, failed, tracks, vias = [], [], [], [], []
        pending = [(c, 0) for c in order]   # (connection, index into widths(net))
        used = {}
        while pending:
            width = max(widths(c["net"])[k] for c, k in pending)
            batch = [(c, k) for c, k in pending if abs(widths(c["net"])[k] - width) < 1e-6]
            pending = [(c, k) for c, k in pending if abs(widths(c["net"])[k] - width) >= 1e-6]
            try:
                # tracks only on the layers given; a via passes through every signal layer
                grid = router.Board(box, grid_mils, layers, width, clearance, via_diameter_mils,
                                    {c["net"] for c, _ in batch}, via_layers=signal)
            except router.RouteError as e:
                return json.dumps({"success": False, "error": str(e)})
            for s in base_shapes + new_shapes:
                grid.add(s)
            for c, k in batch:
                info = {key: c[key] for key in ("net", "from", "to", "from_pad", "to_pad")}
                sl = [l for l in end_layers(c["from_layer"]) if l in layers]
                el = [l for l in end_layers(c["to_layer"]) if l in layers]
                if not sl or not el:
                    failed.append(dict(info, why=f"an end is on {c['from_layer'] if not sl else c['to_layer']}, "
                                                 "not on a routing layer"))
                    continue
                i1, j1 = grid.cell(min(c["from"][0], c["to"][0]) - 100, min(c["from"][1], c["to"][1]) - 100)
                i2, j2 = grid.cell(max(c["from"][0], c["to"][0]) + 100, max(c["from"][1], c["to"][1]) + 100)
                window = (max(0, i1), max(0, j1), min(grid.nx - 1, i2), min(grid.ny - 1, j2))
                found = router.route_one(grid, c["net"], c["from"], c["to"], sl, el, window=window) or \
                    router.route_one(grid, c["net"], c["from"], c["to"], sl, el)
                if found is None:
                    if k + 1 < len(widths(c["net"])):
                        pending.append((c, k + 1))   # try again at the rule's minimum width
                    else:
                        failed.append(dict(info, width=width, why="no path keeps the clearance on the routing layers"))
                    continue
                legs, via_pts = found
                for layer, pts in legs:
                    segs = _exact_segments(layer, c["net"], width, pts)
                    tracks.extend(segs)
                    for s in segs:
                        shape = router.Shape("seg", c["net"], [layer], ax=s["start"][0], ay=s["start"][1],
                                             bx=s["end"][0], by=s["end"][1], hw=width / 2)
                        grid.add(shape)
                        new_shapes.append(shape)
                for vx, vy in via_pts:
                    vias.append({"net": c["net"], "x": round(vx, 4), "y": round(vy, 4), "diameter": via_diameter_mils,
                                 "hole": via_hole_mils, "start_layer": "Top Layer", "end_layer": "Bottom Layer"})
                    shape = router.Shape("circle", c["net"], signal, cx=vx, cy=vy, r=via_diameter_mils / 2)
                    grid.add(shape)
                    new_shapes.append(shape)
                used[c["net"]] = width
                routed.append(dict(info, width=width))
        return routed, failed, tracks, vias, used

    # A connection that fails is often walled in by routes made before it:
    # route again with the failures first, and keep the best pass
    order, best = list(conns), None
    for _ in range(3):
        outcome = attempt(order)
        if isinstance(outcome, str):
            return outcome
        if best is None or len(outcome[1]) < len(best[1]):
            best = outcome
        if not outcome[1]:
            break
        failed_keys = {(f["net"], tuple(f["from"]), tuple(f["to"])) for f in outcome[1]}
        key = lambda c: (c["net"], tuple(c["from"]), tuple(c["to"]))
        order = [c for c in conns if key(c) in failed_keys] + [c for c in conns if key(c) not in failed_keys]
    routed, failed, tracks, vias, used = best
    result = {"success": True, "routed": len(routed), "failed": failed, "tracks": len(tracks), "vias": len(vias),
              "clearance_mils": clearance, "widths": used}
    if dry_run:
        result.update({"dry_run": True, "track_list": tracks, "via_list": vias})
        return json.dumps(result, indent=1)
    if tracks or vias:
        placed = json.loads(await place_copper(ctx, tracks=tracks, vias=vias, board_path=board_path))
        if not placed.get("success"):
            return json.dumps({"success": False, "error": f"Routes found but not added: {placed.get('error')}",
                               "problems": placed.get("problems")})
    after = json.loads(await get_unrouted_connections(ctx, designators=designators, nets=nets, area=area,
                                                      max_connections=20, board_path=board_path))
    result["unrouted_after"] = after.get("connection_count")
    result["inside_unrouted_after"] = after.get("inside_count")
    return json.dumps(result, indent=1)

MUTATING_COMMANDS.add("route_connections")


@_tool()
async def fanout_pads(ctx: Context, designators: list, nets: list = None, pads: list = None,
                      width_mils: float = None, clearance_mils: float = None, via_diameter_mils: float = 24,
                      via_hole_mils: float = 12, max_distance_mils: float = 80, grid_mils: float = 2.5,
                      dry_run: bool = False, board_path: str = "") -> str:
    """
    Fan out pads: a short track from each pad to a via next to it, e.g. to
    take an IC's ground and power pads down to their planes, or to free a
    pad for routing on another layer. Each via goes outward from the
    component first (then the other 45 degree directions), as near as
    clearance_mils from other nets' copper allows, within max_distance_mils.
    Pads that already have a track or via on them are left alone. One undo
    step; vias are through (Top to Bottom).

    Args:
        designators (list): Components whose pads to fan out.
        nets (list): Only pads on these nets, e.g. ["GND", "3V3"].
        pads (list): Only these pads, as "U1-5" or pad names.
        width_mils, clearance_mils (float): Track width and gap to other
            nets' copper. By default each net's width rule (its preferred
            width, but no wider than the pad and never below the rule's
            minimum) and the largest clearance rule gap of the nets.
        via_diameter_mils, via_hole_mils (float): Via size.
        max_distance_mils (float): Farthest a via may sit from its pad's
            centre (default 80).
        grid_mils (float): Grid for the clearance check (default 2.5).
        dry_run (bool): Return the vias and tracks without adding them.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        JSON: fanned out pads with their via positions, pads skipped (and
        why), and the counts added.
    """
    import router

    names, err = _names(designators, "designators")
    if err or not names:
        return json.dumps({"success": False, "error": err or "Give designators"})
    err = _route_params(width_mils or 8, clearance_mils or 6, via_diameter_mils, via_hole_mils, grid_mils)
    if err:
        return json.dumps({"success": False, "error": err})
    lay = json.loads(await get_layout(ctx, designators=names, margin_mils=max_distance_mils + 60,
                                      include_touching=True, include_local_nets=False, include_pads=True,
                                      full_outlines=True, board_path=board_path))
    if not lay.get("success"):
        return json.dumps(lay)
    want_nets = {n.upper() for n in (nets or [])}
    want_pads = {str(p).upper() for p in (pads or [])}
    upper = {n.upper() for n in names}
    comps = {c["designator"].upper(): c for c in lay["components"]}
    sel = [p for p in lay["pads"] if p["designator"].upper() in upper and p["net"]
           and (not want_nets or p["net"].upper() in want_nets)
           and (not want_pads or p["pad"].upper() in want_pads
                or f"{p['designator']}-{p['pad']}".upper() in want_pads)]
    signal = sorted({p["layer"] for p in lay["pads"] if p["layer"] != "Multi Layer"} |
                    {t["layer"] for t in lay["tracks"]} | {"Top Layer", "Bottom Layer"})
    rules = await _net_rules({p["net"] for p in sel}, "Top Layer", board_path)
    clearance = clearance_mils or max([r["clearance"] for r in rules.values() if r.get("clearance")] or [6.0])

    def width_for(p):
        if width_mils:
            return float(width_mils)
        r = rules.get(p["net"]) or {}
        pref, low = r.get("preferred") or 8.0, r.get("min") or 6.0
        return max(low, min(pref, min(p["size"])))

    widest = max([width_for(p) for p in sel] or [width_mils or 8.0])
    try:
        grid = router.Board(lay["area"], grid_mils, signal, widest, clearance, via_diameter_mils,
                            {p["net"] for p in sel})
    except router.RouteError as e:
        return json.dumps({"success": False, "error": str(e)})
    shapes = router.shapes_from_layout(lay, signal)
    for s in shapes:
        grid.add(s)
    # Copper already on a pad: a track end or a via (not the pads themselves)
    ends = {}
    for s in shapes:
        if s.g.get("pad"):
            continue
        if s.kind == "seg":
            ends.setdefault(s.net, []).extend([(s.g["ax"], s.g["ay"]), (s.g["bx"], s.g["by"])])
        elif s.kind == "circle":
            ends.setdefault(s.net, []).append((s.g["cx"], s.g["cy"]))
    done, skipped, tracks, vias = [], [], [], []
    for p in sorted(sel, key=lambda p: (p["net"], p["designator"], p["pad"])):
        name = f"{p['designator']}-{p['pad']}"
        if p["layer"] == "Multi Layer":
            skipped.append({"pad": name, "why": "through-hole pad: it already reaches every layer"})
            continue
        pad_shape = router.shapes_from_layout({"pads": [p]}, signal)[0]
        if any(pad_shape.dist(x, y) <= 0.01 for x, y in ends.get(p["net"], [])):
            skipped.append({"pad": name, "why": "already has a track or via on it"})
            continue
        comp = comps.get(p["designator"].upper())
        center = (comp["x"], comp["y"]) if comp else (p["x"], p["y"])
        site = router.fanout_site(grid, p, p["net"], width_for(p), via_diameter_mils, max_distance_mils, center,
                                  [p["layer"]])
        if site is None:
            skipped.append({"pad": name, "why": f"no via site within {max_distance_mils} mil keeps the clearance"})
            continue
        (vx, vy), legs = site
        w = width_for(p)
        for layer, pts in legs:
            segs = _exact_segments(layer, p["net"], w, pts)
            tracks.extend(segs)
            for s in segs:
                grid.add(router.Shape("seg", p["net"], [layer], ax=s["start"][0], ay=s["start"][1],
                                      bx=s["end"][0], by=s["end"][1], hw=w / 2))
        vias.append({"net": p["net"], "x": round(vx, 4), "y": round(vy, 4), "diameter": via_diameter_mils,
                     "hole": via_hole_mils, "start_layer": "Top Layer", "end_layer": "Bottom Layer"})
        grid.add(router.Shape("circle", p["net"], signal, cx=vx, cy=vy, r=via_diameter_mils / 2))
        done.append({"pad": name, "net": p["net"], "via": [round(vx, 2), round(vy, 2)]})
    result = {"success": True, "fanned_out": done, "skipped": skipped, "tracks": len(tracks), "vias": len(vias)}
    if dry_run or not vias:
        if dry_run:
            result.update({"dry_run": True, "track_list": tracks, "via_list": vias})
        return json.dumps(result, indent=1)
    placed = json.loads(await place_copper(ctx, tracks=tracks, vias=vias, board_path=board_path))
    if not placed.get("success"):
        return json.dumps({"success": False, "error": f"Fanout found but not added: {placed.get('error')}",
                           "problems": placed.get("problems")})
    return json.dumps(result, indent=1)

MUTATING_COMMANDS.add("fanout_pads")


def _guard_foreground():
    """Watch the foreground while Altium starts on a command of ours and give
    it back to whoever had it (see foreground_guard.py).

    Not started on this fork: foreground.ForegroundGuard (A22) is held around
    the whole call (execute_command, run_altium_script) and gives the
    foreground back as soon as Altium takes it, for as long as the call
    lasts. Its live test (test_live_windows: Altium in front under 50 ms
    during a call) failed with this guard alone, Altium in front 190 to 316 ms
    per sandbox run; two guards would give the same window back twice."""
    return None

    def pid_of(hwnd):
        return win32process.GetWindowThreadProcessId(hwnd)[1] if hwnd else 0
    return foreground_guard.Guard(
        front=win32gui.GetForegroundWindow, pid_of=pid_of,
        altium_pids=lambda: win_processes.pids_by_name("X2.EXE"),
        give_back=_bring_to_front).start()


def _bring_to_front(hwnd):
    """Give a window the foreground from this background process.

    Windows usually refuses SetForegroundWindow from a background process.
    While attached to the foreground thread, BringWindowToTop does the job
    without a key press. A synthetic Alt also lifts the refusal, but it lands
    on whichever window is in front: usually the program the user is typing
    in, and if that is Altium, its menu bar stays active for the next keys.
    """
    this_thread = win32api.GetCurrentThreadId()
    front = win32gui.GetForegroundWindow()
    front_thread = win32process.GetWindowThreadProcessId(front)[0] if front else 0
    attached = False
    try:
        if front_thread and front_thread != this_thread:
            win32process.AttachThreadInput(this_thread, front_thread, True)
            attached = True
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception as e:
            logger.debug(f"SetForegroundWindow refused: {e}")
        win32gui.BringWindowToTop(hwnd)
    except Exception as e:
        logger.debug(f"Could not bring the window to the front: {e}")
    finally:
        if attached:
            win32process.AttachThreadInput(this_thread, front_thread, False)


def _return_foreground(previous_window):
    """Give the window that was in front back the foreground, when Altium
    still has it. Starting any command in Altium brings Altium up, so this is
    due again after every command, not only after the capture."""
    try:
        previous_pid = win32process.GetWindowThreadProcessId(previous_window)[1] if previous_window else 0
        front = win32gui.GetForegroundWindow()
        front_pid = win32process.GetWindowThreadProcessId(front)[1] if front else 0
        if screenshot_target.should_return_foreground(
                previous_pid, front_pid, set(win_processes.pids_by_name("X2.EXE"))):
            _bring_to_front(previous_window)
    except Exception as e:
        logger.debug(f"Could not give the foreground back: {e}")


def _window_surface_rect(hwnd):
    """The window rectangle in the window's own DPI context: the size of the
    surface GetWindowDC copies (see window_capture.py). None if unknown."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    try:
        user32.GetWindowDpiAwarenessContext.restype = ctypes.c_void_p
        user32.GetWindowDpiAwarenessContext.argtypes = [wintypes.HWND]
        user32.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
        user32.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
        context = user32.GetWindowDpiAwarenessContext(hwnd)
    except Exception:
        return None
    if not context:
        return None
    previous = user32.SetThreadDpiAwarenessContext(context)
    if not previous:
        return None
    try:
        return tuple(win32gui.GetWindowRect(hwnd))
    finally:
        user32.SetThreadDpiAwarenessContext(previous)


def _window_frame(hwnd):
    """The drawn frame of a top-level window in physical pixels
    (DWMWA_EXTENDED_FRAME_BOUNDS), without the invisible resize border;
    None when DWM does not know it (unlike _visible_rect, no fallback)."""
    from ctypes import wintypes
    r = wintypes.RECT()
    if _dwm_attribute(hwnd, 9, r) and r.right > r.left and r.bottom > r.top:
        return (r.left, r.top, r.right, r.bottom)
    return None


def _grab_window_image(hwnd, width: int, height: int, printed: bool = False) -> Image.Image:
    """Copy a window's pixels, frame included, into an RGB image; printed
    has the window draw itself (PrintWindow), for one that is on no screen.

    Every GDI object is released even when a step fails, so a failed capture
    does not leak device contexts or the bitmap.
    """
    hwnd_dc = win32gui.GetWindowDC(hwnd)
    mfc_dc = save_dc = bitmap = None
    try:
        mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
        save_dc = mfc_dc.CreateCompatibleDC()
        bitmap = win32ui.CreateBitmap()
        bitmap.CreateCompatibleBitmap(mfc_dc, width, height)
        save_dc.SelectObject(bitmap)
        if printed:
            import ctypes
            # 2 = PW_RENDERFULLCONTENT: the parts drawn outside GDI too
            if not ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 2):
                raise RuntimeError("Windows did not have Altium draw its window")
        else:
            save_dc.BitBlt((0, 0), (width, height), mfc_dc, (0, 0), win32con.SRCCOPY)
        info = bitmap.GetInfo()
        return Image.frombuffer('RGB', (info['bmWidth'], info['bmHeight']),
                                bitmap.GetBitmapBits(True), 'raw', 'BGRX', 0, 1)
    finally:
        # The memory DC goes first: a bitmap still selected into a DC is not deleted
        if save_dc is not None:
            save_dc.DeleteDC()
        if bitmap is not None and bitmap.GetHandle():
            win32gui.DeleteObject(bitmap.GetHandle())
        if mfc_dc is not None:
            mfc_dc.DeleteDC()
        win32gui.ReleaseDC(hwnd, hwnd_dc)


def _print_window(hwnd) -> Image.Image:
    """The drawn part of a window (_visible_rect), in its size, on a desktop
    that is not on the screen. The window draws a surface of another size on
    a monitor whose scale is not the system's (window_capture.py)."""
    physical = tuple(win32gui.GetWindowRect(hwnd))
    surface = _window_surface_rect(hwnd) or physical
    img = _grab_window_image(hwnd, surface[2] - surface[0], surface[3] - surface[1], printed=True)
    img = img.crop(window_capture.visible_crop(surface, physical, _window_frame(hwnd)))
    left, top, right, bottom = _visible_rect(hwnd)
    size = (right - left, bottom - top)
    return img if img.size == size else img.resize(size, Image.LANCZOS)


@_tool(read_only=True)
async def objects_in_area(ctx: Context, bbox: list, layers: list = None, kinds: list = None, nets: list = None,
                          unit: str = "mil", limit: int = 500, include_hidden: bool = False,
                          board_path: str = "") -> str:
    """
    List the board objects in a box: tracks, arcs, vias, pads, fills,
    regions, polygons, texts and components, with their layer, net, owner and
    geometry.

    Each object has a "ref" that clearance and drag_copper take to find it
    again (opaque: pass it on as is). To read a group's copper in the form
    place_copper takes, to edit and place it again, use get_layout instead.

    Regions, tracks and polygons are matched by their real shape, so a
    board-sized pour is listed only where its copper reaches the box: a
    polygon when one of its poured regions does (or, with none, such as a
    hatched or unpoured one, its outline). A pour's copper (a region with
    in_polygon) carries its polygon's name, net and layer.

    Args:
        bbox (list): [x1, y1, x2, y2] relative to the board origin, in unit.
        layers (list): Only these layers, by Altium's name ("Top Layer",
            "Mid Layer 1", "Mechanical 1"); through vias and Multi Layer pads
            are on every copper layer (not on overlay, mask or mechanical
            layers), a blind via on the layers it spans. Default all.
        kinds (list): Only these: track, arc, via, pad, fill, region, polygon,
            text, component. Default all.
        nets (list): Only objects on these nets.
        unit (str): "mil" (default) or "mm", for bbox and the reply.
        limit (int): At most this many objects (default 500), counted after
            the filters; total says how many match (null when there are more
            than Altium was asked for), and truncated whether the list was
            cut.
        include_hidden (bool): Also list component designators and comments
            that are switched off (hidden: true). Default False.
        board_path (str): Full path of the .PcbDoc; default the focused board.

    Returns:
        str: JSON with total, returned, truncated and objects [{kind, layer,
             net, component, coordinates..., ref}]
    """
    import pcb_geometry as geo

    try:
        if not isinstance(bbox, list) or len(bbox) != 4:
            raise ValueError("bbox must be [x1, y1, x2, y2]")
        x1, y1, x2, y2 = (geo.area_to_coord(v, unit) for v in bbox)
        bad = [k for k in (kinds or []) if k not in geo.KINDS]
        if bad:
            raise ValueError(f"unknown kinds {bad}; use {', '.join(geo.KINDS)}")
        scan = geo.scan_limit(limit, layers, nets)
    except (TypeError, ValueError) as e:
        return json.dumps({"success": False, "error": str(e)})
    kind_filter = "|" + "|".join(kinds) + "|" if kinds else ""
    result, error = await _bridge_json("geometry", {
        "geometry": "area", "x1": str(min(x1, x2)), "y1": str(min(y1, y2)), "x2": str(max(x1, x2)),
        "y2": str(max(y1, y2)), "kinds": kind_filter, "limit": str(scan),
        "include_hidden": "true" if include_hidden else "false", "board_path": long_path(board_path)})
    if error:
        return json.dumps({"success": False, "error": error})
    return json.dumps(geo.area_reply(result, unit, limit, layers, nets, include_hidden), indent=1)


@_tool()
async def route_path(ctx: Context, net: str, start, waypoints: list, layer: str = "", width: float = 0,
                     via_size: float = 0, via_hole: float = 0, via_span: str = "through",
                     diagonal_first: bool = False, corner_chamfer: float = 0, unit: str = "mil",
                     check: bool = True, undo_on_violation: bool = False, dry_run: bool = False,
                     allow_via_in_pad: bool = False, allow_other_net: bool = False,
                     board_path: str = "") -> str:
    """
    Route a net through waypoints, changing layer with vias, and check the
    new copper against the board's rules.

    Every segment is exactly 0, 45 or 90 degrees: between two waypoints not
    in line the route takes a straight leg and a 45 degree diagonal (as
    route_track). A waypoint with another layer than the current one puts
    a via at that waypoint and the route goes on in that layer.

    The new tracks and vias are then checked like check_objects_drc (own
    width and hole rules; clearance, short circuit and hole to hole against
    everything near), and the violations returned. Hits on pour copper are
    listed apart (pour_violations): the pour has not been repoured around
    the new copper yet. With undo_on_violation the route is taken off again
    when there is a violation other than a pour hit, within the same undo
    step, so nothing of it is left.

    Refused before anything is added: a layer the board does not have, a
    surface-mount pad reached on another layer than its own (that would put
    a via in the pad), and a pad or via on another net, unless the
    allow_ options say otherwise. A via whose hole is not smaller than its
    diameter, from the arguments or the rule, is refused too.

    Args:
        net (str): The net; it must exist on the board.
        start: Where to begin: a pad as "U1-3", a pad, via or component ref
            from objects_in_area, or [x, y] (then give layer).
        waypoints (list): Each [x, y], [x, y, "layer"], {"x", "y", "layer"},
            or a pad "J1-2" or pad/via/component ref (typically the last);
            x, y from the board origin. Layer names are not case-sensitive.
        layer (str): The starting layer; default the start pad's layer
            (Top Layer for a through-hole pad or a point).
        width (float): Track width in unit; 0 (default) takes the width
            rule's preferred width for the net on each layer.
        via_size, via_hole (float): Via diameter and hole; 0 takes the
            routing via style rule's preferred values.
        via_span (str): "through" (default: Top to Bottom) or "layers" (only
            the two layers it joins).
        diagonal_first (bool): Diagonals at the start of each stretch.
        corner_chamfer (float): Cut right-angle corners with 45 degree
            segments of this length (in unit).
        unit (str): "mil" (default) or "mm".
        check (bool): Check the new copper (default True).
        undo_on_violation (bool): Remove the route again when the check
            finds a violation (pour hits, also on a hatched pour, do not
            count); success is then false. Needs check.
        dry_run (bool): Only plan: the segments and vias, nothing added.
        allow_via_in_pad (bool): Allow reaching a surface-mount pad on
            another layer, with a via in the pad (also the last pad: the
            route ends in that via).
        allow_other_net (bool): Allow a pad or via of another net as start
            or waypoint (listed under warnings).
        board_path (str): Full path of the .PcbDoc; default the focused board.

    Returns:
        str: JSON with the tracks and vias added (with refs for
             drag_copper and check_objects_drc), the violations, and whether
             the route was removed again.
    """
    import pcb_geometry as geo

    def point(p, what):
        if isinstance(p, str):
            return ("ref", geo.locate_ref(p))
        if isinstance(p, dict):
            p = [p.get("x"), p.get("y"), p.get("layer")]
        if isinstance(p, (list, tuple)) and len(p) in (2, 3):
            x, y = geo.to_coord(p[0], unit), geo.to_coord(p[1], unit)
            return ("xy", (x, y, p[2] if len(p) == 3 else None))
        raise ValueError(f"{what} must be a pad like 'U1-3', a pad, via or component ref, [x, y] or [x, y, layer]")

    try:
        geo.unit_factor(unit)
        if via_span not in ("through", "layers"):
            raise ValueError("via_span is 'through' or 'layers'")
        if undo_on_violation and not check:
            raise ValueError("undo_on_violation needs check: without the check nothing would be taken off")
        pts = [point(start, "start")] + [point(w, f"waypoint {i + 1}") for i, w in enumerate(waypoints or [])]
        if len(pts) < 2:
            raise ValueError("give at least one waypoint")
        sizes = {"width": str(geo.to_coord(width, unit)), "via_size": str(geo.to_coord(via_size, unit)),
                 "via_hole": str(geo.to_coord(via_hole, unit))}
        chamfer = geo.to_coord(corner_chamfer, unit)
    except (TypeError, ValueError) as e:
        return json.dumps({"success": False, "error": str(e)})
    # A rule's sizes are compared by the script, with the via on the board
    if int(sizes["via_size"]) > 0 and int(sizes["via_hole"]) >= int(sizes["via_size"]):
        return json.dumps({"success": False, "error":
                           f"via_hole {via_hole} {unit} (via_hole argument) is not smaller than its diameter "
                           f"{via_size} {unit} (via_size argument): no fabricator can make such a via; "
                           "nothing was added"})
    refs = [p[1] for p in pts if p[0] == "ref"]
    located = {}
    if refs:
        result, error = await _bridge_json("geometry", {"geometry": "locate", "refs": "~".join(refs),
                                                        "board_path": long_path(board_path)})
        if error:
            return json.dumps({"success": False, "error": error})
        found = result.get("located", [])
        for i, ref in enumerate(refs):
            # kind|x|y|layer|through_hole|net
            parts = found[i].split("|", 5) if i < len(found) else []
            if len(parts) < 6:
                return json.dumps({"success": False, "error": f"not found on the board: {ref}"})
            located[ref] = (parts[0], int(parts[1]), int(parts[2]), parts[3], parts[5], parts[4] == "1")
    try:
        resolved, first_layer, warnings = routing.resolve_route_points(pts, located, net, layer,
                                                                       allow_via_in_pad, allow_other_net)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    try:
        # A last pad reached on another layer was allowed above (allow_via_in_pad):
        # its via leads into the pad
        tracks, vias = routing.plan_path((resolved[0][0], resolved[0][1], first_layer), resolved[1:],
                                         diagonal_first, chamfer, via_span, end_in_pad=pts[-1][0] == "ref")
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    # Every layer named is checked by Altium, not only those that get copper
    named_layers = sorted({first_layer} | {p[2] for p in resolved[1:] if p[2]})
    k = geo.unit_factor(unit)
    plan = {"tracks": [[t[0]] + [round(v / k, 4) for v in t[1:]] for t in tracks],
            "vias": [[round(v[0] / k, 4), round(v[1] / k, 4), v[2], v[3]] for v in vias]}
    if not tracks and not vias:
        return json.dumps({"success": False, "error": "the waypoints are all the same point"})
    if dry_run:
        return json.dumps({"success": True, "dry_run": True, "unit": unit, **plan,
                           **({"warnings": warnings} if warnings else {})}, indent=1)
    result, error = await _bridge_json("geometry", {
        "geometry": "route", "net": net,
        "tracks": "~".join("|".join(str(v) for v in t) for t in tracks),
        "vias": "~".join("|".join(str(v) for v in via) for via in vias),
        "layers": "~".join(named_layers),
        **sizes, "check": "true" if check else "false",
        "undo_on_violation": "true" if undo_on_violation else "false", "board_path": long_path(board_path)})
    if error:
        return json.dumps({"success": False, "error": error, "plan": plan})
    origin = (result.get("origin_x", 0), result.get("origin_y", 0))
    created = [geo.parse_object(r, origin, unit) for r in result.get("created", [])]
    reply = {"success": True, "board_path": result.get("board_path"), "unit": unit,
             "tracks": [o for o in created if o and o["kind"] == "track"],
             "vias": [o for o in created if o and o["kind"] == "via"],
             "pairs_checked": result.get("pairs_checked")}
    reply["violations"], pour = geo.split_pour_violations(geo.describe_violations(result, unit))
    if pour:
        reply["pour_violations"] = pour
        reply["pour_note"] = ("Against pour copper as last poured; repour_polygons, then "
                              "check_objects_drc on the new copper.")
    if result.get("kinds_not_checked"):     # the board has no enabled rule of these
        reply["kinds_not_checked"] = result["kinds_not_checked"]
    if result.get("removed_again"):
        # Nothing was added: no refs to copper that is not there, only the plan
        reply.update({"success": False, "removed_again": True, "tracks": [], "vias": [], "plan": plan,
                      "note": "The route broke a rule and was taken off again (undo_on_violation)."})
    if warnings:
        reply["warnings"] = warnings
    return json.dumps(reply, indent=1)

# A route adds copper: a timeout leaves its outcome unknown, so no blind retry
MUTATING_COMMANDS.add("geometry.route")


@_tool(read_only=True)
async def check_objects_drc(ctx: Context, refs: list = None, bbox: list = None, unit: str = "mil",
                            limit: int = 300, margin: float = None, board_path: str = "") -> str:
    """
    Run the board's design rules on chosen objects only, without a batch
    DRC: the vias just moved, the tracks just added.

    Each copper object is checked against its own width or hole-size rule,
    and against every copper object near it (tracks, arcs, vias, pads,
    fills, pour copper) for the clearance, short-circuit and hole-to-hole
    rules. Objects on overlay, mask and mechanical layers are not checked.
    The rule is the one Altium's DRC would pick for that object or pair,
    and Rule.ActualCheck, the DRC's own test, decides the violation.

    Pour copper is checked as it was last poured: a via moved into a pour
    shows a violation against it until the pour is repoured
    (repour_polygons). Those are listed apart, as pour_violations, and so
    are hits on a hatched pour's tracks.

    Args:
        refs (list): Objects as "ref"s from objects_in_area (or pads as
            "U1-3"); not a component or polygon as a whole: give its pads or
            the regions it poured.
        bbox (list): And/or [x1, y1, x2, y2] from the board origin: every
            copper track, arc, via, pad and fill touching it (a ref in the
            box is checked once).
        unit (str): "mil" (default) or "mm".
        limit (int): At most this many objects from the box (default 300).
        margin (float): How far to look for neighbours, in unit. Default
            twice the board's largest clearance or hole-to-hole gap plus
            10 mil; raise it when a rule's per-object table (track to pad,
            ...) has a larger entry than its gap.
        board_path (str): Full path of the .PcbDoc; default the focused board.

    Returns:
        str: JSON with objects_checked, pairs_checked, search_margin (how
             far neighbours were looked for) and the violations: rule, kind,
             both objects, their distance and the rule's gap;
             pour_violations those against pour copper. When nothing was
             checked (no ref found, nothing in the box) success is false.
    """
    import pcb_geometry as geo

    if not refs and not bbox:
        return json.dumps({"success": False, "error": "give refs, bbox or both"})
    try:
        params = {"geometry": "check", "limit": str(max(1, int(limit)))}
        params["refs"] = "~".join(geo.clearance_ref(r) for r in (refs or []))
        if margin is not None:
            if float(margin) < 0:
                raise ValueError("margin cannot be negative")
            params["margin"] = str(geo.to_coord(margin, unit))
        if bbox:
            if not isinstance(bbox, list) or len(bbox) != 4:
                raise ValueError("bbox must be [x1, y1, x2, y2]")
            x1, y1, x2, y2 = (geo.area_to_coord(v, unit) for v in bbox)
            params.update({"x1": str(min(x1, x2)), "y1": str(min(y1, y2)),
                           "x2": str(max(x1, x2)), "y2": str(max(y1, y2))})
    except (TypeError, ValueError) as e:
        return json.dumps({"success": False, "error": str(e)})
    if "~" in "".join(refs or []):
        return json.dumps({"success": False, "error": "a ref cannot contain '~'"})
    params["board_path"] = long_path(board_path)
    result, error = await _bridge_json("geometry", params)
    if error:
        return json.dumps({"success": False, "error": error})
    return json.dumps(geo.check_reply(result, unit), indent=1)


@_tool(read_only=True)
async def clearance(ctx: Context, object_a: str, object_b: str, unit: str = "mil", board_path: str = "") -> str:
    """
    Measure the gap between two board objects, and the clearance rule that
    governs them.

    Args:
        object_a (str): A "ref" from objects_in_area (any kind but polygon
            and component), or a pad as "U1-3".
        object_b (str): The other object, likewise.
        unit (str): "mil" (default) or "mm".
        board_path (str): Full path of the .PcbDoc; default the focused board.

    Returns:
        str: JSON with distance (edge to edge, 0 when they touch), rule,
             rule_gap and violates_rule (Altium's own check of that rule
             for this pair), and both objects
    """
    import pcb_geometry as geo

    try:
        a, b = geo.clearance_ref(object_a), geo.clearance_ref(object_b)
        geo.unit_factor(unit)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    result, error = await _bridge_json("geometry", {"geometry": "clearance", "a": a, "b": b,
                                                    "board_path": long_path(board_path)})
    if error:
        return json.dumps({"success": False, "error": error})
    reply = geo.describe_clearance(result, unit)
    reply["a"] = geo.parse_object(result.get("a", ""), unit=unit)
    reply["b"] = geo.parse_object(result.get("b", ""), unit=unit)
    for side in ("a", "b"):
        if reply[side]:
            reply[side] = {k: v for k, v in reply[side].items() if k in ("kind", "layer", "low_layer", "high_layer",
                                                                           "net", "component", "name", "designator")}
    return json.dumps(reply, indent=1)


@_tool()
async def drag_copper(ctx: Context, object_ref: str, dx: float, dy: float, unit: str = "mil",
                      dry_run: bool = False, board_path: str = "") -> str:
    """
    Move a via or a track segment and keep it connected: track ends that
    meet it follow (they stretch), and a via at an end of a moved track
    moves with it, its tracks on the other layers following too.

    Refused when an arc ends at a moved point or a pad lies under one,
    since those cannot follow; when copper of the same net meets moving copper
    partway along a track (a T-junction: a branch ending partway along a moved
    track, a moved end landing partway along another track, a track running
    through a dragged via), since it would be left unconnected; and when any
    of the copper to move or stretch is locked. The blocker names the copper.
    dry_run shows what would move first. Polygon
    pours are not repoured: run repour_polygons afterwards if copper changed
    near one, and check_routing to confirm the connections.

    Args:
        object_ref (str): A via or track "ref" from objects_in_area.
        dx (float): Move along x, in unit.
        dy (float): Move along y, in unit.
        unit (str): "mil" (default) or "mm".
        dry_run (bool): Report what would move and stretch; change nothing.
        board_path (str): Full path of the .PcbDoc; default the focused board.

    Returns:
        str: JSON with moved (the object, and vias moved with it), stretched
             (track ends that followed), blocker (why it cannot be dragged)
    """
    import pcb_geometry as geo

    try:
        ref = geo.normalize_ref(object_ref)
        if ref.split("|")[0] not in ("via", "track"):
            raise ValueError("only a via or a track can be dragged")
        mx, my = geo.to_coord(dx, unit), geo.to_coord(dy, unit)
    except (TypeError, ValueError) as e:
        return json.dumps({"success": False, "error": str(e)})
    result, error = await _bridge_json("geometry", {"geometry": "drag", "ref": ref, "dx": str(mx), "dy": str(my),
                                                    "dry_run": "true" if dry_run else "false",
                                                    "board_path": long_path(board_path)})
    if error:
        return json.dumps({"success": False, "error": error})
    origin = (result.get("origin_x", 0), result.get("origin_y", 0))
    moved = [geo.parse_object(r, origin, unit) for r in result.get("moved", [])]
    stretched = []
    for item in result.get("stretched", []):
        end, _, rec = item.partition("|")
        obj = geo.parse_object(rec, origin, unit)
        if obj:
            obj["end"] = int(end)
            stretched.append(obj)
    reply = {"success": not result.get("blocker") or dry_run, "dry_run": dry_run,
             "moved": moved, "stretched": stretched}
    if result.get("blocker"):
        reply["blocker"] = result["blocker"]
    if dry_run:
        reply["note"] = "Coordinates are before the move. Nothing was changed."
    return json.dumps(reply, indent=1)

# A drag moves copper: a timeout leaves its outcome unknown, so no blind
# retry. The other geometry operations only read.
MUTATING_COMMANDS.add("geometry.drag")


@_tool(read_only=True)
async def render_pcb(ctx: Context, bbox: list = None, layers: list = None, dpi: float = 300, unit: str = "mil",
                     board_path: str = ""):
    """
    Draw a board area as a picture: copper (tracks, arcs, pads, fills,
    pours), vias, overlay and the board outline, in Altium's layer colours on
    black. Regions that are not copper (cutouts, keepouts) are not drawn.

    Drawn here from the board's objects, not captured from Altium's window:
    nothing in Altium moves, zooms or comes to the front.

    Args:
        bbox (list): [x1, y1, x2, y2] relative to the board origin, in unit.
            Default the whole board outline.
        layers (list): Layers to draw, by Altium's name (case, spaces and
            hyphens do not matter). Default Top Layer, Bottom Layer, Multi
            Layer and Top Overlay; e.g. ["Bottom Layer", "Bottom Overlay"] for
            the bottom side or ["Mid Layer 1"]. Through-hole pads and through
            vias show with any copper layer, a blind via only with a layer it
            spans.
        dpi (float): Pixels per inch of board (default 300); lowered so the
            longer side stays within 4000 pixels.
        unit (str): "mil" (default) or "mm", for bbox.
        board_path (str): Full path of the .PcbDoc; default the focused board.

    Returns:
        JSON (bbox, dpi, size, what was drawn per layer) and the PNG
    """
    import io
    import pcb_geometry as geo
    import render

    try:
        geo.unit_factor(unit)
    except ValueError as e:
        return json.dumps({"success": False, "error": str(e)})
    outline_reply, error = await _bridge_json("geometry", {"geometry": "outline",
                                                           "board_path": long_path(board_path)})
    if error:
        return json.dumps({"success": False, "error": error})
    origin = (outline_reply.get("origin_x", 0), outline_reply.get("origin_y", 0))
    try:
        outline = geo.parse_outline(outline_reply.get("outline", ""), origin, "mil")
        k = geo.unit_factor(unit) / geo.unit_factor("mil")
        if bbox:
            if not isinstance(bbox, list) or len(bbox) != 4:
                raise ValueError("bbox must be [x1, y1, x2, y2]")
            box = [float(v) * k for v in bbox]
        else:
            # Around the outline's arcs too, not only its vertices
            box = render.outline_box(outline)
            if not box:
                raise ValueError("the board has no outline; give bbox")
        x1, y1, x2, y2 = (geo.area_to_coord(v, "mil") for v in box)
    except (TypeError, ValueError) as e:
        return json.dumps({"success": False, "error": str(e)})
    reply, error = await _bridge_json("geometry", {
        "geometry": "area", "x1": str(min(x1, x2)), "y1": str(min(y1, y2)), "x2": str(max(x1, x2)),
        "y2": str(max(y1, y2)), "kinds": "|track|arc|via|pad|fill|region|text|", "limit": "200000",
        "shapes": "true", "board_path": long_path(board_path)})
    if error:
        return json.dumps({"success": False, "error": error})

    def draw():
        # A large board takes seconds to draw: off the event loop, in a thread
        objects = geo.select(reply.get("objects", []), origin, "mil")
        image, info = render.render_pcb(objects, box, layers, dpi, outline, stack=reply.get("copper_layers"))
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        return buf, info

    buf, info = await asyncio.to_thread(draw)
    info.update({"board_path": reply.get("board_path"), "bbox_mil": [round(v, 2) for v in box],
                 "objects": reply.get("total")})
    return [json.dumps(info, indent=1), MCPImage(data=buf.getvalue(), format="png")]


@_tool(read_only=True)
async def render_sheet(ctx: Context, sheet_path: str, bbox: list = None, dpi: float = 150, unit: str = "mil"):
    """
    Draw a schematic sheet, or part of it, as a picture: wires, buses,
    junctions, component bodies with pins, net labels, power ports, ports
    (pointed as their I/O type), sheet symbols with entries, texts, text
    frames, parameter sets, blankets (outline only), harness connectors,
    signal harnesses and placed pictures (a block diagram pasted as an image,
    say).

    This is a simplified redraw from the saved .SchDoc file, not Altium's
    screen: Altium need not have the sheet open and nothing in Altium
    changes, but changes not yet saved are not shown, and the sheet template
    (border, title block and a heading in it) is left out. To see exactly
    what Altium shows, use get_screenshot with target
    "document:<sheet name>".

    Do not conclude from a blank or sparse picture that something is missing
    from the sheet: read "pictures" and "not_drawn" in the result first.

    Args:
        sheet_path (str): Full path of the .SchDoc.
        bbox (list): [x1, y1, x2, y2] in sheet coordinates (Altium's origin
            at the bottom left), in unit. Default everything drawn.
        dpi (float): Pixels per inch of sheet (default 150); lowered so the
            longer side stays within 4000 pixels.
        unit (str): "mil" (default) or "mm".

    Returns:
        JSON and the PNG. The JSON has bbox in mils, dpi and size;
        pictures: every placed picture in view with its file name, box and
        drawn, or the problem (its image data is missing from the file or
        cannot be read, or it is only linked) - such a one is shown as a red
        crossed frame; not_drawn: what else is in view but left out, counted
        by kind (IEEE symbols, compile masks, ...).
    """
    import io
    import pcb_geometry as geo
    import render
    from schdoc_reader import read_pictures, read_schdoc_streams

    path = long_path(sheet_path)
    if not path.lower().endswith(".schdoc") or not os.path.isfile(path):
        return json.dumps({"success": False, "error": f"not a .SchDoc file: {sheet_path}"})
    try:
        k = geo.unit_factor(unit) / geo.unit_factor("mil")
        box = None
        if bbox:
            if not isinstance(bbox, list) or len(bbox) != 4:
                raise ValueError("bbox must be [x1, y1, x2, y2]")
            box = [float(v) * k for v in bbox]
    except (TypeError, ValueError) as e:
        return json.dumps({"success": False, "error": str(e)})

    def draw():
        # Reading, drawing and encoding all take time: off the event loop
        records, additional = read_schdoc_streams(path)
        image, info = render.render_sheet(records, box, dpi, read_pictures(path), additional)
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        return buf, info

    try:
        buf, info = await asyncio.to_thread(draw)
    except (ValueError, OSError) as e:
        return json.dumps({"success": False, "error": str(e)})
    info["sheet_path"] = path
    return [json.dumps(info, indent=1), MCPImage(data=buf.getvalue(), format="png")]


def _save_debug_screenshot(label: str, png_bytes: bytes):
    """Path of a debug copy of a capture, or None. A copy only on request, and
    with the per-user data: the install folder is replaced on every update
    (non-fatal if it fails)."""
    if os.environ.get("ALTIUM_MCP_DEBUG_SCREENSHOTS", "") in ("", "0"):
        return None
    try:
        debug_path = _data_dir() / f"screenshot_{label}.png"
        debug_path.parent.mkdir(parents=True, exist_ok=True)
        debug_path.write_bytes(png_bytes)
        logger.info(f"Saved debug screenshot to {debug_path}")
        return str(debug_path)
    except Exception as save_error:
        logger.warning(f"Could not save debug screenshot: {save_error}")
        return None


@_tool(read_only=True)
async def get_screenshot(ctx: Context, target: str = None, view_type: str = None,
                         zoom_to: list | str = None, open_if_closed: bool = False,
                         hide_floating_panels: bool = False, hide_hud: bool = False):
    """
    Take a screenshot of exactly one thing in Altium, returned as viewable image content.

    This shows a sheet or board exactly as Altium does, unsaved changes
    included. render_sheet and render_pcb draw their own simplified picture
    instead, without bringing Altium to the front.

    Say what to capture with `target`:
        "current"            the Altium window as it is now (the default).
                             Nothing is switched or opened.
        "document"           the editing area of the active document only.
        "document:<name>"    the editing area of that document: a file name
                             ("PD_Mon.SchDoc") or a full path; a sheet is fitted
                             whole. It must already
                             be open unless open_if_closed is true. The document
                             that was active before is brought back afterwards,
                             and one opened for the capture is closed again
                             (only when it has no unsaved changes).
        "dialog"             the topmost Altium dialog or popup menu.
        "panel:<name>"       one panel, e.g. "panel:Projects", "panel:Components".
        "region:x,y,w,h"     a rectangle inside Altium's main window, in
                             pixels of a "current" capture (0,0 = its top
                             left corner). A region reaching outside the
                             window is refused: nothing outside Altium is
                             ever captured.

    Altium comes to the front for about a second, because it only paints what
    is on screen; the window that was in front then gets the foreground back.
    On a hidden desktop a board's or sheet's canvas is drawn from its data
    instead (a dense board can take 20 s), and "canvas" says what that leaves out.

    Altium's own windows over a "current", "document" or "region" capture
    are checked too: with one of its dialogs over the area nothing is
    captured and the error names the dialog (see get_altium_windows and
    dismiss_dialog). A floating panel there (Messages, after run_drc) gives
    a warning, or is hidden for the capture with hide_floating_panels.

    Args:
        target (str): What to capture, see above. Default "current".
        view_type (str): Old form, kept for compatibility: 'pcb' or 'sch' brings
            some document of that kind to the front (opening one if none is
            open) and captures the whole window, a sheet fitted whole first.
            Ignored when target is given.
        zoom_to (list, optional): Component designators (e.g. ["U12", "R42"]).
            PCB only: Altium zooms to them before the capture. Works with
            "document" / "document:<board>" and view_type 'pcb'; given on its
            own it means view_type 'pcb'. "board" instead fits the whole
            board outline in the view (with "document" / "document:<board>";
            on its own it means target "document").
        open_if_closed (bool): Let "document:<name>" open a document of the
            open projects that is not open yet. Default false.
        hide_floating_panels (bool): Hide Altium's floating panels that lie
            over the capture while it is taken, and show them again after.
            Default false: they stay, and "warnings" says how much they cover.
        hide_hud (bool): Move the mouse pointer off the document view for
            the capture, and back after, when it is over it: Altium draws its
            heads-up coordinate display by the pointer. Default false: it
            moves the user's real pointer, so only turn it on when nobody is
            using the mouse.

    Returns:
        JSON metadata (what was captured: target, rectangle, captured_kind,
        captured_document, view_type, whether anything was switched, opened or
        closed, warnings, and saved_path: the PNG as a file in the server's
        own folder, where the newest 50 captures are kept; copy it to use
        the image elsewhere) plus the PNG image.
    """
    if isinstance(zoom_to, str) and zoom_to.strip().lower() == "board":
        zoom_to = "board"
        target = target if target and target.strip() else "document"
    elif isinstance(zoom_to, str):
        zoom_to = [zoom_to]   # one designator
    view_type = screenshot_target.implied_view_type(target, view_type, zoom_to)
    try:
        resolved = screenshot_target.resolve(target, view_type)
    except screenshot_target.TargetError as e:
        return json.dumps({"success": False, "error": str(e)})
    if resolved is not None and zoom_to and resolved.kind != "document":
        return json.dumps({"success": False,
                           "error": "zoom_to works with target 'document' or 'document:<board>' only"})

    async def capture():
        # Before anything is switched in Altium: nothing could be captured
        if not hidden_desktop.is_hidden() and await asyncio.to_thread(_desktop_denied):
            return json.dumps({"success": False, "error": screenshot_target.DESKTOP_DENIED_ERROR})
        if resolved is None:
            return await _view_type_screenshot(view_type, zoom_to, hide_floating_panels, hide_hud)
        return await _target_screenshot(resolved, zoom_to, open_if_closed, hide_floating_panels, hide_hud)
    result = await altium_bridge.capture_alone(capture)
    if isinstance(result, list):
        info = json.loads(result[0])
        try:
            info["saved_path"] = await asyncio.to_thread(
                screenshot_target.save_capture, _data_dir() / "screenshots", result[1].data, time.time())
        except OSError as e:
            info["save_error"] = f"Could not save the capture: {e}"
        result[0] = json.dumps(info)
    return result


@_tool(read_only=True)
async def get_altium_windows(ctx: Context) -> str:
    """
    List Altium's own dialogs and floating panels: the windows that can lie
    over a board and end up in a screenshot, or keep Altium waiting.

    Returns:
        str: JSON with windows [{hwnd, class, title, rect, kind, modal}],
             topmost first. kind is "dialog" or "panel" (a floating panel);
             modal says the dialog blocks Altium until it is closed (see
             dismiss_dialog).
    """
    def collect():
        hwnd, _ = _altium_main_window()
        if not hwnd:
            return {"success": False, "error": _no_main_window_error()}
        pid = win32process.GetWindowThreadProcessId(hwnd)[1]
        return {"success": True, "windows": _altium_window_list(hwnd, pid)}
    return json.dumps(await asyncio.to_thread(_run_dpi_aware, collect), indent=2)


@_tool()
async def dismiss_dialog(ctx: Context, dialog: str | int) -> str:
    """
    Close an open Altium dialog, such as one left over a board that keeps
    get_screenshot from capturing it, as its close box does: whatever it
    asks about is left unapplied. Only Altium's own dialogs, as
    get_altium_windows lists them: never its main window, a panel or a
    window of another program.

    No button is ever pressed: a button commits what the dialog asks about
    (Save changes? No, Project Options OK, Execute Changes), and a dialog an
    agent opened cannot be told from one the user is filling in.

    Args:
        dialog (str | int): The dialog's hwnd (from get_altium_windows) or its title

    Returns:
        str: JSON with closed (the dialog went away), its class and title
    """
    def dismiss():
        hwnd, _ = _altium_main_window()
        if not hwnd:
            return {"success": False, "error": _no_main_window_error()}
        pid = win32process.GetWindowThreadProcessId(hwnd)[1]
        target, why = screenshot_target.dismissable(_altium_window_list(hwnd, pid), dialog)
        if target is None:
            return {"success": False, "error": why}
        closed = _close_dialog(target["hwnd"])
        out = {"success": closed, "closed": closed, "class": target["class"], "title": target["title"]}
        if not closed:
            out["error"] = ("The dialog is still open after 3 s. A question with no close box (Yes/No) "
                            "ignores closing: answer it in Altium.")
        return out
    return json.dumps(await asyncio.to_thread(_run_dpi_aware, dismiss), indent=2)


def _close_dialog(h) -> bool:
    """Close a dialog as its close box does (WM_CLOSE); whether it went away within 3 s."""
    win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
    for _ in range(30):
        time.sleep(0.1)
        if not (win32gui.IsWindow(h) and win32gui.IsWindowVisible(h)):
            return True
    return False


def _is_resident_form(title: str) -> bool:
    return resident.parse_caption(title) is not None


def _wedge_view() -> Optional[dict]:
    """What Altium shows while a script of ours is stuck (A112): its window
    in front and its dialogs (screenshot_target.wedge_view), or None."""
    def view():
        hwnd, title = _altium_main_window()
        if not hwnd:
            return None
        pid = win32process.GetWindowThreadProcessId(hwnd)[1]
        texts = {d.hwnd: d.text for d in sandbox.altium_dialogs()}
        return screenshot_target.wedge_view(title, win32gui.GetClassName(hwnd),
                                            _altium_window_list(hwnd, pid), texts, _is_resident_form)
    try:
        return _run_dpi_aware(view)
    except Exception as e:
        logger.warning(f"could not list Altium's windows: {e}")
        return None


def _modal_dialog() -> Optional[dict]:
    """The modal dialog of Altium's a script waits on (A112), or None."""
    hwnd, _ = _altium_main_window()
    if not hwnd:
        return None
    pid = win32process.GetWindowThreadProcessId(hwnd)[1]
    return screenshot_target.blocking_dialog(_altium_window_list(hwnd, pid), _is_resident_form)


def _altium_is_free() -> bool:
    """Altium answers window messages and no modal dialog holds it, so no
    script is running in it, unless one has it answer them (ProcessMessages).
    False when its windows cannot be read."""
    try:
        return (not sandbox.altium_hung()
                and _run_dpi_aware(lambda: _altium_main_window()[0] is not None and _modal_dialog() is None))
    except Exception as e:
        logger.warning(f"could not read Altium's windows: {e}")
        return False


def _recover_wedged(sb) -> dict:
    """sb.recover(); when that fails, close the modal dialog of Altium's the
    script waits on, as dismiss_dialog does, once, and try once more (A112).
    The run's watch answers only message boxes (sandbox.altium_dialogs), so
    a dialog such as PCB:Zoom's "Zoom Value" box holds the script until then."""
    recovery = sb.recover()
    if recovery["recovered"]:
        return recovery

    def close_one():
        target = _modal_dialog()
        if target is None:
            return None
        return {"class": target["class"], "title": target["title"], "closed": _close_dialog(target["hwnd"])}
    try:
        closed = _run_dpi_aware(close_one)
    except Exception as e:
        logger.warning(f"could not close Altium's dialog: {e}")
        closed = None
    if closed is None:
        return recovery
    again = sb.recover(attempts=1)
    return {"recovered": again["recovered"], "attempts": recovery["attempts"] + 1, "dialog_closed": closed}


def _altium_main_window():
    """(hwnd, title) of Altium's main frame, or (None, None)."""
    found = []

    def collect(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and "Altium" in win32gui.GetWindowText(hwnd) \
                and not win32gui.IsIconic(hwnd):
            found.append(screenshot_target.Win(
                hwnd=hwnd, cls="", text=win32gui.GetWindowText(hwnd),
                rect=_visible_rect(hwnd),
                pid=win32process.GetWindowThreadProcessId(hwnd)[1]))
        return True
    win32gui.EnumWindows(collect, 0)
    frame = screenshot_target.pick_main_window(found, set(win_processes.pids_by_name("X2.EXE")))
    return (frame.hwnd, frame.text) if frame else (None, None)


def _no_main_window_error():
    """Why _altium_main_window found none: Altium is minimized, or not there (A143)."""
    pids = set(win_processes.pids_by_name("X2.EXE"))
    minimized = []

    def collect(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32gui.IsIconic(hwnd) \
                and win32gui.GetClassName(hwnd) == "TDocumentForm" \
                and win32process.GetWindowThreadProcessId(hwnd)[1] in pids:
            minimized.append(hwnd)
        return True
    win32gui.EnumWindows(collect, 0)
    return screenshot_target.MINIMIZED_ERROR if minimized else "No Altium window found"


def _dwm_attribute(hwnd, attribute, value):
    import ctypes
    from ctypes import wintypes
    try:
        return ctypes.windll.dwmapi.DwmGetWindowAttribute(
            wintypes.HWND(hwnd), attribute, ctypes.byref(value), ctypes.sizeof(value)) == 0
    except Exception:
        return False


def _visible_rect(hwnd):
    """The part of a top-level window that is drawn. GetWindowRect also counts
    the invisible resize border: 8 px around a maximised window, which then
    reaches onto the next monitor and over the taskbar. Child windows have no
    such border; for them DWM fails and GetWindowRect is right."""
    from ctypes import wintypes
    r = wintypes.RECT()
    if _dwm_attribute(hwnd, 9, r) and r.right > r.left and r.bottom > r.top:  # DWMWA_EXTENDED_FRAME_BOUNDS
        return (r.left, r.top, r.right, r.bottom)
    return tuple(win32gui.GetWindowRect(hwnd))


def _is_cloaked(hwnd):
    """Visible to Windows but not drawn (e.g. apps on another virtual desktop)."""
    from ctypes import wintypes
    cloaked = wintypes.DWORD(0)
    return _dwm_attribute(hwnd, 14, cloaked) and cloaked.value != 0  # DWMWA_CLOAKED


def _win(hwnd, parent_cls=""):
    return screenshot_target.Win(hwnd=hwnd, cls=win32gui.GetClassName(hwnd),
                                 text=win32gui.GetWindowText(hwnd),
                                 rect=_visible_rect(hwnd), parent_cls=parent_cls)


def _windows_from_top(hwnd):
    """Every top-level window above hwnd in z-order, topmost first. By
    FindWindowEx: EnumWindows and GetWindow leave out the z-order bands above
    the desktop's, where the Windows shell draws its taskbar previews, Start
    and notifications (A133)."""
    for _ in range(5):
        above, h = [], 0
        try:
            while True:
                h = win32gui.FindWindowEx(0, h, None, None)
                if h == hwnd:
                    return above
                if not h or len(above) > 10000:
                    break
                above.append(h)
        except Exception:
            pass  # the window the walk stood on went away: from the top again
    raise RuntimeError("Nothing was captured: the windows over Altium could not be listed. Try again.")


def _region_box(hwnd):
    """The box of a window's region, relative to the window; None without a region."""
    region = win32gui.CreateRectRgnIndirect((0, 0, 0, 0))
    try:
        win32gui.GetWindowRgn(hwnd, region)
        return win32gui.GetRgnBox(region)[1]
    except Exception:
        return None     # pywin32 raises for a window that has none
    finally:
        win32gui.DeleteObject(region)


def _is_transparent(hwnd):
    """A layered window at alpha 0: visible to Windows, nothing drawn."""
    try:
        _, alpha, flags = win32gui.GetLayeredWindowAttributes(hwnd)
    except Exception:
        return False  # not layered, or drawn with an alpha of its own
    return bool(flags & win32con.LWA_ALPHA) and alpha == 0


def _windows_above(hwnd, pid):
    """Drawn top-level windows of other programs above hwnd, topmost first."""
    desktop = set()
    win32gui.EnumWindows(lambda h, _: desktop.add(h) or True, 0)
    out = []
    for h in _windows_from_top(hwnd):
        try:
            if not win32gui.IsWindowVisible(h) or win32gui.IsIconic(h) or _is_cloaked(h) or _is_transparent(h) \
                    or win32process.GetWindowThreadProcessId(h)[1] == pid:
                continue
            w = _win(h)
            w.pid = win32process.GetWindowThreadProcessId(h)[1]
            if h not in desktop:
                region = _region_box(h)
                w.taskbar_preview = screenshot_target.is_taskbar_preview(w.cls, region)
                w.rect = screenshot_target.shell_window_rect(w.rect, region)
            if w.width > 0 and w.height > 0:
                out.append(w)
        except Exception:
            pass  # the window went away meanwhile
    return out


def _covered_refusal(cover):
    """The result of a capture refused for the windows of cover over it."""
    programs = [os.path.basename(win_processes.image_path(w.pid)) for w in cover if not w.taskbar_preview]
    return {"success": False, "error": screenshot_target.covering_error(
        programs, any(w.taskbar_preview for w in cover))}


def _altium_top_windows(pid):
    """Altium's visible top-level windows, topmost first."""
    out = []

    def collect(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32process.GetWindowThreadProcessId(hwnd)[1] == pid:
            out.append(_win(hwnd))
        return True
    win32gui.EnumWindows(collect, 0)
    return out


def _altium_window_list(hwnd, pid):
    """Altium's dialogs and floating panels besides its main frame hwnd."""
    tops = [w for w in _altium_top_windows(pid) if not win32gui.IsIconic(w.hwnd)]
    return screenshot_target.altium_windows(tops, hwnd, bool(win32gui.IsWindowEnabled(hwnd)))


def _visible_children(hwnd):
    out = []

    def collect(child, _):
        if win32gui.IsWindowVisible(child):
            parent = win32gui.GetParent(child)
            out.append(_win(child, win32gui.GetClassName(parent) if parent else ""))
        return True
    try:
        win32gui.EnumChildWindows(hwnd, collect, 0)
    except Exception:
        pass  # EnumChildWindows raises when the callback list is empty
    return out


def _restore_editor_window_of(document):
    """Restore a minimized Altium editor window holding a tab of document.
    Client.ShowDocument leaves Altium's focus where it was for a document in
    a minimized editor window (a second one, Client:NewDocumentForm, or the
    main one), and a part from an .IntLib is placed only on the sheet in
    front (A120). Returns whether a window was restored."""
    pids = set(win_processes.pids_by_name("X2.EXE"))
    forms = []

    def collect(hwnd, _):
        if win32gui.IsIconic(hwnd) and win32process.GetWindowThreadProcessId(hwnd)[1] in pids \
                and win32gui.GetClassName(hwnd) == "TDocumentForm":
            forms.append(hwnd)
        return True
    win32gui.EnumWindows(collect, 0)
    restored = False
    for hwnd in forms:
        children = []

        def child(c, _):
            if win32gui.GetClassName(c) == "TViewComponent":
                parent = win32gui.GetParent(c)
                children.append(screenshot_target.Win(
                    hwnd=c, cls="TViewComponent", text=win32gui.GetWindowText(c), rect=(0, 0, 0, 0),
                    parent_cls=win32gui.GetClassName(parent) if parent else ""))
            return True
        try:
            win32gui.EnumChildWindows(hwnd, child, 0)
        except Exception:
            pass  # EnumChildWindows raises when the callback list is empty
        if screenshot_target.holds_document(children, document):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            restored = True
    return restored


def _virtual_screen():
    x, y = win32api.GetSystemMetrics(76), win32api.GetSystemMetrics(77)
    return (x, y, x + win32api.GetSystemMetrics(78), y + win32api.GetSystemMetrics(79))


def _grab_screen_rect(rect) -> Image.Image:
    """Copy a rectangle of the screen (physical pixels). CAPTUREBLT takes
    layered windows along, which popup menus and some dialogs are."""
    left, top, right, bottom = rect
    width, height = right - left, bottom - top
    desktop = win32gui.GetDesktopWindow()
    hwnd_dc = win32gui.GetWindowDC(desktop)
    mfc_dc = save_dc = bitmap = None
    try:
        mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
        save_dc = mfc_dc.CreateCompatibleDC()
        bitmap = win32ui.CreateBitmap()
        bitmap.CreateCompatibleBitmap(mfc_dc, width, height)
        save_dc.SelectObject(bitmap)
        save_dc.BitBlt((0, 0), (width, height), mfc_dc, (left, top), win32con.SRCCOPY | 0x40000000)
        info = bitmap.GetInfo()
        return Image.frombuffer('RGB', (info['bmWidth'], info['bmHeight']),
                                bitmap.GetBitmapBits(True), 'raw', 'BGRX', 0, 1)
    finally:
        if save_dc is not None:
            save_dc.DeleteDC()
        if bitmap is not None and bitmap.GetHandle():
            win32gui.DeleteObject(bitmap.GetHandle())
        if mfc_dc is not None:
            mfc_dc.DeleteDC()
        win32gui.ReleaseDC(desktop, hwnd_dc)


def _run_dpi_aware(fn):
    """Run fn with this thread per-monitor DPI aware, so window rectangles
    and the screen copy are both in physical pixels (see get_screenshot)."""
    import ctypes
    set_dpi_context = ctypes.windll.user32.SetThreadDpiAwarenessContext
    set_dpi_context.restype = ctypes.c_void_p
    set_dpi_context.argtypes = [ctypes.c_void_p]
    previous = set_dpi_context(-4) or set_dpi_context(-3)
    try:
        return fn()
    finally:
        if previous:
            set_dpi_context(previous)


def _desktop_denied() -> bool:
    """True while Windows gives this process no input desktop: the screen
    is locked or a secure desktop (UAC, Ctrl+Alt+Del) is up. GetCursorPos
    then fails with "Access is denied"; it only reads the pointer."""
    try:
        win32api.GetCursorPos()
        return False
    except Exception:
        return True


def _target_window(t, hwnd, document, tops):
    """(the window t names, "") or (None, why there is none): a dialog of
    tops, Altium's top windows, else a part of its main window hwnd, by
    default all of it. document is the one a document target means."""
    if t.kind == "dialog":
        window = screenshot_target.pick_dialog(tops)
        return window, "" if window else "No Altium dialog is open"
    if t.kind == "panel":
        children = _visible_children(hwnd)
        window = screenshot_target.pick_panel(children, t.name)
        return window, "" if window else (f"Panel '{t.name}' is not visible. Visible panels: "
                                          + (", ".join(screenshot_target.panel_names(children)) or "none"))
    if t.kind == "document":
        children = _visible_children(hwnd)
        window = screenshot_target.pick_document_view(children, document)
        views = [v.text for v in screenshot_target.document_views(children)]
        return window, "" if window else (f"No visible editing area for '{document or 'the active document'}'. "
                                          f"Visible documents: {', '.join(views) or 'none'}")
    return _win(hwnd), ""


def _printed_target(t, document, focused, switched):
    """The first half of _hidden_desktop_capture, in a thread: {"error"}, or
    Altium's window as it draws itself ("image", of the rectangle "frame"),
    the part t names ("rect", "window"), the documents' canvases there
    ("canvases": the canvas, its view's title, the pieces of image over it),
    the floating panels over it and the modal dialog Altium waits on."""
    hwnd, _ = _altium_main_window()
    if not hwnd:
        return {"error": _no_main_window_error()}
    pid = win32process.GetWindowThreadProcessId(hwnd)[1]
    time.sleep(1.0 if switched else 0.2)  # let a view just shown paint its tabs and panels
    tops = [w for w in _altium_top_windows(pid) if not _is_resident_form(w.text)]
    window, error = _target_window(t, hwnd, document, tops)
    if window is None:
        return {"error": error}
    if t.kind == "dialog":
        return {"image": _print_window(window.hwnd), "frame": window.rect, "rect": window.rect, "window": window,
                "canvases": [], "panels": [], "modal": None}
    frame, windows = _win(hwnd).rect, _altium_window_list(hwnd, pid)
    if t.kind == "region":
        window, rect = None, screenshot_target.region_in_window(t.region, frame)
    else:
        rect = screenshot_target.clip(window.rect, frame)
        if rect is None:
            return {"error": f"'{t.describe()}' is outside Altium's main window"}
    panels = []
    if t.kind != "panel":
        # A dialog is not in the picture, but it is what Altium is showing
        refusal, panels = screenshot_target.altium_windows_over(rect, windows)
        if refusal:
            return {"error": refusal}
    children = _visible_children(hwnd)
    if focused:
        refusal = screenshot_target.view_type_refusal(children, focused)
        if refusal:
            return {"error": refusal}
    image = _print_window(hwnd)
    canvases = []
    for canvas, title in screenshot_target.document_canvases(children, rect) if t.kind != "panel" else ():
        # Altium's Active Bar lies over a canvas, a window beside it: kept
        over = []
        for c in children:
            if c.rect != canvas.rect and c.width > 0 and c.height > 0 \
                    and screenshot_target.clip(c.rect, canvas.rect) == c.rect \
                    and not win32gui.IsChild(canvas.hwnd, c.hwnd):
                at = (c.rect[0] - frame[0], c.rect[1] - frame[1])
                piece = image.crop((*at, at[0] + c.width, at[1] + c.height))
                if piece.getbbox():  # not all black: a window behind the canvas
                    over.append((piece, at))
        canvases.append((canvas, title, over))
    views = screenshot_target.document_views(children) if t.kind in ("current", "document") else []
    return {"image": image, "frame": frame, "rect": rect, "window": window, "canvases": canvases, "panels": panels,
            "modal": screenshot_target.blocking_dialog(windows, _is_resident_form),
            "active_document_view": views[0].text if views else None}


async def _drawn_canvas(title, size):
    """(picture, what the reply says of it) of the canvas of the view titled
    title: the area Altium shows, drawn from the document's data in size.
    Raises ValueError with why there is none."""
    import pcb_layers

    # With no path it switches nothing, and says what is in front
    focus, error = await _bridge_json("focus_document", {"path": "", "close_path": "", "open_if_closed": "false"})
    if error:
        raise ValueError(error)
    path, kind = focus.get("focused_document") or "", (focus.get("focused_kind") or "").upper()
    name = screenshot_target.view_document(title)
    if os.path.basename(path).lower() != name.lower():
        raise ValueError(f"Altium has {os.path.basename(path) or 'no document'} focused, and only the focused "
                         f"document's view says which area it shows")
    if kind not in screenshot_target.CANVAS_TOOLS:
        raise ValueError(f"on a hidden desktop it can only be drawn, and render_pcb and render_sheet draw a board "
                         f"or a sheet, not a document of kind {kind or 'unknown'}")
    area = screenshot_target.view_area(kind, focus.get("view_state") or "")
    if area is None:
        raise ValueError("Altium did not say which area it shows")
    box = list(area.box)
    dpi = size[0] * 1000 / (box[2] - box[0])
    about = {"document": name, "drawn_by": screenshot_target.CANVAS_TOOLS[kind]}
    if kind == "PCB":
        outline, error = await _bridge_json("geometry", {"geometry": "outline", "board_path": long_path(path)})
        if error:
            raise ValueError(error)
        x0, y0 = outline.get("origin_x", 0) / 1e4, outline.get("origin_y", 0) / 1e4
        box = [box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0]
        layers = pcb_layers.shown_object_layers(json.loads(await get_pcb_layers(None)))
        reply = await render_pcb(None, box, layers, dpi, "mil", path)
    else:
        reply = await render_sheet(None, path, box, dpi)
    if not isinstance(reply, list):
        raise ValueError(json.loads(reply).get("error", "it could not be drawn"))
    picture = Image.open(io.BytesIO(reply[1].data)).convert("RGB")
    if picture.size != tuple(size):
        picture = picture.resize(size, Image.LANCZOS)
    if area.flipped:
        picture = picture.transpose(Image.FLIP_LEFT_RIGHT)
    about["bbox_mil"] = [round(v, 1) for v in box]
    if kind == "PCB":
        about["layers"] = [n for n in json.loads(reply[0]).get("drawn", {}) if n not in ("vias", "texts")]
    about["note"] = screenshot_target.canvas_note(kind, area)
    return picture, about


async def _hidden_desktop_capture(t, info, hide_floating_panels=False, hide_hud=False, focused=""):
    """What get_screenshot captures where Altium is on no screen (A199): its
    window, a panel or a dialog as the window draws itself, and in it the
    canvas of a board or a sheet, which stays black there, drawn from its
    data. focused is the document a view_type capture is of. Fills info;
    {"success": True, "png"} or {"success": False, "error"}."""
    switched = bool(info.get("switched_document") or info.get("opened_document") or focused)
    try:
        seen = await asyncio.wait_for(asyncio.to_thread(
            _run_dpi_aware, lambda: _printed_target(t, info.get("document") or "", focused, switched)), timeout=20)
    except asyncio.TimeoutError:
        return {"success": False, "error": "Screenshot operation timed out"}
    except (screenshot_target.TargetError, RuntimeError) as e:
        return {"success": False, "error": str(e)}
    if "error" in seen:
        return {"success": False, "error": seen["error"]}
    image, frame, rect = seen["image"], seen["frame"], seen["rect"]
    info.update(screenshot_target.unseen_panels(seen["panels"], hide_floating_panels))
    warnings = info.pop("warnings", [])
    if hide_hud:
        warnings.append(screenshot_target.HUD_WARNING)
    for canvas, title, over in seen["canvases"]:
        name = screenshot_target.view_document(title)
        try:
            if seen["modal"]:
                # A command would only wait for it
                raise ValueError(f"Altium waits on its dialog '{seen['modal']['title']}'; capture it with "
                                 f"target=\"dialog\", or close it with dismiss_dialog, and try again")
            picture, info["canvas"] = await _drawn_canvas(title, (canvas.width, canvas.height))
        except ValueError as e:
            if t.kind == "document" or focused:
                return {"success": False, "error": f"Nothing was captured: the canvas of {name} is not drawn: {e}."}
            warnings.append(f"The canvas of {name} is black in the picture: {e}.")
            continue
        image.paste(picture, (canvas.rect[0] - frame[0], canvas.rect[1] - frame[1]))
        for piece, at in over:
            image.paste(piece, at)
    image = image.crop((rect[0] - frame[0], rect[1] - frame[1], rect[2] - frame[0], rect[3] - frame[1]))
    window = seen["window"]
    info["window_class"], info["window_title"] = (window.cls, window.text) if window else (None, None)
    if t.kind in ("current", "document"):
        info["active_document_view"] = seen["active_document_view"]
    info["blank"] = screenshot_target.is_blank(image)
    if warnings:
        info["warnings"] = warnings
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    info.update(screenshot_target.captured_metadata(t, info.get("document"), "", info.get("active_document_view")))
    info.update({"rect": list(rect), "width": image.width, "height": image.height, "image_format": "PNG",
                 "debug_file": _save_debug_screenshot(t.kind, buffer.getvalue())})
    return {"success": True, "png": buffer.getvalue()}


async def _target_screenshot(t, zoom_to, open_if_closed, hide_floating_panels=False, hide_hud=False):
    logger.info(f"Screenshot of {t.describe()} (zoom_to={zoom_to}, open_if_closed={open_if_closed})")
    previous_window = win32gui.GetForegroundWindow()
    info = {"success": True, "target": t.describe(), "switched_document": False,
            "opened_document": False, "closed_again": False, "restored_document": None}
    restore_path = opened_path = None
    focused_kind = ""

    # Only a named document (or a zoom) needs Altium itself; everything else
    # is read from the windows, so it also works while a dialog is open
    if t.kind == "document" and (t.name or zoom_to):
        # The capture below needs Altium in front: let it keep the foreground
        # it takes for this command (given back after the capture)
        response = await altium_bridge.execute_command(
            "focus_document", screenshot_target.focus_params(t, zoom_to, open_if_closed),
            leave_altium_in_front=True)
        if not response.get("success", False):
            await asyncio.to_thread(_return_foreground, previous_window)
            return json.dumps({"success": False, "target": t.describe(),
                               "error": response.get("error", "Could not bring the document to the front")})
        focus = response.get("result", {})
        focus = focus if isinstance(focus, dict) else {}
        before = focus.get("previous_document") or ""
        now = focus.get("focused_document") or ""
        focused_kind = focus.get("focused_kind") or ""
        info["document"] = now or None
        info["switched_document"] = bool(before and now and before.lower() != now.lower())
        info["opened_document"] = bool(focus.get("opened"))
        if "zoomed_component_count" in focus:
            info["zoomed_component_count"] = focus["zoomed_component_count"]
        if "zoomed_board" in focus:
            info["zoomed_board"] = focus["zoomed_board"]
        if "fitted_sheet" in focus:
            info["fitted_sheet"] = focus["fitted_sheet"]
        if info["switched_document"]:
            restore_path = before
        if info["opened_document"]:
            opened_path = now

    def capture():
        hwnd, title = _altium_main_window()
        if not hwnd:
            return {"success": False, "error": _no_main_window_error()}
        pid = win32process.GetWindowThreadProcessId(hwnd)[1]

        def altium_in_front():
            fg = win32gui.GetForegroundWindow()
            return bool(fg) and win32process.GetWindowThreadProcessId(fg)[1] == pid

        # Always raise the main frame, even when some Altium window already
        # has the foreground: a document Altium has just opened is not painted
        # until its frame is brought up (seen with a freshly opened board)
        try:
            foreground_guard.altium_wanted()
            _bring_to_front(hwnd)
        except Exception as e:
            logger.warning(f"Could not bring Altium to the front: {e}")
        activated = False
        deadline = time.time() + 1.5
        while time.time() < deadline and not activated:
            time.sleep(0.1)
            activated = altium_in_front()
        # Let a switched or freshly shown view paint
        time.sleep(1.0 if info["switched_document"] or info["opened_document"] else 0.4)

        hidden = []
        parked_from = None
        try:
            window, error = _target_window(t, hwnd, info.get("document") or "", _altium_top_windows(pid))
            if window is None:
                return {"success": False, "error": error}
            if t.kind == "region":
                # Relative to the main window exactly as "current" captures it
                frame = screenshot_target.clip(_win(hwnd).rect, _virtual_screen())
                if frame is None:
                    return {"success": False, "error": "Altium's main window is off the screen"}
                try:
                    rect = screenshot_target.region_in_window(t.region, frame)
                except screenshot_target.TargetError as e:
                    return {"success": False, "error": str(e)}
                info["window_class"] = None
                info["window_title"] = None
            else:
                rect = screenshot_target.clip(window.rect, _virtual_screen())
                if rect is None:
                    return {"success": False, "error": f"'{t.describe()}' is off the screen"}
                info["window_class"] = window.cls
                info["window_title"] = window.text
            if t.kind in ("current", "document"):
                views = screenshot_target.document_views(_visible_children(hwnd))
                info["active_document_view"] = views[0].text if views else None
            if hide_hud:
                try:
                    pointer = win32api.GetCursorPos()
                except Exception:
                    # locked since the check above: no pointer move, no capture
                    return {"success": False, "error": screenshot_target.DESKTOP_DENIED_ERROR}
                view_rects = [v.rect for v in screenshot_target.document_views(_visible_children(hwnd))]
                spot = screenshot_target.park_point(view_rects, _virtual_screen(), pointer)
                if spot:
                    win32api.SetCursorPos(spot)
                    parked_from = pointer
                    time.sleep(0.3)  # let Altium take the display (and any hover tip) away
            # Altium's own dialogs and floating panels are above its frame:
            # a screen copy would show them over the view
            if t.kind in ("current", "document", "region"):
                refusal, panels = screenshot_target.altium_windows_over(rect, _altium_window_list(hwnd, pid))
                if refusal:
                    return {"success": False, "error": refusal}
                if panels and hide_floating_panels:
                    for panel in panels:
                        win32gui.ShowWindow(panel["hwnd"], win32con.SW_HIDE)
                        hidden.append(panel["hwnd"])
                    info["hidden_panels"] = [panel["title"] or panel["class"] for panel in panels]
                    time.sleep(0.4)  # let Altium paint what they covered
                elif panels:
                    info["warnings"] = [screenshot_target.panel_warning(panel) for panel in panels]
            # The capture is a copy of the screen: refuse it when a window of
            # another program lies over the area, before and after the copy
            top = window.hwnd if t.kind == "dialog" else hwnd

            def covered():
                return screenshot_target.covering(rect, _windows_above(top, pid))
            cover = covered()
            if cover:
                return _covered_refusal(cover)
            img = _grab_screen_rect(rect)
            # A view that was just opened or switched to can still be unpainted
            # (all one colour): give it up to about 5 s more
            tries = 0
            while screenshot_target.is_blank(img) and tries < 10 and t.kind != "region":
                time.sleep(0.5)
                tries += 1
                img = _grab_screen_rect(rect)
            cover = covered()
            if cover:
                return _covered_refusal(cover)
            if t.kind in ("current", "document", "region"):
                # a dialog Altium opened while the capture was being taken
                refusal, _ = screenshot_target.altium_windows_over(rect, _altium_window_list(hwnd, pid))
                if refusal:
                    return {"success": False, "error": refusal}
            info["blank"] = screenshot_target.is_blank(img)
            info["paint_retries"] = tries
        finally:
            for h in hidden:
                try:
                    win32gui.ShowWindow(h, win32con.SW_SHOWNOACTIVATE)
                except Exception:
                    pass  # the panel was closed meanwhile
            if parked_from:
                try:
                    win32api.SetCursorPos(parked_from)
                except Exception:
                    pass  # e.g. the desktop is locked
            _return_foreground(previous_window)
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        png_bytes = buffer.getvalue()
        info.update(screenshot_target.captured_metadata(
            t, info.get("document"), focused_kind, info.get("active_document_view")))
        info.update({"rect": list(rect), "width": rect[2] - rect[0], "height": rect[3] - rect[1],
                     "foreground_confirmed": activated, "image_format": "PNG",
                     "debug_file": _save_debug_screenshot(t.kind, png_bytes)})
        return {"success": True, "png": png_bytes}

    try:
        if hidden_desktop.is_hidden():
            result = await _hidden_desktop_capture(t, info, hide_floating_panels, hide_hud)
        else:
            try:
                result = await asyncio.wait_for(asyncio.to_thread(_run_dpi_aware, capture), timeout=20)
            except asyncio.TimeoutError:
                result = {"success": False, "error": "Screenshot operation timed out"}
    finally:
        # Put Altium back the way it was, also when the capture failed
        if restore_path or opened_path:
            back = await altium_bridge.execute_command(
                "focus_document", {"path": restore_path or "", "close_path": opened_path or "",
                                   "open_if_closed": "false"})
            ok = back.get("success", False)
            res = back.get("result", {}) if ok else {}
            res = res if isinstance(res, dict) else {}
            info["restored_document"] = restore_path if (restore_path and ok) else None
            info["closed_again"] = bool(res.get("closed"))
            if not ok:
                info["restore_error"] = back.get("error", "unknown error")
            # That command brought Altium up again
            await asyncio.to_thread(_return_foreground, previous_window)

    if not result.get("success", False):
        out = {"success": False, "target": t.describe(), "error": result.get("error", "unknown error")}
        for k in ("restored_document", "closed_again", "restore_error"):
            if info.get(k):
                out[k] = info[k]
        return json.dumps(out)
    return [json.dumps(info), MCPImage(data=result["png"], format="png")]


async def _view_type_screenshot(view_type: str, zoom_to: list = None, hide_floating_panels=False, hide_hud=False):
    """The old get_screenshot: view_type 'pcb'/'sch' focuses some document of
    that kind (opening one when none is open) and captures the whole window."""
    logger.info(f"Taking screenshot of Altium {view_type} window (zoom_to={zoom_to})")
    previous_window = win32gui.GetForegroundWindow()

    try:
        # First, execute the Altium command to ensure the right document type
        # is focused, optionally zooming to the requested components
        params = {"view_type": view_type.lower()}
        warnings = []
        if zoom_to and view_type.lower() == "sch":
            # A sheet is fitted whole instead (A60)
            warnings.append("zoom_to is for PCB only; the sheet was fitted whole")
        elif zoom_to:
            params["designators"] = zoom_to
        # The capture needs Altium in front: let it keep the foreground it
        # takes for this command (given back after the capture, below)
        response = await altium_bridge.execute_command(
            "take_view_screenshot",
            params,
            leave_altium_in_front=True
        )
        
        # Check for success
        if not response.get("success", False):
            error_msg = response.get("error", "Unknown error")
            logger.error(f"Error focusing {view_type} document: {error_msg}")
            return json.dumps({"success": False, "error": f"Failed to focus the correct document type: {error_msg}"})

        # Altium reports which document ended up focused. If it is not the
        # kind that was asked for (typically: no document of that kind is
        # open), say so instead of returning the wrong editor labelled as
        # the requested view.
        focus_info = response.get("result", {})
        focus_info = focus_info if isinstance(focus_info, dict) else {}
        focused_kind = str(focus_info.get("focused_kind", "") or "").upper()
        focused_document = focus_info.get("focused_document", "")
        wanted_kind = {"pcb": "PCB", "sch": "SCH"}.get(view_type.lower())
        if wanted_kind and focused_kind and focused_kind != wanted_kind:
            logger.error(f"Requested {view_type} view but {focused_kind} document is focused")
            return json.dumps({
                "success": False,
                "error": f"Requested a '{view_type}' view but Altium has a {focused_kind} "
                         f"document focused ({focused_document}). Is a "
                         f"{wanted_kind} document open in the active project?",
                "requested_view_type": view_type,
                "focused_kind": focused_kind,
                "focused_document": focused_document})

        if hidden_desktop.is_hidden():
            info = {"success": True}
            result = await _hidden_desktop_capture(screenshot_target.Target("current"), info, hide_floating_panels,
                                                   hide_hud, focused=focused_document)
            if not result["success"]:
                return json.dumps(result)
            if "zoomed_component_count" in focus_info:
                info["zoomed_component_count"] = focus_info["zoomed_component_count"]
            if warnings:
                info["warnings"] = warnings + info.get("warnings", [])
            return [json.dumps(info), MCPImage(data=result["png"], format="png")]

        # The capture runs in a worker thread: it waits for Altium to come to
        # the front and paint, which must not block the server's event loop
        import ctypes

        def capture_in_physical_pixels():
            # Work in physical pixels. Python is not DPI aware, so on a
            # scaled display Windows hands this process window rects
            # divided by the scale factor (1080x902 for a 2160x1804
            # window at 200%), while the BitBlt copies the window's real
            # pixels: the capture came back as only the top-left part of
            # the window. Per-monitor awareness for this thread gives
            # GetWindowRect the physical size. The worker thread is pooled
            # and reused, so its previous setting is restored afterwards.
            # V2 (-4) needs Windows 10 1703; V1 (-3) is the fallback.
            set_dpi_context = ctypes.windll.user32.SetThreadDpiAwarenessContext
            set_dpi_context.restype = ctypes.c_void_p
            set_dpi_context.argtypes = [ctypes.c_void_p]
            previous_dpi_context = set_dpi_context(-4) or set_dpi_context(-3)
            if not previous_dpi_context:
                logger.warning("Could not make the capture thread DPI aware; on a scaled display the capture may show only part of the window")
            try:
                return capture_screenshot()
            finally:
                if previous_dpi_context:
                    set_dpi_context(previous_dpi_context)

        def capture_screenshot():
            try:
                # Find Altium's main frame: a window of an X2.EXE process,
                # not just any window with "Altium" in its title (a browser
                # tab can have that too). See window_capture.pick_main_frame.
                top_windows = []

                def collect_windows(hwnd, _):
                    if win32gui.IsWindowVisible(hwnd):
                        top_windows.append({
                            "handle": hwnd,
                            "title": win32gui.GetWindowText(hwnd),
                            "class_name": win32gui.GetClassName(hwnd),
                            "rect": win32gui.GetWindowRect(hwnd),
                            "pid": win32process.GetWindowThreadProcessId(hwnd)[1],
                            "iconic": bool(win32gui.IsIconic(hwnd)),
                        })
                    return True

                win32gui.EnumWindows(collect_windows, 0)
                window = window_capture.pick_main_frame(
                    top_windows, win_processes.pids_by_name("X2.EXE"))
                if window is None:
                    return {
                        "success": False,
                        "error": f"No Altium windows found for {view_type} view"
                    }
                hwnd = window["handle"]
                
                # Bring Altium to the front and let it paint. Altium only
                # renders a schematic view once it has actually been shown on
                # screen, so a capture taken while it sits behind another
                # window comes back with a blank canvas. Letters typed while
                # it is in front go to its menus (W then H tiles the
                # documents), so whoever was in front gets the foreground back.
                activated = False
                altium_pid = win32process.GetWindowThreadProcessId(hwnd)[1]
                previous_pid = win32process.GetWindowThreadProcessId(previous_window)[1] if previous_window else 0

                def altium_is_foreground():
                    # Altium owns several top-level windows; any of them
                    # being foreground means Altium is in front.
                    fg = win32gui.GetForegroundWindow()
                    return bool(fg) and win32process.GetWindowThreadProcessId(fg)[1] == altium_pid

                try:
                    foreground_guard.altium_wanted()
                    _bring_to_front(hwnd)
                    deadline = time.time() + 1.5
                    while time.time() < deadline:
                        time.sleep(0.1)
                        if altium_is_foreground():
                            activated = True
                            break
                except Exception as e:
                    logger.warning(f"Could not bring window to foreground: {e}")
                if not activated:
                    logger.warning("Altium is not the foreground window; the capture may show an unpainted view")
                # A freshly switched-to document needs a moment to render.
                time.sleep(1.0)

                # Measure AFTER activation: restoring or switching can change
                # the frame's size.
                # The copy is of the window's own surface, whose size is the
                # window rectangle in the window's DPI context; it is then cut
                # to the drawn frame (window_capture.py)
                physical = tuple(win32gui.GetWindowRect(hwnd))
                surface = _window_surface_rect(hwnd) or physical
                crop = window_capture.visible_crop(surface, physical, _window_frame(hwnd))
                width = surface[2] - surface[0]
                height = surface[3] - surface[1]
                if width < 200 or height < 150:
                    return {"success": False, "error": f"Altium window is too small to capture ({width}x{height}); is it minimized?"}

                # The copy shows what is on screen: refuse it when a window
                # of another program lies over Altium's frame, before and
                # after the copy (as for target=, see screenshot_target.covering)
                frame = _window_frame(hwnd) or physical

                def covering_refusal():
                    cover = screenshot_target.covering(frame, _windows_above(hwnd, altium_pid))
                    return _covered_refusal(cover) if cover else None

                # Take screenshot using GDI functions instead of ImageGrab
                try:
                    try:
                        refusal = covering_refusal()
                        if refusal:
                            return refusal
                        img = _grab_window_image(hwnd, width, height).crop(crop)
                        width, height = img.size
                        refusal = covering_refusal()
                        if refusal:
                            return refusal
                        # The window copied must show the document Altium
                        # names, or the picture is of another one (A90)
                        children = _visible_children(hwnd)
                        refusal = screenshot_target.view_type_refusal(children, focused_document)
                        if refusal:
                            # Bringing the main window up focused its
                            # document: put back below (A129)
                            views = screenshot_target.document_views(children)
                            return {"success": False, "error": refusal, "restore_focus": True,
                                    "main_document": screenshot_target.view_document(views[0].text) if views else None}
                    finally:
                        # Not when the user has already moved on by themselves
                        if previous_pid not in (0, altium_pid) and altium_is_foreground():
                            _bring_to_front(previous_window)

                    # Encode once: the same PNG bytes are returned and, when
                    # asked for, kept as a debug copy
                    buffer = io.BytesIO()
                    img.save(buffer, format='PNG')
                    png_bytes = buffer.getvalue()
                    debug_filename = _save_debug_screenshot(view_type, png_bytes)

                    return {
                        "success": True,
                        "width": width,
                        "height": height,
                        "window_title": window["title"],
                        "window_class": window["class_name"],
                        "view_type": view_type,
                        "foreground_confirmed": activated,
                        "image_format": "PNG",
                        "debug_file": debug_filename,
                        "image_data": png_bytes
                    }

                except Exception as e:
                    import traceback
                    trace = traceback.format_exc()
                    logger.error(f"GDI screenshot error: {e}\n{trace}")
                    return {
                        "success": False,
                        "error": f"GDI screenshot failed: {str(e)}",
                        "traceback": trace
                    }

            except Exception as e:
                import traceback
                return {
                    "success": False,
                    "error": f"Screenshot thread error: {str(e)}",
                    "traceback": traceback.format_exc()
                }

        # A capture that hangs (Altium never painting, a stuck window call)
        # gives up after 10 s; the worker thread then finishes on its own
        try:
            result = await asyncio.wait_for(asyncio.to_thread(capture_in_physical_pixels), timeout=10)
        except asyncio.TimeoutError:
            logger.error("Screenshot thread timed out")
            return json.dumps({"success": False, "error": "Screenshot operation timed out"})

        if not result.get("success", False):
            error_msg = result.get("error", "Unknown error")
            focused_path = focus_info.get("focused_path") or ""
            if result.get("restore_focus") and focused_path:
                # Altium's focus goes back on the document it had before the
                # capture brought the main window up, or the refusal says
                # where it is (A129)
                back = await altium_bridge.execute_command(
                    "focus_document", {"path": focused_path, "close_path": "", "open_if_closed": "false"})
                now = back.get("result", {}) if back.get("success", False) else {}
                now = (now.get("focused_document") or "") if isinstance(now, dict) else ""
                if not back.get("success", False):
                    error_msg = screenshot_target.focus_not_restored(
                        error_msg, focused_path, result.get("main_document"), back.get("error", "unknown error"))
                elif now.lower() != focused_path.lower():
                    error_msg = screenshot_target.focus_not_restored(error_msg, focused_path, now)
                # That command brought Altium up again
                await asyncio.to_thread(_return_foreground, previous_window)
            logger.error(f"Screenshot error: {error_msg}")
            return json.dumps({"success": False, "error": error_msg})

        logger.info(f"Screenshot taken successfully, size: {result['width']}x{result['height']}")

        # Return the PNG as a proper MCP image content block instead of inline
        # base64 text: raw base64 in the text result exceeds client token
        # limits (a full-window capture is ~300 KB), while image blocks are
        # rendered natively by clients
        png_bytes = result.pop("image_data")
        zoom_info = response.get("result", {})
        if isinstance(zoom_info, dict) and "zoomed_component_count" in zoom_info:
            result["zoomed_component_count"] = zoom_info["zoomed_component_count"]
        # What was actually captured, as opposed to what was requested
        result["captured_kind"] = focused_kind or None
        result["captured_document"] = focused_document or None
        if warnings:
            result["warnings"] = warnings
        return [
            json.dumps(result),
            MCPImage(data=png_bytes, format="png"),
        ]

    except Exception as e:
        logger.error(f"Error in screenshot function: {str(e)}")
        return json.dumps({"success": False, "error": f"Failed to take screenshot: {str(e)}"})
    
@_tool()
async def layout_duplicator(ctx: Context) -> str:
    """
    First step of layout duplication. Selects source components and returns data to match with destination components.
    
    Returns:
        str: JSON object with source and destination component data for matching
    """
    logger.info("Starting layout duplication - selection phase")
    
    # Execute the command in Altium to get component data
    response = await altium_bridge.execute_command(
        "layout_duplicator", 
        {}
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error in layout duplication selection: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to start layout duplication: {error_msg}"})
    
    # Get the component data
    components_data = response.get("result", {})
    
    if not components_data:
        logger.info("No component data found")
        return json.dumps({"success": False, "error": "No component data returned from Altium"})
    
    # Parse the result to check if no source components were selected
    try:
        if isinstance(components_data, str):
            result_json = json.loads(components_data)
            if not result_json.get("success", True):
                logger.info(f"Source component selection issue: {result_json.get('message', 'Unknown issue')}")
                return json.dumps(result_json)
    except Exception as e:
        logger.error(f"Error parsing layout duplicator result: {e}")
    
    logger.info(f"Retrieved layout duplicator component data")
    return json.dumps(components_data, indent=2)

@_tool()
async def layout_duplicator_apply(ctx: Context, source_designators: list, destination_designators: list) -> str:
    """
    Second step of layout duplication. Applies the layout of source components to destination components.
    
    Args:
        source_designators (list): List of source component designators (e.g., ["R1", "C5", "U3"])
        destination_designators (list): List of destination component designators (e.g., ["R10", "C15", "U7"])
    
    Returns:
        str: JSON object with the result of the layout duplication
    """
    logger.info(f"Applying layout duplication from {source_designators} to {destination_designators}")
    
    # Execute the command in Altium to apply layout duplication
    response = await altium_bridge.execute_command(
        "layout_duplicator_apply",
        {
            "source_designators": source_designators,
            "destination_designators": destination_designators
        }
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error applying layout duplication: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to apply layout duplication: {error_msg}"})
    
    # Get the result data
    result = response.get("result", {})
    
    logger.info(f"Layout duplication applied successfully")
    return json.dumps(result, indent=2)
    
@_tool(read_only=True)
async def get_pcb_rules(ctx: Context) -> str:
    """
    Get all design rules from the current Altium PCB
    
    Returns:
        str: JSON array of PCB design rules: name, enabled, priority (1 is
             the highest within a rule kind), rule_kind, filter1 and, for a
             binary rule (one between two objects, such as Clearance),
             filter2: the scope expressions; and constraint, Altium's
             descriptor of the rule without its scope, e.g. "Clearance
             Constraint (Gap=10mil)".
    """
    logger.info("Getting PCB design rules")
    
    # Execute the command in Altium to get rule data
    response = await altium_bridge.execute_command(
        "get_pcb_rules",
        {}  # No parameters needed
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting PCB rules: {error_msg}")
        return json.dumps({"error": f"Failed to get PCB rules: {error_msg}"})
    
    # Get the rules data
    rules_data = response.get("result", [])
    
    if not rules_data:
        logger.info("No PCB rules found")
        return json.dumps({"message": "No PCB rules found in the current document"})
    
    logger.info(f"Retrieved PCB rules data")
    import pcb_rules
    if isinstance(rules_data, list):
        rules_data = [pcb_rules.compact_rule(r) if isinstance(r, dict) else r for r in rules_data]
    return json.dumps(rules_data, indent=2)

@_tool()
async def run_drc(ctx: Context, board_path: str = "", max_violations: int = None, rules: list = None,
                  nets: list = None, area: list = None, keep_report: bool = False) -> str:
    """
    Run the design rule check (DRC) on a PCB and list the violations.

    Runs Altium's own batch DRC with the board's rules and the options last
    set in its Design Rule Checker dialog. The dialog is answered from
    outside Altium: it may flash on screen. Altium writes its usual report
    (Design Rule Check - <board>.drc and .html) beside the board or in the
    project's output folder, and may open it. Once read, the report is
    deleted, with the output folder when the check made it, so the folder
    is left as the call found it ("report": {"deleted": true}); an earlier
    report there is put back as it was ("restored": true). keep_report=true
    keeps it, and "report"'s "path" names it.
    The violations stay on the board, marked as Altium marks them. A board
    with no unsaved change is left unmodified ("board_modified": false), so
    its markers are not saved unless the board is saved for another change.
    So is its project file ("project", "project_modified", given for a
    board in a project): the check adds its report to the project's
    generated documents, which is saved only with another change.
    When copper under a polygon pour changed since it was poured, Altium
    asks first whether to repour; the tool answers Run DRC, so the board is
    checked as it is and its pours are not changed, and the result gives
    "repour_prompt": true with a "repour_note" (a pour may be out of date:
    repour_polygons, then run_drc again).
    "scope_warning" says at least one rule scope did not compile, with
    Altium's words: such a rule counts as unchecked.

    A cancelled check leaves no violations, exactly like a clean board, so
    "ran" says whether the check really ran: the Run button was pressed and
    the dialog closed. "report" (when Altium wrote one in this call) gives
    the per-rule counts and confirms it independently; it is left out when
    the check did not run. When Altium stopped at its violation limit, a
    null count, "rules_not_reached" and "rules_not_in_report" are unknown,
    not clean. "rules_unknown" match no board rule; "rules_not_checked"
    are disabled or not checked by this DRC. With "rules" it lists
    only those (by kind; "rules_omitted" counts others), its totals the
    whole check's.

    Args:
        board_path (str): Full path of the .PcbDoc to check. It is opened if
            needed and brought to the front. Empty: the focused board, or
            the one the PCB tools last used.
        rules (list): Only violations of these rules: each is a rule's own
            name or a rule kind ("Clearance", "Width", "Short-Circuit",
            "Un-Routed Net", "Hole To Hole Clearance", ...), whole, in any
            case and with or without spaces. "Clearance" is the electrical
            clearance rules only, not hole-to-hole or silk clearances. The
            whole check still runs: Altium checks every enabled rule.
        nets (list): Only violations with an object on one of these nets.
        area (list): Only violations located in [x1, y1, x2, y2] (mils from
            the board origin), by their own or an object's position.
            With a filter, matching_count counts the matching violations;
            listed_by_rule those listed.
        max_violations (int): How many to list. Not given: 200 with a
            filter; without, a rule's three furthest past its limit. A cut
            list has found_by_rule. violation_count counts every one
            found; "complete": false says Altium stopped at its limit
            (500 unless the board sets another); there may be more.
        keep_report (bool): Keep the report Altium wrote (default False:
            it is deleted once read).

    Returns:
        str: JSON with ran, violation_count, the violations (rule,
             description, x_mils/y_mils relative to the board origin, and
             the primitives involved with their net and layer), and the
             report's per-rule counts.
    """
    import drc

    # The filters are checked before the check runs, which takes a while.
    # A lone name counts as a list of one, not as letters.
    rules = [rules] if isinstance(rules, str) else rules
    nets = [nets] if isinstance(nets, str) else nets
    for label, names in (("rules", rules), ("nets", nets)):
        if names is not None and (not isinstance(names, (list, tuple))
                                  or not all(isinstance(n, str) for n in names)):
            return json.dumps({"success": False, "error": f"{label} is a list of names"})
    rules = [r for r in rules or () if r.strip()]
    nets = [n for n in nets or () if n.strip()]
    if area is not None and (not isinstance(area, (list, tuple)) or len(area) != 4 or not all(
            isinstance(v, (int, float)) and not isinstance(v, bool) for v in area)):
        return json.dumps({"success": False, "error": "area is [x1, y1, x2, y2] in mils from the board origin"})

    board_path = long_path(board_path)
    logger.info(f"Running DRC on {board_path or 'the focused board'}")
    check = drc.Check(board_path, None if max_violations is None else int(max_violations),
                      rules, nets, area, keep_report)

    # What the board's folder holds where the report goes, taken once the
    # dialog is up (the board brought to the front and named in
    # LAST_BOARD_FILE) and before the check writes anything
    def take_snapshot():
        lines = read_altium_text(LAST_BOARD_FILE).strip().splitlines()
        if lines:
            check.snap = drc.snapshot_reports(lines[0].strip())

    async def finish(reply: dict, answered: list) -> dict:
        for m, caption in answered:
            check.answered(m.cls, m.title, m.buttons, m.text, caption)
        return await _drc_result(check, reply, resumed=True)

    driver = asyncio.create_task(drc.drive_dialog(check.outcome, PROGRESS_FILE, before_press=take_snapshot))
    try:
        # Its repour message is the driver's to answer, and the query
        # compiler's box the watcher's
        response = await altium_bridge.execute_command(
            "run_drc", handled=lambda m: (drc.is_repour_prompt(m.cls, m.title, m.buttons)
                                          or check.boxes.handles(m.cls, m.text)),
            watcher=lambda abort: check.boxes.answer(), finish=finish,
            params={"board_path": board_path,
                        "max_violations": check.fetch})
    finally:
        driver.cancel()
        try:
            await driver
        except asyncio.CancelledError:
            pass
    if check.snap is None and board_path and not check.outcome.seen:
        # Left waiting on a message before the dialog came: nothing is
        # written yet, and the check may still run once it is answered
        check.snap = drc.snapshot_reports(board_path)
    return json.dumps(await _drc_result(check, response), indent=2)


async def _drc_result(check, response: dict, resumed: bool = False) -> dict:
    """run_drc's result from the bridge's reply (check: drc.Check): whether
    the check ran, the filters, and Altium's report read and removed.

    resumed: the reply came after the call had ended on a message, which
    answer_altium_message answered (A139). Nobody watched the dialog then,
    and the answer may have cancelled the check, so only a report of this
    check shows that it ran."""
    import drc

    outcome, rules = check.outcome, check.rules
    if not response.get("success", False):
        # A command that failed may have left the dialog open: only a close
        # seen counts
        return {"success": False, "ran": outcome.pressed and not resumed,
                "error": f"DRC failed: {response.get('error', 'unknown error')}", **check.boxes.warning()}
    result = response.get("result", {})
    if isinstance(result, str):
        try:
            result = json.loads(result, strict=False)
        except ValueError:
            return {"success": False, "error": f"unexpected reply: {result[:200]}"}

    checked_board = result.get("board", check.board_path)
    report = drc.find_report(checked_board, check.started, check.snap)
    ran = report is not None if resumed else outcome.ran_after_reply()
    out = {"success": True, "ran": ran}
    if not ran and resumed:
        out["success"] = False
        out["error"] = ("The check is not known to have run: Altium wrote no report of it after the message "
                        "it waited on was answered (the answer may have cancelled it, or the report is "
                        "turned off in the Design Rule Checker dialog). violation_count is what is on the "
                        "board now, not a result. Run run_drc again.")
    elif not ran:
        out["success"] = False
        out["error"] = ("The check did not run: " +
                        ("Altium's repour message would not take Run DRC and was cancelled. "
                         if outcome.repour_cancelled else
                         "the Design Rule Checker dialog could not be started and was closed. "
                         if outcome.seen else "the Design Rule Checker dialog never appeared. ") +
                        "violation_count is what was already on the board, not a result.")
        if outcome.notes:
            out["notes"] = outcome.notes
    if ran and report is None:
        out["report_note"] = ("Altium wrote no report of this check (turned off in its dialog, or an earlier "
                              "one it could not overwrite), so there are no per-rule counts.")
    if outcome.repour_prompt:
        out["repour_prompt"] = True
        if ran:
            out["repour_note"] = (
                "Altium said the polygon pours need repouring (copper under them changed since "
                "they were poured) and Run DRC was pressed: the board was checked with its pours "
                "as they are, not repoured, so a pour may be out of date. repour_polygons, then "
                "run_drc again, checks the board as it will be made.")
    out.update(check.boxes.warning())
    out.update({k: v for k, v in result.items() if k not in ("success", "board_rules")})
    # A check that did not run wrote no report: one found is another run's,
    # and its counts would read as a result
    parsed = None
    if report is not None and ran:
        try:
            parsed = drc.parse_report(read_altium_text(report))
        except OSError:
            pass
    # By how much each violation fails, as numbers; then the filters
    for v in out.get("violations", []):
        v.update(drc.measurement(v.get("description", "")))
    fetched_violations = out.get("violations", [])
    candidates = fetched_violations     # those the list is cut from
    if check.filtered:
        fetched = out.get("violations", [])
        picked = candidates = [v for v in fetched if drc.matches(v, rules, check.nets, check.area)]
        out["matching_count"] = len(picked)
        most = drc.LIST_FILTERED if check.max_violations is None else check.max_violations
        out["violations"] = picked[:max(0, most)]
        if out.get("violation_count", 0) > len(fetched):
            out["filter_note"] = (f"The filters looked at the first {len(fetched)} of "
                                  f"{out['violation_count']} violations; matching_count may be low.")
    board_rules = result.get("board_rules")
    unknown = drc.no_such_rule(rules, board_rules, parsed or {}, fetched_violations)
    if unknown:
        out["rules_unknown"] = unknown
        out["rules_unknown_note"] = (
            "The board has no rule of this name or kind, so this is not a clean result"
            + (" of theirs: matching_count is the other names' only" if len(unknown) < len(rules) else "")
            + ". get_pcb_rules lists the board's rules.")
        if len(unknown) == len(rules):
            out["matching_count"] = None
    known_names = [r for r in rules if r not in unknown]
    disabled = drc.all_disabled(known_names, board_rules)
    unchecked = drc.not_checked(parsed, known_names, board_rules)
    if disabled or unchecked:
        out["rules_not_checked"] = [r for r in known_names if r in disabled or r in unchecked]
        notes = []
        if disabled:
            notes.append(f"The board's rules of {', '.join(disabled)} are all disabled, so none was checked: "
                         "the result is unknown, not clean.")
        if unchecked:
            notes.append(
                f"The enabled rules of {', '.join(unchecked)} have no line in the report of this finished "
                "check: this DRC did not check them, so their result is unknown, not clean. Which kinds it "
                "checks is set in Altium's Design Rule Checker dialog; some kinds it cannot check.")
        out["rules_not_checked_note"] = " ".join(notes)
        if all(r in unknown or r in out["rules_not_checked"] for r in rules) and not out.get("matching_count"):
            out["matching_count"] = None
    if check.cut:
        worst = drc.worst_by_rule(fetched_violations)
        if len(worst) < len(fetched_violations):   # else the list stays as Altium gave it
            out["violations"] = worst
    elif not check.filtered and check.max_violations is not None:
        out["violations"] = fetched_violations[:max(0, check.max_violations)]
    listed = out.get("violations", [])
    out["listed_by_rule"] = drc.count_by_rule(listed)
    # Whenever violations are left out, each rule's count, so none goes unnamed
    unseen = out.get("violation_count", 0) > len(fetched_violations)
    if len(listed) < len(candidates) or (unseen and not check.filtered):
        out["found_by_rule"] = drc.count_by_rule(candidates)
        if check.cut:
            note = (f"Not all are listed: at most {drc.LIST_PER_RULE} of a rule, those furthest past its limit; "
                    "found_by_rule counts each rule's. rules=[<its name>] lists a rule's violations, up to "
                    f"max_violations ({drc.LIST_FILTERED} if not given).")
        else:
            note = (f"The list is cut: {len(listed)} of {len(candidates)}{' matching' if check.filtered else ''} "
                    "violations are listed; found_by_rule counts each rule's.")
        if unseen:
            note += (f" Only the first {len(fetched_violations)} of {out['violation_count']} were looked at "
                     "and counted by rule, so a rule may have more.")
        if parsed is not None and parsed["stopped"]:
            note += " Altium stopped at its limit: a count is of what it found, not a rule's total."
        out["list_note"] = note
    if parsed is not None:
        out["report"] = {"path": str(report),
                         **drc.unknown_counts(drc.narrow_report(parsed, rules, fetched_violations,
                                                              board_rules))}
        missed = drc.not_reached(parsed, [r for r in known_names if r not in disabled], fetched_violations)
        if missed:
            out["rules_not_reached"] = missed
            out["rules_not_reached_note"] = (
                "Altium stopped at its violation limit and shows no violation of these rules, "
                "which it may never have checked: their result is unknown, not clean. Check them "
                "again with the rule that fills the limit fixed or turned off.")
            if not out.get("matching_count"):
                out["matching_count"] = None
        if parsed["stopped"] and not rules and board_rules:
            missing, known = drc.not_in_report(parsed, board_rules, drc.batch_kinds(checked_board))
            if missing:
                named = known and len(missing) <= drc.NAME_NOT_IN_REPORT
                out["rules_not_in_report"] = missing if named else len(missing)
                out["rules_not_in_report_note"] = (
                    ("These" if named else "This many") + " enabled rules have no line in Altium's report, "
                    "stopped at its violation limit: their result is unknown, not clean."
                    + ("" if known else " Some may be of a kind this DRC does not check: which kinds it checks "
                                        "could not be read from the board's file."))
    # Either way the folder is left as the call found it (remove_report keeps
    # what was there before).
    # Altium writes the page even where it could not write the report (an
    # earlier one read-only): that page goes too (A157)
    written = report
    if written is None and check.snap is not None:
        page = drc.find_report(checked_board, check.started, check.snap, ".html")
        written = page and page.with_suffix(".drc")
    if written is not None and not check.keep_report:
        snap = check.snap
        if snap is not None and drc._key(snap.board) != drc._key(checked_board):
            snap = None   # another board's folder
        # Altium keeps the report's page open as a document, and holds the
        # file for a moment after the check: close the document, then delete
        # (A96)
        await _bridge_json("close_report_document", {"path": str(written.with_suffix(".html"))})
        removed = await asyncio.to_thread(drc.remove_report, written, snap, drc.DELETE_WAIT)
        if report is None and not removed["deleted"]:
            out["page_left"] = removed["delete_error"]
        if "report" in out:
            if removed["deleted"]:
                out["report"].pop("path")
            out["report"].update(removed)
    elif "report" in out:
        out["report"]["deleted"] = False
    if out.get("report", {}).get("stopped"):
        out["complete"] = False
        out["note"] = ("Altium stopped the check at its violation limit (set in its Design Rule "
                       "Checker dialog), so the board may have more violations than violation_count.")
    return out

@_tool(read_only=True)
async def get_pcb_layer_stackup(ctx: Context) -> str:
    """
    Get the detailed layer stackup information from the current Altium PCB including
    copper thickness, dielectric materials, constants, and heights

    "layers" lists the stack top to bottom: each copper layer and each dielectric
    (core, prepreg, solder mask) is an entry of its own, told apart by
    "material_type" ("Copper" or "Dielectric"). Overlay and paste layers are left
    out. A copper entry's "copper_type" is "Signal" or "Plane". "total_layers"
    counts the copper layers, "dielectric_layers" the dielectrics, and
    "total_thickness_mils" sums both; "thickness_without_soldermask_mils" leaves
    out the dielectrics outside the outer copper. A "substack_count" above 1 marks
    a rigid-flex board: the figures are its master stack's. set_pcb_layer_stackup
    takes "layers" in this form.

    Returns:
        str: JSON object with detailed layer stackup information
    """
    logger.info("Getting PCB layer stackup information")
    
    # Execute the command in Altium to get layer stackup data
    response = await altium_bridge.execute_command(
        "get_pcb_layer_stackup",
        {}  # No parameters needed
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting PCB layer stackup: {error_msg}")
        return json.dumps({"error": f"Failed to get PCB layer stackup: {error_msg}"})
    
    # Get the stackup data
    stackup_data = response.get("result", {})
    
    if not stackup_data:
        logger.info("No PCB layer stackup found")
        return json.dumps({"message": "No PCB layer stackup found in the current document"})
    
    logger.info(f"Retrieved PCB layer stackup data")
    return json.dumps(stackup_data, indent=2)

def _scope_matches(rule_type: str, scope1: str, scope2: str, counts: dict) -> Tuple[object, str]:
    """(scope_matches, warning or "") of a rule, from count_rule_scopes' counts
    (A113): "n of total" per scope, a dict of both for a two-scope kind; a
    scope other than All that matches no object or every one is warned of."""
    import pcb_rules

    total = counts.get("total", 0)
    scopes = [("scope1", scope1, counts.get("scope1", 0))]
    if rule_type in pcb_rules.BINARY_KINDS:
        scopes.append(("scope2", scope2, counts.get("scope2", 0)))
    found = {label: f"{n} of {total}" for label, _, n in scopes}
    warnings = []
    for label, scope, n in scopes:
        if scope.strip().lower() == "all":
            continue
        if n == 0:
            warnings.append(f"{label} {scope} matches no object on the board, so the rule applies to "
                            f"nothing (a name or class misspelt, or a form Altium does not match?).")
        elif n == total:
            warnings.append(f"{label} {scope} matches every object on the board, as All does.")
    return (found["scope1"] if len(found) == 1 else found), " ".join(warnings)


_SCOPE_REFUSED = re.compile(r"Altium could not (evaluate|read) the (?:expression|scope)")


async def _refused_scope(asked: list, error: str, query: dict) -> str:
    """count_rule_scopes' refusal, naming the scope Altium refused (scope1
    or scope2) and without the Line:n, Char:m of its message, a position in
    the server's own query text, not in the scope given (A126). Altium's
    dialog does not say which scope it was about: with two asked about, the
    one not All, else scope1 is counted alone. Other refusals (a name taken,
    a priority out of range) are returned as they are."""
    error = re.sub(r"^ERROR:\s*", "", error)
    found = _SCOPE_REFUSED.match(error)
    if not found:
        return error
    label, scope = asked[0]
    named = [a for a in asked if error.startswith(f"Altium could not evaluate the scope {a[1]}: ")]
    if named:
        label, scope = named[0]
    elif len(asked) == 2 and asked[0][1].strip().lower() == "all":
        label, scope = asked[1]
    elif len(asked) == 2 and asked[1][1].strip().lower() != "all":
        alone, alone_error = await _run_query("count_rule_scopes", {**query, "scope2": ""})
        if alone is not None:
            label, scope = asked[1]
        else:
            return await _refused_scope(asked[:1], alone_error, query)
    said = error[found.end():]
    if said.startswith(f" {scope}: "):
        said = said[len(scope) + 1:]
    said = re.sub(r"\s*at Line:\s*\d+,\s*Char:\s*\d+", "", said)
    return f"Altium could not {found.group(1)} {label} {scope}{said}"


async def _unit_in_scope(label: str, scope: str, board_path: str) -> str:
    """The refusal of a scope holding a size with a unit, which Altium cannot
    compile (") expected") and create_pcb_rule stores as given, never
    converted: what to write instead, in the unit the query engine reads on
    the board (A126). '' for a scope without one."""
    import pcb_query

    in_mm, in_mil, values = pcb_query.with_units(scope)
    if not values:
        return ""
    head = (f"{label} {scope} holds a size with a unit ({', '.join(values)}), which a rule scope "
            f"cannot take: a scope takes a bare number, which Altium reads in its query engine's unit for "
            f"the board. The scope is stored as given, not converted, so ")
    result, _ = await _run_query("query_objects", {"expr_mm": "IsVia", "expr_mil": "IsVia", "limit": 0,
                                                   "area": "", "board_path": board_path})
    unit = (result or {}).get("engine_unit")
    if unit in ("mm", "mil"):
        return head + f"write it in {unit} on this board: {in_mm if unit == 'mm' else in_mil}"
    return head + "write the number bare, in the unit query_objects gives as engine_unit on this board"


async def _create_rule(rule_type: str, name: str, values: dict, scope1: str, scope2: str, comment: str,
                       replace: bool, board_path: str, priority: int, count_scopes: bool = True) -> dict:
    """create_pcb_rule's work, its result as a dict: checked, sent, read back.
    The scopes are counted first (count_scopes), and one Altium cannot
    compile refuses the rule before it is added (A113); a name taken or a
    priority out of range is refused before the count."""
    import pcb_rules

    refused = "No rule was made: "
    encoded, error = pcb_rules.encode_values(rule_type, values)
    if error:
        return {"success": False, "error": refused + error}
    if not str(name).strip():
        return {"success": False, "error": refused + "name is empty"}
    if isinstance(priority, bool) or not isinstance(priority, int):
        return {"success": False, "error": refused + "priority is a whole number: 1 is the highest of its kind, "
                                                     "0 or none leaves the rule at 1"}
    if priority < 0:
        return {"success": False, "error": refused + f"priority {priority} is out of range: 1 (the highest) to "
                                                     f"one more than the kind's other rules, or 0 (or none) for 1"}
    scope1, scope2 = scope1 or "All", scope2 or "All"
    asked = [("scope1", scope1)] + ([("scope2", scope2)] if rule_type in pcb_rules.BINARY_KINDS else [])
    counts = None
    if count_scopes:
        # A size with a unit is a syntax error to Altium (A126)
        for label, scope in asked:
            error = await _unit_in_scope(label, scope, board_path)
            if error:
                return {"success": False, "error": refused + error}
        query = {"scope1": scope1, "scope2": scope2 if len(asked) == 2 else "", "rule_kind": rule_type,
                 "rule_name": name.strip(), "replace": "true" if replace else "false", "priority": priority,
                 "board_path": board_path}
        counts, error = await _run_query("count_rule_scopes", query)
        if counts is None:
            return {"success": False, "error": refused + await _refused_scope(asked, error, query)}
    logger.info(f"Creating {rule_type} rule {name}")
    response = await altium_bridge.execute_command("create_pcb_rule", {
        "rule_kind": rule_type, "rule_name": name.strip(), "scope1": scope1,
        "scope2": scope2, "comment": comment, "values": encoded,
        "replace": bool(replace), "priority": priority, "board_path": board_path})
    if not response.get("success", False):
        return {"success": False, "error": f"Failed to create the rule: {response.get('error', 'unknown error')}"}
    result = response.get("result", {})
    if isinstance(result, str):
        try:
            result = json.loads(result)
        except ValueError:
            return {"success": False, "error": f"Unexpected answer from Altium: {result[:300]}"}
    raw = result.pop("read_back", "")
    result["read_back"] = pcb_rules.decode_values(rule_type, raw)
    differences = pcb_rules.compare_values(rule_type, encoded, raw)
    if differences:
        result["success"] = False
        result["differences"] = differences
        result["error"] = "Altium stored other values than those sent: " + "; ".join(differences)
    if priority > 1 and result.get("priority") != priority:
        result["success"] = False
        result.setdefault("differences", []).append(f"priority: asked {priority}, Altium has {result.get('priority')}")
        result["error"] = "The rule is not at the priority asked: " + "; ".join(result["differences"])
    # A scope warning needs a scope other than All, the override one All only
    if counts is not None:
        result["scope_matches"], warning = _scope_matches(rule_type, scope1, scope2, counts)
        if warning:
            result["warning"] = warning
    others = result.get("other_rules_of_kind", 0)
    if (others and result.get("priority") == 1 and scope1.strip().lower() == "all"
            and (rule_type not in pcb_rules.BINARY_KINDS or scope2.strip().lower() == "all")):
        result["warning"] = (f"This rule applies to everything at priority 1, so it now overrides the "
                             f"{others} other {rule_type} rule(s) on the board. Narrow its scope, give it a "
                             f"lower priority, or move it down in Altium's rules editor if that is not intended.")
    return result


@_tool()
async def create_pcb_rule(ctx: Context, rule_type: str, name: str, values: dict,
                          scope1: str = "All", scope2: str = "All", comment: str = "",
                          replace: bool = False, board_path: str = "", priority: int = 0) -> str:
    """
    Add a design rule to a PCB.

    Values per rule_type, distances in mils:
      clearance              gap_mils (between scope1 and scope2)
      width                  min_mils, max_mils, preferred_mils (all signal layers)
      hole_size              min_mils, max_mils
      routing_via            min/max/preferred_diameter_mils,
                             min/max/preferred_hole_mils
      solder_mask_expansion  expansion_mils (negative shrinks the opening;
                             a via's radius or more tents it)
      paste_mask_expansion   expansion_mils
      polygon_connect        connect_style ("relief", "direct", "none"), and
                             optionally conductor_width_mils, air_gap_mils,
                             entries (2 or 4)
      differential_pair      min/max/preferred_gap_mils and
                             min/max/preferred_width_mils (all signal layers),
                             optionally max_uncoupled_length_mils; scope e.g.
                             "InDifferentialPairClass('All Differential Pairs')"
      length                 min_mils, max_mils (a net's routed length)
      matched_length         tolerance_mils
      routing_layers         layers: the signal layer names routing may use,
                             e.g. ["Top Layer"]; the board's others are not
      plane_connect          connect_style ("relief", "direct", "none"), and
                             optionally expansion_mils, conductor_width_mils,
                             air_gap_mils, entries (2 or 4)
      component_clearance    gap_mils (horizontal), optionally vertical_gap_mils
      silk_to_solder_mask    gap_mils (between scope1 and scope2)
      silk_to_silk           gap_mils
      hole_to_hole           gap_mils
      annular_ring           min_mils
      solder_mask_sliver     gap_mils

    Scopes are Altium query expressions, e.g. "All", "InNet('GND')",
    "InNetClass('Power')", "IsVia", "HasFootprint('0402')". A one-scope
    rule (width, hole size, via, mask, length, ...) uses scope1 only; the
    two-scope kinds are clearance, component_clearance, the silkscreen
    clearances, hole_to_hole and solder_mask_sliver. A scope Altium cannot
    compile is refused; scope_matches counts the objects each matches, with
    a warning at none or all.

    PRIORITY: 1 is the highest of its kind, and the dominant rule where
    several apply. Without priority (or 0) the rule becomes priority 1 and
    the others move down, so it wins wherever its scope applies. Give it a
    narrow scope or a lower priority (up to one more than the kind's other
    rules; a number past that is refused); the rules above it keep their
    order. get_pcb_rules lists all rules with their priorities.

    The rule's values are read back from Altium ("read_back", in the keys
    given); a value Altium stored differently is listed in "differences"
    and the call reports success false.

    Args:
        rule_type (str): One of the kinds above.
        name (str): Rule name, unique on the board.
        values (dict): The values for that kind, e.g. {"gap_mils": 8}.
        scope1 (str): First (or only) object scope.
        scope2 (str): Second scope, for two-object rules such as clearance.
        comment (str): Optional rule comment.
        replace (bool): Replace an existing rule of the same name instead
            of refusing.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.
        priority (int): The rule's priority among its kind, 1 the highest;
            0 for 1.

    Returns:
        str: JSON with the rule's name, descriptor (what Altium stored),
             scopes, priority, read_back, comment and whether it replaced an
             existing rule.
    """
    result = await _create_rule(rule_type, name, values, scope1, scope2, comment, replace,
                                long_path(board_path), priority)
    return json.dumps(result, indent=2)

# Changes the design: a timeout leaves its outcome unknown, so no blind retry
MUTATING_COMMANDS.add("create_pcb_rule")


@_tool()
async def create_pcb_rules_preset(ctx: Context, preset: str, board_path: str = "", dry_run: bool = False,
                                  replace: bool = False, width_preferred_mils: float = None,
                                  width_max_mils: float = None) -> str:
    """
    Set a fabricator's minimums on a PCB at once, as design rules.

    A preset is a data file in server/data/fab_presets that names the
    fabricator's capabilities page it was read from and the date it was
    read; each rule's figures are that page's, quoted with the row they
    come from. Presets: "jlcpcb_2layer_1oz" and "jlcpcb_multilayer_1oz"
    (JLCPCB, 1 oz copper, standard drills, green or other non-black mask).
    An unknown preset name lists those there are. Read the page again
    before relying on a preset: a fabricator changes its figures.

    Each rule is named after the preset (e.g. JLCPCB_2L_1oz_Clearance), its
    comment names the page, the date and the row, and it goes in directly
    above the board's rule of its kind that it takes over (one scoped to
    everything, or one of the same scope), so a narrower rule the board has
    still wins where it applies. Its priority is in the result.

    The page gives a width rule's minimum only: the width rule is made when
    width_preferred_mils and width_max_mils are given (the router's width
    and the largest allowed, your design's choice), and listed in "skipped"
    otherwise. What the page gives that no rule here sets is in "not_set",
    with why.

    Nothing is changed when a preset rule's name is already on the board
    (unless replace) or a value is refused. dry_run gives the rules, their
    values and priorities, and changes nothing.

    Args:
        preset (str): The preset's name.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.
        dry_run (bool): Plan only.
        replace (bool): Replace a rule of a preset rule's name.
        width_preferred_mils (float): The width rule's preferred width.
        width_max_mils (float): The width rule's largest width.

    Returns:
        str: JSON with the preset, its source page and date read, "rules"
             (name, rule_type, scopes, values in mils, priority, the page's
             row and text, and when made: descriptor and read_back),
             "skipped" and "not_set".
    """
    import pcb_rules

    board_path = long_path(board_path)
    presets = pcb_rules.load_presets()
    build = presets.get(preset)
    if build is None:
        return json.dumps({"success": False, "error": f"unknown preset '{preset}'; one of: "
                           f"{', '.join(presets) or '(none: server/data/fab_presets is empty)'}"})
    out = {"success": True, "preset": preset, "fabricator": build["fabricator"], "source": build["source"],
           "read": build["read"], "description": build.get("description", ""), "dry_run": bool(dry_run),
           "rules": [], "skipped": [], "not_set": build.get("not_set", [])}

    plan = []
    for rule in build["rules"]:
        values = pcb_rules.preset_rule_values(rule)
        if rule["rule_type"] == "width":
            if width_preferred_mils is None or width_max_mils is None:
                out["skipped"].append({"name": rule["name"], "rule_type": "width",
                                       "why": "the page gives the minimum width only: pass width_preferred_mils "
                                              "and width_max_mils to make it"})
                continue
            values.update(preferred_mils=width_preferred_mils, max_mils=width_max_mils)
        encoded, error = pcb_rules.encode_values(rule["rule_type"], values)
        if error:
            return json.dumps({"success": False, "error": f"{rule['name']}: {error}"})
        comment = (f"{build['fabricator']} {build['source']} read {build['read']}: "
                   f"{rule['page_row']}: {rule['page_text']}")
        if rule.get("derived"):
            comment += f" (derived: {rule['derived']})"
        plan.append({"name": rule["name"], "rule_type": rule["rule_type"], "scope1": rule.get("scope1", "All"),
                     "scope2": rule.get("scope2", "All"),
                     "values": {k: round(v, 4) for k, v in values.items()},
                     "page_row": rule["page_row"], "page_text": rule["page_text"],
                     "derived": rule.get("derived", ""), "comment": comment, "_values": values})

    # The board's rules: names taken, and where each new rule goes
    response = await altium_bridge.execute_command("get_pcb_rules", {"board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False, "error": f"Failed to read the board's rules: "
                                                      f"{response.get('error', 'unknown error')}"})
    existing = response.get("result", [])
    if not isinstance(existing, list):
        existing = []
    taken = sorted(r.get("name", "") for r in existing
                   if str(r.get("name", "")).lower() in {p["name"].lower() for p in plan})
    if taken and not replace:
        return json.dumps({"success": False, "error": f"The board already has rules of this preset's names: "
                           f"{', '.join(taken)}. Pass replace=true to replace them"})
    for entry, priority in zip(plan, pcb_rules.plan_priorities(existing, plan, replace)):
        entry["priority"] = priority

    for entry in plan:
        values = entry.pop("_values")
        if dry_run:
            out["rules"].append(entry)
            continue
        made = await _create_rule(entry["rule_type"], entry["name"], values, entry["scope1"], entry["scope2"],
                                  entry["comment"], replace, board_path, entry["priority"], count_scopes=False)
        entry.update({k: made[k] for k in ("descriptor", "read_back", "differences", "error") if k in made})
        if made.get("priority") is not None:
            entry["priority"] = made["priority"]
        out["rules"].append(entry)
        if not made.get("success"):
            out["success"] = False
            out["error"] = (f"{entry['name']} failed: {made.get('error', 'unknown error')}; the rules before it "
                            f"in 'rules' were made")
            break
    return json.dumps(out, indent=2)



def _stack_records(text) -> dict:
    """The records of a set_layer_stack reply, by kind: {"U": [[fields], ...], ...}."""
    out = {}
    for line in str(text).splitlines():
        line = line.strip()
        if len(line) > 1 and line[1] == "|":
            out.setdefault(line[0], []).append(line[2:].split("|"))
    return out


@_tool()
async def set_pcb_layer_stackup(ctx: Context, layers: list = None, preset: str = "", dry_run: bool = False,
                                board_path: str = "") -> str:
    """
    Set a PCB's layer stack: copper layers added or removed, and each layer's
    copper weight, dielectric type, material, thickness and constant. The board
    is changed, not saved.

    layers is the stack top to bottom in the form get_pcb_layer_stackup gives
    ("layers" of its result, which can be passed back as it is, edited):
      copper      {"material_type": "Copper", "layer_name", "layer_id",
                   "copper_type": "Signal" or "Plane", "copper_thickness_mils"}
      dielectric  {"material_type": "Dielectric", "layer_name",
                   "dielectric_type": "Core", "PrePreg", "Dielectric" or
                   "Surface Material", "dielectric_material",
                   "dielectric_height_mils", "dielectric_constant"}
    Lengths in mils (or the read's *_um keys in micrometres); a key left out is
    left as the board has it (a new layer: Altium's default); layer_order is
    ignored, the list's order is the stack. The shape: the dielectrics above
    the top copper (the solder mask), then copper and ONE dielectric in turn,
    ending on copper, then the dielectrics below. The surface dielectrics are
    not added or removed: give as many as the board has, or none.

    Copper layers: the first and last are always Altium's Top Layer and Bottom
    Layer (signal). An inner entry whose layer_id is on the board keeps that
    layer; one without a layer_id takes the board's next inner layer of its
    kind, in order; the others become new layers, routable signal layers, or
    planes where copper_type (or a layer_id "Internal Plane N") says so. The
    board's inner layers no entry keeps are removed, with the dielectric
    beside them. Existing layers are not reordered.

    REFUSED, nothing changed: a layer to remove that holds objects (tracks,
    pads, pours, text, ...) or, a plane, a net, since they would stay on a
    layer that is no longer in the stack; the result lists them under
    "layers_in_use" with their object count. Move or delete those objects
    first, or keep the layer.

    preset instead of layers (generic builds, approximate, not a fabricator's
    figures; 1.6 mm of copper and dielectric, plus Altium's 0.4 mil masks):
      2_layer_1.6mm       1 oz (35 um) copper, 1.53 mm FR-4 core, Dk 4.6
      4_layer_1.6mm_7628  1 oz outer, 0.5 oz (17.5 um) inner signal layers,
                          0.2 mm 7628 prepreg (Dk 4.4) under each outer layer,
                          1.095 mm FR-4 core (Dk 4.6)
    For impedance work use the fabricator's own stack.

    Args:
        layers (list): The stack, as above.
        preset (str): A preset's name, instead of layers.
        dry_run (bool): Check and report what would change (layers to add and
            remove, layers in use), changing nothing.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with board, requested (the stack asked for), added and
             removed (copper layers), changed (values written), already_set
             (values a dry run lists that were already so), board_modified,
             differences and stack: "as requested" (with total_thickness_mils)
             when Altium's read back is as asked, else that read, success
             false. With dry_run: would_add, would_remove, would_change.
    """
    import layer_stack

    board_path = long_path(board_path)
    if (layers is None) == (not preset):
        return json.dumps({"success": False, "error": "give layers or preset, one of the two"})
    if preset:
        layers, error = layer_stack.preset(preset)
        if error:
            return json.dumps({"success": False, "error": error})
    wanted, error = layer_stack.parse_layers(layers)
    if not error:
        error = layer_stack.split(wanted)[4]
    if error:
        return json.dumps({"success": False, "error": error})

    async def read_stack():
        response = await altium_bridge.execute_command("get_pcb_layer_stackup", {"board_path": board_path})
        result = response.get("result") if response.get("success", False) else None
        if not isinstance(result, dict) or "layers" not in result:
            return None, response.get("error") or (result or {}).get("error") or "no layer stack read"
        return result, None

    before, error = await read_stack()
    if error:
        return json.dumps({"success": False, "error": f"Could not read the board's stack: {error}"})
    board = [{k: v for k, v in l.items() if k in ("material_type", "layer_name", "layer_id", "copper_type")}
             for l in before["layers"]]
    the_plan, error = layer_stack.plan(wanted, board)
    if error:
        return json.dumps({"success": False, "error": error})

    logger.info(f"Setting the layer stack ({len(the_plan['add'])} added, {len(the_plan['remove'])} removed"
                f"{', dry run' if dry_run else ''})")
    response = await altium_bridge.execute_command("set_layer_stack", {
        "stack_spec": layer_stack.encode(the_plan), "dry_run": bool(dry_run), "board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False, "error": f"Failed to set the stack: {response.get('error', 'unknown error')}"})
    recs = _stack_records(response.get("result", ""))
    file_name = recs.get("F", [[before.get("board_name", "")]])[0][0]
    requested = [{k: v for k, v in e.items() if k not in ("keep", "new") and not (e.get("new") and k == "layer_id")}
                 for e in the_plan["final"]]
    removed = [{"layer_id": r["layer_id"], "layer_name": r.get("layer_name")} for r in the_plan["remove"]]

    if "U" in recs:
        in_use = [{"layer_id": f[0], "layer_name": f[1], "objects": int(f[2]), "net": f[3] or None}
                  for f in recs["U"]]
        what = ", ".join(f"{u['layer_name']} ({u['layer_id']}, {u['objects']} objects"
                         f"{', net ' + u['net'] if u['net'] else ''})" for u in in_use)
        return json.dumps({"success": False, "board": file_name, "layers_in_use": in_use,
                           "error": f"Nothing changed: the stack asked for removes layers that are in use: {what}. "
                                    f"Their objects would stay on a layer that is no longer in the stack; move or "
                                    f"delete them first, or keep the layer (give its layer_id)."}, indent=2)
    if "X" in recs and not ("S" in recs or "K" in recs):
        return json.dumps({"success": False, "board": file_name,
                           "error": "Nothing changed: " + "; ".join(f[0] for f in recs["X"])}, indent=2)
    if dry_run:
        return json.dumps({
            "success": True, "dry_run": True, "board": file_name,
            "would_add": layer_stack.added_layers(the_plan, before["layers"]),
            "would_remove": removed,
            "would_change": layer_stack.value_changes(the_plan, before["layers"]),
            "requested": requested}, indent=2)

    after, error = await read_stack()
    result = {"success": True, "board": file_name, "requested": requested, "removed": removed,
              "changed": int(recs.get("K", [["0"]])[0][0]), "board_modified": recs.get("M", [["0"]])[0][0] == "1"}
    if "X" in recs:
        result["success"] = False
        result["error"] = "The stack was changed only in part: " + "; ".join(f[0] for f in recs["X"])
    if error:
        result.update(success=False, error=f"The stack was set but could not be read back: {error}")
        return json.dumps(result, indent=2)
    cu_after = [l for l in after["layers"] if l.get("material_type") == "Copper"]
    cu_final = [e for e in the_plan["final"] if e["material_type"] == "Copper"]
    result["added"] = [{"layer_id": got.get("layer_id"), "layer_name": got.get("layer_name"),
                        "copper_type": got.get("copper_type")}
                       for want, got in zip(cu_final, cu_after) if want.get("new")]
    result["differences"] = layer_stack.compare(requested, after["layers"])
    if result["differences"]:
        result["success"] = False
        result.setdefault("error", "Altium's stack read back differs from the one asked for")
    # the read back only where it says more than requested does (A39)
    if result["success"]:
        result["stack"] = "as requested"
        if "total_thickness_mils" in after:
            result["total_thickness_mils"] = after["total_thickness_mils"]
    else:
        result["stack"] = after
    # Listed by a dry run, not written: already so. Not said where that may not
    # hold: a failed set, or a removal (which dielectric Altium keeps is its own)
    already = layer_stack.listed_values(the_plan, before["layers"]) - result["changed"]
    if already > 0 and result["success"] and not removed:
        result["already_set"] = already
    return json.dumps(result, indent=2)


MUTATING_COMMANDS.add("set_layer_stack")

@_tool(read_only=True)
async def get_output_job_containers(ctx: Context, outjob_path: str = "") -> str:
    """
    Get all available output job containers from a specified OutJob file

    Args:
        outjob_path (str): Full path to the OutJob file (optional). When empty,
            the first OutJob found in the open projects is used, in project
            order, regardless of which document has focus.

    Returns:
        str: JSON with outjob_path (the file actually used) and the containers
    """
    logger.info(f"Getting output job containers from {outjob_path or 'the first open OutJob'}")

    # Execute the command in Altium to get output job containers
    response = await altium_bridge.execute_command(
        "get_output_job_containers",
        {"outjob_path": outjob_path}
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting output job containers: {error_msg}")
        return json.dumps({"error": f"Failed to get output job containers: {error_msg}"})
    
    # Get the containers data
    containers_data = response.get("result", [])
    
    if not containers_data:
        logger.info("No output job containers found")
        return json.dumps({"message": "No output job containers found"})
    
    logger.info(f"Retrieved output job containers data")
    return containers_data  # Already in JSON format

@_tool(read_only=True)
async def get_outjob_settings(ctx: Context, outjob_path: str, include_raw_settings: bool = False) -> str:
    """
    Read an .OutJob file from disk and return its outputs, containers and settings.

    Works without Altium and on OutJobs that are not open. It reads the SAVED
    file: changes not yet saved in Altium are not visible.

    Notes for interpreting the result:
    - An output is generated when it is connected to a container
      (connected_containers non-empty), as Altium reads it: by the line
      OutputEnabledN_OutputMediumM, and by "enabled" (OutputEnabledN) only
      where the file has no such line.
    - Gerber layers are names, 3 or more in a row as "Mid Layer 1 to 30";
      unknown: "Unknown layer 0x...".

    Args:
        outjob_path (str): Full path to the .OutJob file
        include_raw_settings (bool): Also return raw_settings, the output's
            settings as the file has them, for outputs with a decoded
            summary. It doubles the reply. Outputs without a summary always
            have raw_settings.

    Returns:
        str: JSON with path, group_name, variant, containers (name, type,
             output paths, file name expression, add_to_project) and outputs
             (type, name, document_path, variant, connected_containers and a
             decoded summary for Gerber, NC Drill, test points, pick and
             place and print outputs, or sections by name for a BOM)
    """
    try:
        data = compact_layers(parse_outjob(outjob_path, include_raw=include_raw_settings))
    except FileNotFoundError:
        return json.dumps({"error": f"OutJob not found: {outjob_path}"})
    except Exception as e:
        return json.dumps({"error": f"Could not parse OutJob: {e}"})
    return json.dumps(data, indent=2, ensure_ascii=False)


@_tool()
async def write_outjob(ctx: Context, outjob_path: str, preset: str = "", gerber: dict = None,
                       nc_drill: dict = None, bom: dict = None, pick_place: dict = None,
                       output_folder: str = "", container: str = "", board_document: str = "",
                       overwrite: bool = False) -> str:
    """
    Write an .OutJob from a preset, or edit the Gerber, NC Drill, BOM and pick
    and place outputs of one, and read the file back.

    Needs no Altium: the file is written on disk. To run it, add it to the
    project (add_project_document) and run its container with
    run_output_jobs; a run uses the file as saved, even while Altium has the
    OutJob open, unless it has unsaved changes there.

    A new file needs a preset; an existing one is edited (a preset on it is
    refused unless overwrite=True, which writes it anew). Each settings group
    given goes into the first output of its kind (Gerber RS-274X, NC Drill,
    BOM, Pick Place), added when there is none, and that output is connected
    to the container; what the group leaves out is kept as the file has it.
    Everything else in an existing file is kept as it is.

    Presets (server/data/output_presets; each setting names the page it
    comes from and the date read): fab_jlcpcb, JLCPCB's settings: Gerber in
    mm 4:4, leading zeroes suppressed, absolute origin, every copper layer
    (Altium plots those in the board's stack), overlays, solder and paste
    masks, the board profile as the one outline (.GM); NC Drill Excellon in
    inches 2:5, zeroes kept, absolute origin, plated and non-plated holes in
    separate files; BOM in CSV with Comment, Designator, Footprint and
    "LCSC Part #"; pick and place in CSV, mm; container "JLCPCB Outputs"
    writing into folder "JLCPCB".

    Args:
        outjob_path (str): Full path of the .OutJob.
        preset (str): A preset's name, for a new file (or with overwrite).
        gerber (dict): units ("mm" or "inch"), format (mm "4:2"/"4:3"/"4:4",
            inch "2:3"/"2:4"/"2:5"; a change of units needs its format),
            zeroes ("suppress_leading", "suppress_trailing", "keep"), origin
            ("absolute", "relative"), layers (names or ranges as
            get_outjob_settings gives, "copper" for all copper), board_profile
            (true plots the board's shape as an outline file).
        nc_drill (dict): units, format, zeroes, origin as for gerber;
            separate_plated (true: plated and non-plated holes apart).
        bom (dict): format ("csv", "txt", "html", "xml", "xlsx", "pdf"),
            columns (in order; a parameter's name gives its column, empty
            when parts lack it), group_by (columns whose equal values make
            one row; empty: a row per part). A run opens no spreadsheet. A
            project that has an ActiveBOM document takes its BOM from that
            document, not from these settings.
        pick_place (dict): units ("mm" or "mil"), formats (["csv"], ["txt"]
            or both).
        output_folder (str): The container's folder, relative to the
            project's folder or absolute; all its files go there (not release
            managed, no subfolder per output type). A preset gives one.
        container (str): The GeneratedFiles container to use; added when the
            file has none of that name. Default: the preset's, or the file's
            first GeneratedFiles container.
        board_document (str): The board the Gerber, drill and pick and place
            outputs are made from (its file name in the project). Default:
            as the file has it (empty: the project's board).
        overwrite (bool): With a preset, write over an existing file.

    Returns:
        str: JSON with success, outjob_path, created, container,
             output_folder, outputs (per kind: index, name, added,
             connected_now), preset with its sources, differences (what the
             file read back does not hold of what was asked; success false
             when any) and settings (get_outjob_settings of the file).
    """
    import outjob_writer as ow

    path = long_path(outjob_path) if outjob_path else ""
    if not path or not os.path.isabs(path) or os.path.splitext(path)[1].lower() != ".outjob":
        return json.dumps({"success": False, "error": f"outjob_path must be a full path ending in .OutJob: {outjob_path}"})
    exists = os.path.isfile(path)
    specs = {k: v for k, v in (("gerber", gerber), ("nc_drill", nc_drill), ("bom", bom),
                               ("pick_place", pick_place)) if v is not None}
    info = None
    try:
        if preset:
            presets = ow.load_presets()
            if preset not in presets:
                return json.dumps({"success": False, "error": f"unknown preset '{preset}'; one of "
                                                              f"{', '.join(presets) or '(none)'}"})
            if exists and not overwrite:
                return json.dumps({"success": False, "error": f"{path} exists: a preset writes a new file "
                                                              "(overwrite=true writes over it; without a preset "
                                                              "the file's outputs are edited)"})
            info = presets[preset]
            merged = ow.preset_specs(info)
            for kind, spec in specs.items():
                merged[kind] = dict(merged.get(kind, {}), **spec)
            specs = merged
            container = container or info["container"]
            output_folder = output_folder or info.get("output_folder", "")
            doc = ow.new_document(container)
            encoding = "cp1252"
        else:
            if not exists:
                return json.dumps({"success": False, "error": f"{path} does not exist: a new OutJob needs a preset "
                                                              f"({', '.join(ow.load_presets()) or 'none'})"})
            if not specs and not output_folder and not board_document:
                return json.dumps({"success": False, "error": "nothing to change: give gerber, nc_drill, bom, "
                                                              "pick_place, output_folder or board_document"})
            text, encoding = ow.read_text(path)
            doc = ow.IniDoc(text)
            if "OutputGroup1" not in [s[0] for s in doc.sections]:
                return json.dumps({"success": False, "error": f"{path} has no [OutputGroup1]: not an OutJob"})
        done = ow.apply(doc, specs, container, output_folder or None, board_document or None)
        data = doc.text().encode(encoding if encoding != "utf-8-sig" else "utf-8-sig")
    except ow.OutJobError as e:
        return json.dumps({"success": False, "error": str(e)})
    except UnicodeEncodeError as e:
        return json.dumps({"success": False, "error": f"a name cannot be written in the file's encoding: {e}"})
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
    except OSError as e:
        return json.dumps({"success": False, "error": f"could not write {path}: {e}"})
    parsed = parse_outjob(path, include_raw=False)
    diffs = ow.compare(parsed, specs, done, output_folder or None, board_document or None)
    folder = next((c.get("base_path") for c in parsed["containers"] if c["name"] == done["container"]), None)
    result = {"success": not diffs, "outjob_path": path, "created": not exists or bool(preset),
              "container": done["container"], "output_folder": folder, "outputs": done["outputs"],
              "differences": diffs}
    if diffs:
        result["error"] = "the file read back does not hold what was asked"
    if info:
        result["preset"] = {"name": preset, "service": info.get("service"),
                            "sources": {k: f"{v['url']} (read {v['read']})" for k, v in info["sources"].items()}}
    result["settings"] = compact_layers(parsed)
    return json.dumps(result, indent=2, ensure_ascii=False)


@_tool()
async def make_assembly_files(ctx: Context, service: str, bom_path: str, pick_place_path: str, gerber_dir: str,
                              out_dir: str, part_number_parameter: str = "", rotations_path: str = "",
                              name: str = "") -> str:
    """
    Turn Altium's BOM and pick and place into an assembly service's files and
    zip the Gerbers and drill files. Needs no Altium.

    Service "jlcpcb" (columns from JLCPCB's help pages, named with the date
    read in server/data/output_presets/jlcpcb.json): a BOM of Comment,
    Designator, Footprint, LCSC Part #; a placement list (CPL) of
    Designator, Mid X, Mid Y (mm), Layer (Top/Bottom), Rotation; one flat
    zip of the Gerber and Excellon files in gerber_dir.

    The inputs are what an OutJob from write_outjob's fab_jlcpcb preset
    writes: Altium's BOM in CSV with the columns Comment, Designator,
    Footprint and the part number parameter, and its pick and place in CSV
    (mm or mil; mil is turned into mm). A file in gerber_dir goes into the
    zip when its content is a Gerber (a %FS format statement) or an Excellon
    drill file (starts with M48); Altium's reports beside them do not
    (not_zipped). Rotations are corrected per footprint from a table the
    owner fills (server/data/output_presets/jlcpcb_rotations.csv, empty to
    start): the first row whose footprint name or pattern matches adds its
    degrees, on its layer or on both.

    Args:
        service (str): "jlcpcb".
        bom_path (str): Altium's BOM, CSV.
        pick_place_path (str): Altium's pick and place, CSV.
        gerber_dir (str): The folder holding the Gerber and drill files (its
            own files only, not subfolders).
        out_dir (str): Where the three files are written (made if missing).
        part_number_parameter (str): The BOM column holding the supplier part
            number (default "LCSC Part #", the parameter JLCPCB's Altium page
            names).
        rotations_path (str): Another rotation table (same columns:
            footprint, rotation, layer, note).
        name (str): The files' name stem (default: the board's, from the pick
            and place file's name).

    Returns:
        str: JSON with success, bom_file, cpl_file, zip_file, bom_rows,
             cpl_rows, pick_place_units, missing_part_number (designators),
             rotations_applied [{designator, footprint, layer, from, to,
             rule}], zipped {gerber, drill}, not_zipped, only_in_bom and
             only_in_cpl (designators in one file only), warnings, sources.
    """
    import assembly_files as af

    services = af.load_services()
    key = (service or "").strip().lower()
    if key not in services:
        return json.dumps({"success": False, "error": f"unknown service '{service}'; one of {', '.join(services)}"})
    try:
        out = af.make(services[key], long_path(bom_path), long_path(pick_place_path), long_path(gerber_dir),
                      out_dir, part_number_parameter, long_path(rotations_path) if rotations_path else "", name)
    except af.AssemblyError as e:
        return json.dumps({"success": False, "error": str(e)})
    except OSError as e:
        return json.dumps({"success": False, "error": f"{e}"})
    return json.dumps(out, indent=2, ensure_ascii=False)


def _outjob_summary(job) -> dict:
    return {"containers": [{"name": c["name"], "type": c["type"]} for c in job.containers()],
            "outputs": [{"index": o["index"], "type": o["type"], "name": o["name"],
                         "containers": o["containers"]} for o in job.outputs()]}

# Identifiers of a managed (vault) OutJob: a copy is a new, unmanaged file
_VAULT_KEYS = ("VaultGUID", "ItemGUID", "ItemHRID", "RevisionGUID", "RevisionId", "VaultHRID",
               "AutoItemHRID", "NextRevId", "FolderGUID", "LifeCycleDefinitionGUID", "RevisionNamingSchemeGUID")

@_tool()
async def create_outjob(ctx: Context, outjob_path: str, template_path: str = "", project_path: str = "") -> str:
    """
    Create a new .OutJob file, empty or as a copy of another OutJob.

    An output's settings are long and board specific, so the usual way to
    get outputs is a template: one of your existing OutJobs (CAM, documents,
    ...). Then shape it with edit_outjob. An OutJob runs only from a
    project: give project_path to add it to one (the project is opened in
    Altium and saved; refused when it has unsaved changes there).

    Args:
        outjob_path (str): Full path of the new .OutJob; must not exist yet.
        template_path (str): OutJob to copy; empty for an OutJob with only
            the Print Job container.
        project_path (str): .PrjPcb to add the new OutJob to.

    Returns:
        str: JSON with the containers and outputs of the new OutJob, and the
             project it was added to.
    """
    import outjob_edit

    path = Path(long_path(outjob_path))
    if path.suffix.lower() != ".outjob":
        return json.dumps({"success": False, "error": "outjob_path must end in .OutJob"})
    if path.exists():
        return json.dumps({"success": False, "error": f"{path} already exists; edit it with edit_outjob"})
    if not path.parent.is_dir():
        return json.dumps({"success": False, "error": f"folder not found: {path.parent}"})
    try:
        job = outjob_edit.read(long_path(template_path)) if template_path else outjob_edit.new(path.name)
    except (OSError, outjob_edit.OutJobError) as e:
        return json.dumps({"success": False, "error": f"Could not read the template: {e}"})
    job.set(outjob_edit.GROUP, "Name", path.name)
    for key in _VAULT_KEYS:
        if job.get("OutputJobFile", key) is not None:
            job.set("OutputJobFile", key, "")
    try:
        outjob_edit.write(path, job)
    except OSError as e:
        return json.dumps({"success": False, "error": f"Could not write the OutJob: {e}"})
    out = {"success": True, "outjob_path": str(path), **_outjob_summary(job)}
    if project_path:
        result, error = await _bridge_json(
            "add_to_project", {"project_path": long_path(project_path), "outjob_path": str(path)})
        if result is None:
            out["success"] = False
            out["error"] = f"The OutJob was written but not added to the project: {error}"
        else:
            out["project"] = result.get("project")
    return json.dumps(out, indent=2, ensure_ascii=False)

@_tool()
async def edit_outjob(ctx: Context, outjob_path: str, operations: list, dry_run: bool = False) -> str:
    """
    Change an .OutJob: its containers, which outputs it has and where they go.

    Operations run in order. One that fails is reported in "errors" and
    the rest still run, but then nothing is written: the file changes only
    when every operation succeeded. The file is edited in place, keeping
    everything not changed as Altium wrote it. If the OutJob is open in
    Altium it is closed first and opened again after, also when the write
    fails (refused when it has unsaved changes there). Altium is not started
    when it is not running.

    Operations, each a dict with "op":
      add_container       name, type ("generated_files" or "pdf"), [folder]
                          (relative to the project, e.g. "Fab"),
                          [file_name] (pdf), [open_outputs] (default false:
                          the files are not opened after each run). Other
                          settings are copied from a container of the same
                          type, but not its folder or file name; a second PDF
                          container needs a folder or file_name.
      set_container       name, [new_name], [folder], [file_name], [open_outputs]
      remove_container    name
      copy_output         output (name or number), [from_outjob] (another
                          .OutJob; this one if left out), [new_name],
                          [containers] (names to put it in)
      remove_output       output
      set_output          output, [new_name], [enabled], [document_path],
                          [containers] ({container name: true/false}, or
                          a list of names to put it in)
      set_output_setting  output, key, value: one setting inside the output's
                          configuration, e.g. key "GerberUnit" value "Metric".
                          The key must already be there; get_outjob_settings
                          with include_raw_settings shows them.

    Run with run_output_jobs; check with get_outjob_settings.

    Args:
        outjob_path (str): Full path of the .OutJob.
        operations (list): The operations, as above.
        dry_run (bool): Report what would change without writing.

    Returns:
        str: JSON with what was done, errors, and the containers and outputs
             after the edit.
    """
    import outjob_edit

    path = long_path(outjob_path)
    try:
        job = outjob_edit.read(path)
    except FileNotFoundError:
        return json.dumps({"success": False, "error": f"OutJob not found: {path}"})
    except (OSError, outjob_edit.OutJobError) as e:
        return json.dumps({"success": False, "error": f"Could not read the OutJob: {e}"})
    before = job.text()
    done, errors = outjob_edit.apply(job, operations, load=lambda p: outjob_edit.read(long_path(p)))
    out = {"success": not errors, "done": done, "errors": errors, "dry_run": dry_run, **_outjob_summary(job)}
    if errors and not dry_run:
        # all or nothing: a retry after fixing the failed operation must not
        # repeat the ones that worked (a copied output would be copied twice)
        out["note"] = ("Nothing was written because an operation failed; the containers and outputs "
                       "show what the edit would have given.")
    if dry_run or errors or job.text() == before:
        out["written"] = False
        return json.dumps(out, indent=2, ensure_ascii=False)

    # Close the OutJob in Altium first, so Altium does not keep (and later
    # save) the old one. Not running: nothing to close, and no reason to start it.
    was_open, open_name = False, path
    if altium_bridge._altium_running():
        result, error = await _bridge_json("release_outjob", {"outjob_path": path})
        if result is None:
            return json.dumps({"success": False, "error": error, "written": False,
                               "done": done, "errors": errors})
        was_open = bool(result.get("was_open"))
        # reopened under the name Altium had for it, not the caller's spelling
        open_name = result.get("name") or path
    try:
        outjob_edit.write(path, job)
        out["written"] = True
    except OSError as e:
        out.update({"success": False, "written": False, "error": f"Could not write the OutJob: {e}"})
    finally:
        # open again what was closed, whether the write worked or not
        if was_open:
            reopened = await altium_bridge.execute_command("reopen_outjob", {"outjob_path": open_name})
            out["reopened_in_altium"] = bool(reopened.get("success"))
    return json.dumps(out, indent=2, ensure_ascii=False)

MUTATING_COMMANDS.update({"add_to_project", "release_outjob"})


async def _simple_command(command: str, params: dict, what: str) -> str:
    """Run a bridge command and return its result as JSON text."""
    response = await altium_bridge.execute_command(command, params)
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error getting {what}: {error_msg}")
        return json.dumps({"error": f"Failed to get {what}: {error_msg}"})
    result = response.get("result", {})
    return result if isinstance(result, str) else json.dumps(result, indent=2, ensure_ascii=False)


async def _bridge_json(command: str, params: dict, timeout: Optional[float] = None,
                       watcher: Optional[Callable[[asyncio.Event], Awaitable[None]]] = None
                       ) -> Tuple[Optional[dict], str]:
    """(result, "") of a bridge command that returns JSON, or (None, error).
    One helper for the tools that work with the reply instead of passing it
    on; strict=False because Altium text can hold control characters.
    watcher is passed on to execute_command."""
    options = {}
    if timeout is not None:
        options["timeout"] = timeout
    if watcher is not None:
        options["watcher"] = watcher
    response = await altium_bridge.execute_command(command, params, **options)
    if not response.get("success", False):
        return None, response.get("error", "unknown error")
    result = response.get("result", {})
    if isinstance(result, str):
        try:
            result = json.loads(result, strict=False)
        except ValueError:
            return None, result if result.startswith("ERROR") else f"unexpected reply: {result[:300]}"
    if not isinstance(result, dict):
        return None, f"unexpected reply: {str(result)[:300]}"
    return result, ""


async def _installed_libraries() -> Tuple[Optional[list], str]:
    """([{path, kind, exists}], "") of the libraries Altium has installed, or
    (None, error)."""
    result, error = await _bridge_json("get_installed_libraries", {})
    if error:
        return None, error
    libs = []
    for path in result.get("installed") or []:
        ext = os.path.splitext(path)[1].lstrip(".")
        libs.append({"path": path, "kind": ext or "unknown", "exists": os.path.isfile(path)})
    return libs, ""


async def _footprint_search_order(library_path: str = "") -> Tuple[list, str]:
    """(the .PcbLib files a footprint linked by name is looked for in, "") or
    ([], error): the libraries of the projects holding the symbol library at
    library_path (empty: the focused one), then the installed ones (A66)."""
    result, error = await _bridge_json("get_installed_libraries", {"library_path": library_path})
    if error:
        return [], error
    return symbol_footprint.search_order(result.get("project_libraries"), result.get("installed")), ""


@_tool(read_only=True)
async def get_installed_libraries(ctx: Context) -> str:
    """
    List the libraries installed in Altium (the Components panel's installed
    libraries), in Altium's order. Read-only.

    Use it to find the full path of an integrated library (.IntLib) to place
    parts from with build_schematic or edit_schematic's place_component, or
    of a database library (.DbLib) to search with search_dblib.

    Returns:
        str: JSON with success and installed [{path, kind ("IntLib", "SchLib",
             "PcbLib", "DbLib", ... from the file extension), exists (the
             file is there)}].
    """
    libs, error = await _installed_libraries()
    if error:
        return json.dumps({"success": False, "error": f"Failed to list the installed libraries: {error}"})
    return json.dumps({"success": True, "installed": libs}, indent=2, ensure_ascii=False)


@_tool(read_only=True)
async def search_dblib(ctx: Context, dblib_path: str = "", term: str = "", part_number: str = "",
                       table: str = "", all_tables: bool = False, max_rows: int = 20) -> str:
    """
    Search the component database behind an Altium database library (.DbLib).
    Read-only: only SELECT statements are sent, through the connection string
    the .DbLib holds (OLE DB; the database's provider, such as Access's, must
    be installed). Needs no Altium, but to find an installed DbLib.

    Altium's API cannot list a DbLib's parts, so the database is queried
    directly, by default in the tables the DbLib enables (the ones Altium
    places parts from).

    Args:
        dblib_path (str): Full path of the .DbLib. Empty: the one DbLib
            installed in Altium (get_installed_libraries lists them; with
            several, give one).
        term (str): Text to find in a part's description, comment, value,
            manufacturer, class or category, or its part numbers (the DbLib's
            part-number field and any column named like a part number).
        part_number (str): Look one part up by the DbLib's part-number field
            (its tables' Key= or UserWhereText); all its fields are returned.
        table (str): Search this table only.
        all_tables (bool): Search the tables the DbLib does not enable too.
        max_rows (int): Matches returned per table (default 20).
        With neither term nor part_number, the DbLib's tables are listed.

    Returns:
        str: JSON with success, dblib, part_number_field; for term:
             searched_tables, max_rows, match_count, matches [{table,
             part_number, description, comment, value, manufacturer,
             manufacturer_part_number, library_ref, library_path,
             footprint_ref, footprint_path}] (what the row has), a note
             if a table has more rows; for part_number: part
             {table, fields} or null, noted; neither: tables
             [{name, enabled, key}].
    """
    import dblib_search

    if not 1 <= int(max_rows) <= 500:
        return json.dumps({"success": False, "error": "max_rows must be 1..500"})
    if term and part_number:
        return json.dumps({"success": False, "error": "give term or part_number, not both"})
    if not dblib_path:
        libs, error = await _installed_libraries()
        if error:
            return json.dumps({"success": False, "error": "No dblib_path given, and the DbLibs installed in "
                                                          f"Altium could not be listed: {error}"})
        found = [lib["path"] for lib in libs if lib["kind"].lower() == "dblib" and lib["exists"]]
        if len(found) != 1:
            return json.dumps({"success": False,
                               "error": ("No dblib_path given and no DbLib is installed in Altium" if not found
                                         else "No dblib_path given and several DbLibs are installed in Altium: "
                                              "give one as dblib_path"),
                               "installed_dblibs": found})
        dblib_path = found[0]
    try:
        out = await asyncio.to_thread(dblib_search.search, Path(long_path(dblib_path)), term, part_number, table,
                                      bool(all_tables), int(max_rows))
    except (dblib_search.DbLibError, OSError) as e:
        return json.dumps({"success": False, "error": str(e)})
    return json.dumps(out, indent=2, ensure_ascii=False)


@_tool(read_only=True)
async def list_open_documents(ctx: Context) -> str:
    """
    List the documents open in Altium.

    Returns:
        str: JSON with documents [{path, kind, modified, active}]: kind as
             Altium names it (PCB, SCH, PCBLIB, ...), modified when it has
             unsaved changes, active for the one in front
    """
    result, error = await _bridge_json("list_open_documents", {})
    if error:
        return json.dumps({"success": False, "error": error})
    return json.dumps(result, indent=2)


async def _save_open_document(path: str) -> Optional[dict]:
    """Save the open document at path as the sandbox's SaveDoc does and check
    that its file was written (time or size moved, no longer modified). None
    when it was, else the failure to return; the document is then left open
    and modified. Through the sandbox, which answers a dialog the save raises
    (Altium's "A command is currently active ..." after a script died
    mid-edit): the save then writes nothing and the check says so (A88)."""
    name = os.path.basename(path)
    if os.path.splitext(path)[1].lower() not in (".pcbdoc", ".schdoc", ".pcblib", ".schlib", ".outjob"):
        return {"error": "reload_document reopens .PcbDoc, .SchDoc, .PcbLib, .SchLib and .OutJob files only"}
    problem = altium_limit_problem() or await altium_bridge.ensure_paths(need_script=False)
    if problem:
        return {"error": problem}
    if await asyncio.to_thread(sandbox.altium_hung):
        return {"error": ALTIUM_HUNG_ERROR}
    if any(d.is_script_error for d in sandbox.altium_dialogs()):
        return {"error": "not run: Altium is showing a script error dialog. Answer or close it, then retry."}
    try:
        before = os.stat(path)
    except OSError as e:
        return {"error": f"cannot read {path}: {e}"}
    dialogs = []
    text = await asyncio.to_thread(_sandbox().run_quick, sandbox.save_script(path), 60.0, dialogs)
    state = (text or "").strip().partition("|")[0]
    if state == "closed":
        return {"error": f"Not open in Altium: {path}"}
    try:
        after = os.stat(path)
        written = (after.st_mtime_ns, after.st_size) != (before.st_mtime_ns, before.st_size)
    except OSError:
        written = False
    if text is not None and written and state == "open":
        return None
    # Altium clears the flag after a save that wrote nothing (a read-only
    # file): set it again, so nothing closes the document without a prompt
    marked = await asyncio.to_thread(_sandbox().run_quick, sandbox.mark_modified_script(path), 30.0, dialogs)
    why = ("Altium did not finish the save" if text is None
           else "its file's time and size did not change" if not written
           else "Altium still has it modified")
    if (marked or "").strip() != "unsaved":
        why += "; Altium shows it as saved all the same, so a close would not ask to save it"
    failed = {"error": f"{name} was not saved ({why}); it is left open with its unsaved changes, "
                       "nothing closed. A command left running in Altium can block a save: save it "
                       "there, or close it unsaved with discard_changes=true."}
    if dialogs:
        failed["dialogs_closed"] = dialogs
    return failed


@_tool()
async def reload_document(ctx: Context, path: str, discard_changes: bool = False, save: bool = False) -> str:
    """
    Close an open document and open it again from disk, e.g. after the file
    was replaced or edited outside Altium. Altium saves its own copy over the
    file otherwise, so never change a file on disk while it is open without
    reloading it here.

    Args:
        path (str): Full path of the open document
        discard_changes (bool): Reload even when the document has unsaved
            changes, dropping them (the file's time is moved, so Altium reads
            it again). Default false: such a document is refused.
        save (bool): Save it first. File not written: fails, the document
            left open and modified. Not with discard_changes.

    Returns:
        str: JSON with path, kind, and the file's size (file_size) and
             modification time (file_mtime, ISO 8601) as it was loaded;
             saved true after a save
    """
    path = long_path(path)
    if save and discard_changes:
        return json.dumps({"success": False, "error": "give save or discard_changes, not both"})
    if save:
        failed = await _save_open_document(path)
        if failed:
            return json.dumps({"success": False, **failed}, indent=2)
    saved = {"saved": True} if save else {}    # A124
    if discard_changes:
        # In two runs, the file's time moved between them: Altium keeps a
        # closed sheet of an open project in memory and opens that copy again,
        # edits and all, unless the file changed. Not only for a document
        # marked modified: one opened from that copy is not (A196)
        closed, error = await _bridge_json("reload_document", {"path": path, "discard_changes": "true",
                                                               "step": "close"})
        if error:
            return json.dumps({"success": False, "error": error})
        path = closed.get("path") or path
        touch_error = None
        try:
            os.utime(path)
        except OSError as e:
            touch_error = str(e)
        result, error = await _bridge_json("reload_document", {"path": path, "step": "open"})
        if error:
            return json.dumps({"success": False, "error": error})
        if touch_error:
            result = {"success": False, "path": result.get("path") or path,
                      "error": f"{os.path.basename(path)} was closed and opened again, but its file's time "
                               f"could not be moved ({touch_error}): Altium may have opened its own copy, "
                               "with any changes that were to be dropped"}
    else:
        result, error = await _bridge_json("reload_document", {"path": path, "discard_changes": "false"})
    if error:
        return json.dumps({"success": False, "error": error, **saved})
    result.update(saved)
    try:
        stat = os.stat(result.get("path") or path)
        result["file_size"] = stat.st_size
        result["file_mtime"] = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(stat.st_mtime))
    except OSError:
        pass
    return json.dumps(result, indent=2)


@_tool(read_only=True)
async def get_project_info(ctx: Context) -> str:
    """
    Get the focused Altium project: parameters, documents and variants.

    Read-only. Use it to check that nothing has unsaved changes before
    generating outputs, and to read project parameters and variants.

    Returns:
        str: JSON with project_path, parameters [{name, value}],
             schematic_sheet_count, project_modified (the project file
             itself has unsaved changes), modified_document_count (the
             documents modified, the project file included), documents
             [{path, kind, state}] where state is "closed", "open" or
             "modified" (unsaved changes in memory), and variants
             [{name, variations [{designator, kind}]}] where kind is
             "not_fitted" or "alternate"
    """
    return await _simple_command("get_project_info", {}, "project info")


def _project_path(project_path: str):
    """A compile tool's project_path in its long form, and an error ('' when
    fine): empty for the focused project, else an existing .PrjPcb. Altium
    would open any project file it is given, a script project too."""
    if not project_path:
        return "", ""
    path = long_path(project_path)
    if not path.lower().endswith(".prjpcb"):
        return path, f"project_path must be a .PrjPcb file: {project_path}"
    if not os.path.isfile(path):
        return path, f"project_path not found: {project_path}"
    return path, ""


@_tool(read_only=True)
async def get_project_components(ctx: Context, include_parameters: bool = False, designators: list = None,
                                 sheet: str = "", offset: int = 0, limit: int = 0,
                                 parameter_names: list = None, project_path: str = "") -> str:
    """
    List the components of the compiled project (schematic side).

    Compiles the project in memory first (nothing is saved): project_path,
    or the focused project, as for get_erc_violations. Unlike
    the PCB component tools, this returns the schematic Comment of each
    instance, which is where values of generic passives usually live.

    Parts alike in every field returned are one entry. A reply stops at about
    60,000 characters: when next_offset is not null, call again with
    offset=next_offset and the same filters for the rest. Filter first when
    you can: all parameters of every part can come to megabytes.

    Args:
        include_parameters (bool): Also return every component parameter
            (e.g. Manufacturer_Part_Number). Default False - the output is
            much larger with them.
        designators (list): Only these designators. Wildcards work, in any
            case, e.g. ["R*", "U1", "C1?"].
        sheet (str): Only this sheet, by file name ("Power.SchDoc");
            wildcards work.
        offset (int): Skip this many matching entries.
        limit (int): At most this many entries; 0: as many as fit.
        parameter_names (list): Return only these parameters, e.g.
            ["Manufacturer_Part_Number"]. Implies include_parameters.
        project_path (str): Full path of the .PrjPcb to compile.

    Returns:
        str: JSON with project_path, component_count (the whole project),
             matched (parts), offset, returned, next_offset (entries)
             and components [{designators, comment, footprint, library_reference, sheet,
             parameters?}]
    """
    import project_components

    project_path, error = _project_path(project_path)
    if error:
        return json.dumps({"success": False, "error": error})
    text = await _simple_command("get_project_components",
                                 {"include_parameters": include_parameters or bool(parameter_names),
                                  "project_path": project_path},
                                 "project components")
    try:
        data = json.loads(text, strict=False)
    except ValueError:
        return text
    if "components" not in data:
        return text
    return project_components.compact_json(project_components.select(
        data, designators=designators, sheet=sheet, offset=offset, limit=limit,
        parameter_names=parameter_names))


@_tool(read_only=True)
async def get_erc_violations(ctx: Context, compile: bool = True, project_path: str = "") -> str:
    """
    Compile a project and list its ERC/compiler violations.

    Give project_path to compile exactly that project (it is opened if
    needed): without it the focused project is compiled, which is whatever
    document last had focus, and "Free Documents" is refused. The result
    names the project it compiled.

    Compiling reads each sheet from disk, except a sheet open in Altium with
    unsaved changes: that one is compiled from Altium's copy and listed in
    unsaved_in_altium. For the file to count, save it or call
    reload_document(discard_changes=true): closed by hand, its dropped edits
    may still be compiled.
    Sheets the project lists but that are not on disk are in
    missing_on_disk. Compiling does not save any document and writes no
    file beside the project (Altium writes <project>.PrjPcbStructure when
    the project is closed, compiled or not).

    Args:
        compile (bool): Compile before reading (default True). False returns
            the violations of the last compilation.
        project_path (str): Full path of the .PrjPcb to compile.

    Returns:
        str: JSON with project_path, unsaved_in_altium, missing_on_disk,
             total, suppressed (violations Altium suppresses, e.g. by a
             no-ERC marker: not in total or groups), fatal, errors,
             warnings, groups [{level, type, count, first}] (first: its
             first 3 distinct details) and full_list, the path of
             a JSON file holding every violation [{level, type, detail,
             suppressed}]
    """
    import erc_summary

    project_path, error = _project_path(project_path)
    if error:
        return json.dumps({"success": False, "error": error})
    # All are asked for: the full list keeps the suppressed ones, marked
    text = await _simple_command("get_erc_violations", {"compile": compile, "project_path": project_path,
                                                        "include_suppressed": True},
                                 "ERC violations")
    try:
        data = json.loads(text, strict=False)
    except ValueError:
        return text
    if not isinstance(data, dict) or "violations" not in data:
        return text
    path = erc_summary.full_list_path(_data_dir(), data.get("project_path", ""))
    error = erc_summary.write_full_list(data, path)
    return json.dumps(erc_summary.summarize(data, "" if error else str(path), error),
                      indent=1, ensure_ascii=False)


def _new_document_path(path: str, extensions: tuple):
    """A file to create, as Altium will name it, and an error ('' when
    fine): one of extensions, not there yet (nothing is overwritten); its
    folder is made when missing."""
    import project_setup

    if not path:
        return path, "a full path is needed"
    path = project_setup.new_file_path(path)
    if os.path.splitext(path)[1].lower() not in extensions:
        return path, f"{path} must end in {' or '.join(extensions)}"
    if os.path.exists(path):
        return path, f"A file already exists at {path}: not overwritten"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    except OSError as e:
        return path, f"could not make the folder of {path}: {e}"
    # The folder is there now, so its 8.3 names can be expanded
    return project_setup.new_file_path(path), ""


async def _add_to_project(project_path: str, document_path: str, new_kind: str = "",
                          source_document: str = "") -> dict:
    """add_project_document's bridge call, and whether the saved project file
    lists the document afterwards."""
    import project_setup

    result, error = await _bridge_json("add_project_document", {
        "project_path": project_path, "document_path": document_path,
        "new_kind": new_kind, "source_document": source_document})
    if error:
        return {"success": False, "error": error}
    try:
        listed = project_setup.project_file_documents(project_path)
        result["in_project_file"] = any(project_setup.same_path(p, document_path) for p in listed)
    except OSError as e:
        result["in_project_file"] = False
        result["project_file_error"] = str(e)
    return result


@_tool()
async def create_project(ctx: Context, project_path: str) -> str:
    """
    Create a new, empty PCB project (.PrjPcb) and open it in Altium.

    Altium makes the project, so its file holds Altium's own default project
    settings. The folder is made when it is not there. Refused when a file
    already exists at project_path: nothing is overwritten. Then add the
    sheets and the board with add_project_document (create=True for new
    ones), or build_schematic with project_path.

    Args:
        project_path (str): Full path of the new .PrjPcb.

    Returns:
        str: JSON with project_path as Altium has it, documents [{path,
             kind}] (none yet, read from Altium), project_modified (false:
             it is saved) and created.
    """
    path, error = _new_document_path(project_path, (".prjpcb",))
    if error:
        return json.dumps({"success": False, "error": error})
    result, error = await _bridge_json("create_project", {"project_path": path})
    if error:
        return json.dumps({"success": False, "error": error})
    if not os.path.isfile(path):
        return json.dumps({"success": False, "error": f"Altium reported the project made, but {path} is not "
                                                      f"on disk", "altium": result})
    return json.dumps(result, indent=2)


@_tool()
async def add_project_document(ctx: Context, project_path: str, document_path: str, create: bool = False) -> str:
    """
    Add a document to a PCB project, or create a new one in it.

    With create=False the document must exist: any document a project holds
    (.SchDoc, .PcbDoc, .OutJob, .SchLib, .PcbLib, ...). With create=True a
    new, empty .SchDoc, .PcbDoc, .SchLib or .PcbLib (by document_path's
    extension) is made, saved at document_path and left open; refused when a
    file is there, nothing is overwritten. A new board has Altium's default
    shape: set it with set_board_shape. A new library holds no symbol or
    footprint (Altium shows a Component_1 in a .SchLib that has none when it
    opens it again).

    The project is opened when it is not, and its file is saved after the
    add, so the add holds when the project is closed. A document already in
    the project is left as it is (already_in_project). Altium may first take
    a new document into the project that has focus; it is taken out of it
    again (detached_from), that project's file left unmodified when it had
    no unsaved change.

    Args:
        project_path (str): Full path of an existing .PrjPcb.
        document_path (str): Full path of the document.
        create (bool): Make a new document there first.

    Returns:
        str: JSON with project_path, documents [{path, kind}] as Altium lists
             them after the add (Altium may list an ActiveBOM.VirtualBom
             document of its own, which has no file and is not in the
             project file), document, created, already_in_project,
             project_saved, project_modified, in_project_file (the saved
             .PrjPcb lists the document) and detached_from when a project
             had taken the new document.
    """
    import project_setup

    project_path, error = _project_path(project_path)
    if not project_path and not error:
        error = "project_path is needed"
    if error:
        return json.dumps({"success": False, "error": error})
    new_kind = ""
    if create:
        document_path, error = _new_document_path(document_path, tuple(project_setup.NEW_KINDS))
        if error:
            return json.dumps({"success": False,
                               "error": error + (" (create makes a .SchDoc, .PcbDoc, .SchLib or .PcbLib)"
                                                 if "must end" in error else "")})
        new_kind = project_setup.NEW_KINDS[os.path.splitext(document_path)[1].lower()]
    else:
        document_path = long_path(document_path)
        if not document_path or not os.path.isfile(document_path):
            return json.dumps({"success": False, "error": f"Document not found: {document_path} "
                                                          "(create=True makes a new one)"})
    result = await _add_to_project(project_path, document_path, new_kind=new_kind)
    if result.get("success") and not result.get("in_project_file"):
        result["success"] = False
        result["error"] = "Altium lists the document, but the saved project file does not"
    return json.dumps(result, indent=2)


MUTATING_COMMANDS.update({"create_project", "add_project_document"})


@_tool(read_only=True)
async def compare_netlist(ctx: Context, project_path: str = "", against: str = "last", save_as: str = "last",
                          max_per_kind: int = 100) -> str:
    """
    Compile the project and compare its netlist with a saved one: the
    safety net for editing sheets in place. Call it before an edit (the
    first call only saves) and again after: it lists the nets that gained or
    lost pins, the pins that moved between nets, nets added, removed or
    renamed, and nets left with a single pin.

    Snapshots are kept per project (by its full path, so a copy of a
    project in another folder keeps its own) under a name. By default each
    call compares with the previous call ("last") and then saves itself as
    "last". Save a fixed baseline with save_as="before" and compare later
    calls with against="before". The 20 most recently saved snapshots of a
    project are kept; saving another removes the oldest (listed in
    "pruned"). A snapshot that cannot be read as one is an error.

    An auto-named net (NetR1_1) whose pins stay together under a new name is
    a rename, not a removal and an addition. That matching is greedy: each
    vanished net takes the new net it shares most pins with, in turn, so
    when two vanished nets overlap the same new net only the first is a
    rename. Compiling reads the sheets as they are open in Altium, unsaved
    edits included.

    Args:
        project_path (str): Full path of the .PrjPcb; empty for the focused
            project.
        against (str): The snapshot to compare with; "" to only save.
        save_as (str): Save this netlist under that name; "" to not save.
        max_per_kind (int): At most this many entries per list.

    Returns:
        str: JSON with summary (count per kind of change), the changes, the
             snapshot compared with (and when it was saved), the
             unsaved sheets, and the snapshots pruned to make room.
    """
    import datetime
    import netlist_diff

    path, error = _project_path(project_path)
    if error:
        return json.dumps({"success": False, "error": error})
    source, error = await _bridge_json("get_eco_source", {"project_path": path})
    if error:
        return json.dumps({"success": False, "error": error})
    project = source.get("project_path") or path
    if not project:
        return json.dumps({"success": False, "error": "the compiled project has no path; give project_path"})
    current = netlist_diff.from_source(source)
    folder = EXCHANGE_DIR / "netlists"
    reply = {"project_path": project, "pins": len(current),
             "nets": len({n for n in current.values() if n}),
             "unsaved_in_altium": source.get("unsaved_in_altium", [])}
    if against:
        try:
            old = netlist_diff.load(netlist_diff.snapshot_path(folder, project, against), project)
        except ValueError as e:
            return json.dumps({"success": False, "error": str(e)})
        if old is None:
            reply["note"] = f"No snapshot '{against}' for this project yet; nothing to compare with."
        else:
            diff = netlist_diff.compare(old.get("pins", {}), current)
            reply["compared_with"] = {"name": against, "saved": old.get("saved")}
            reply["summary"] = netlist_diff.summary(diff)
            if not reply["summary"]:
                reply["note"] = "The netlist is the same."
            cut = netlist_diff.limit(diff, max(1, int(max_per_kind)))
            if cut:
                reply["truncated"] = cut
            reply.update({k: v for k, v in diff.items() if v})
    if save_as:
        when = datetime.datetime.now().isoformat(timespec="seconds")
        netlist_diff.save(netlist_diff.snapshot_path(folder, project, save_as), project, current, when)
        reply["saved_as"] = save_as
        pruned = netlist_diff.prune(folder, project)
        if pruned:
            reply["pruned"] = pruned
    return json.dumps(reply, indent=1)


@_tool(read_only=True)
async def preview_eco(ctx: Context, project_path: str = "", pcb_path: str = "", max_per_kind: int = 50) -> str:
    """
    Show what Design > Update PCB would change, without running it: the
    differences between the compiled schematics and the board, as data.

    Run it before an Update PCB, in particular to catch rooms and classes the
    ECO would remove (a room drawn for a class the schematics no longer make
    disappears with the update), footprint changes and net renames.

    Compiles the project in memory (nothing is saved) and reads the board
    without bringing it to the front. Components match by unique id (or, as
    Altium offers, by designator, if footprint and comment agree too:
    relink_components), nets by their pins (a net whose pins stay together
    under a new name is a rename), rooms and classes by name. The project's
    options, as saved in the .PrjPcb, are followed: kinds the comparator ignores (Project Options
    > Comparator) or the ECO does not generate (ECO Generation), and classes
    and rooms the project does not generate (Class Generation), are left
    out and counted in skipped_by_project_options. Duplicate component
    class names (Altium's "Class already exists" warning, usually from a
    sheet symbol that lists several files) are explained in
    duplicate_component_classes. As Altium's ECO does, with "Netlist single
    pin nets" off a pin alone on an auto-named net (NetR1_1) counts as on no
    net (it is not connected, and leaves a board net it is on), while a
    named one-pin net is made with its pin (Altium lists that as Add Nets
    only); board parts with no schematic link are left alone and listed in
    board_only_components, outside the summary. A pin is compared on the
    pads the pin map of its part's footprint model names ("(1:2),(2:1)",
    "(G:1, 3, 4)"; one pin may have several pads), as the ECO does; a part
    whose pin map cannot be read is listed in pin_map_not_compared, outside
    the summary, and its pins are not compared.

    Not compared, so an empty summary means "no differences of the kinds
    compared", not that an Update PCB would change nothing: net class
    members (net classes match by name only), component parameters,
    differential pairs, rules from parameter sets, and room scope and
    members (rooms match by name only).

    Args:
        project_path (str): Full path of the .PrjPcb; default the focused project.
        pcb_path (str): The board to compare; default the project's PCB.
        max_per_kind (int): At most this many entries per kind (default 50);
            "summary" always has the full counts.

    Returns:
        str: JSON with project_path, pcb_path, unsaved_in_altium (sheets
             compiled from unsaved edits), summary {kind: count}, and per kind:
             add_components, remove_components, relink_components,
             change_designators, change_footprints, change_comments, add_nets, remove_nets,
             rename_nets, change_pin_nets, add/remove_component_classes,
             change_component_class_members, add/remove_net_classes,
             add_rooms, remove_rooms, duplicate_component_classes,
             board_only_components, pin_map_not_compared,
             skipped_by_project_options ({kind,
             count, reason}); project_options_note if the .PrjPcb could not
             be read (then nothing is left out)
    """
    import eco_preview

    project, error = _project_path(project_path)
    if error:
        return json.dumps({"success": False, "error": error})
    source, error = await _bridge_json("get_eco_source", {"project_path": project})
    if error:
        return json.dumps({"success": False, "error": error})
    board = long_path(pcb_path) if pcb_path else source.get("pcb_path", "")
    if not board:
        return json.dumps({"success": False, "error": "the project has no PCB; give pcb_path"})
    target, error = await _bridge_json("get_eco_target", {"pcb_path": board})
    if error:
        return json.dumps({"success": False, "error": error})
    try:
        options = eco_preview.parse_project_options(read_altium_text(Path(source["project_path"])))
    except (OSError, KeyError):
        options = None
    diff = eco_preview.compare(eco_preview.parse_source(source), eco_preview.parse_target(target),
                               bool(options and options["single_pin_nets"]), options)
    shown, cut = eco_preview.limit(diff, max(1, int(max_per_kind)))
    reply = {"project_path": source.get("project_path"), "pcb_path": target.get("board_path", board),
             "unsaved_in_altium": source.get("unsaved_in_altium", []),
             "summary": eco_preview.summary(diff)}
    if not reply["summary"]:
        reply["note"] = eco_preview.no_differences_note()
    if diff["relink_components"]:
        reply["relink_note"] = eco_preview.RELINK_NOTE
    if options is None:
        reply["project_options_note"] = ("The .PrjPcb could not be read, so its comparator, ECO and class "
                                         "generation options were not applied: every difference is listed.")
    if cut:
        reply["truncated"] = cut
    reply.update(shown)
    return json.dumps(reply, indent=1)


@_tool(read_only=True)
async def get_board_summary(ctx: Context) -> str:
    """
    Summarise the focused PCB for fabrication checks.

    Read-only. Coordinates are millimetres relative to the board origin.

    Returns:
        str: JSON with pcb_path, board origin (absolute), board_outline
             (bounding box, width, height, vertex count), dimensions (cotas)
             with their extents, via_count and vias_by_hole, components per
             side, layer_contents (primitive count per layer, split into free
             objects and objects inside components) and overlay_texts (free
             texts on Top/Bottom Overlay, e.g. board name and revision)
    """
    return await _simple_command("get_board_summary", {}, "board summary")


def _shape_lines(text: str) -> dict:
    """The records of a board_layer_shapes or set_board_outline reply, by kind."""
    out = {}
    for line in str(text).splitlines():
        line = line.strip()
        if "|" in line:
            out.setdefault(line.split("|", 1)[0], []).append(line)
    return out


@_tool()
async def set_board_shape(ctx: Context, outline: list = None, unit: str = "mil", mechanical_layer: str = "",
                          board_path: str = "") -> str:
    """
    Set a PCB's board shape, from an outline or from a closed shape drawn on
    a mechanical layer. The board is changed, not saved.

    outline is the vertices in order around the shape, closed back to the
    first by itself; either direction. A vertex is [x, y], a corner with a
    straight edge to the next vertex, or {"x", "y", "arc_center": [cx, cy],
    "clockwise": false}, whose edge to the next vertex is an arc around
    arc_center (counter-clockwise unless clockwise); both ends of an arc must
    be the same distance from its centre. A round board is two arc vertices
    on one centre. Coordinates are from the board origin, in unit.

    mechanical_layer instead takes the free tracks and arcs on that layer
    ("Mechanical 1" to "Mechanical 16", or the layer's name), chained end to
    end (ends within 0.1 mil meet), as Altium's "Define Board Shape from
    Selected Objects" would. One closed shape is used; with several, the
    largest when every other lies inside it (they are listed, not made into
    cutouts), else the call is refused. Pieces that do not close are listed.

    Refused, the board unchanged: an outline that crosses itself or encloses
    no area, an arc whose ends are not on one circle, a layer with no closed
    shape (its open ends are given).

    The board's own region (Multi Layer, board cutout) is set to the shape
    too; it and Altium's outline are read back: an area unlike the shape's
    fails the call.

    Args:
        outline (list): The vertices, as above.
        unit (str): "mil" (default) or "mm", for outline and the result.
        mechanical_layer (str): The layer to take the shape from, instead of
            outline.
        board_path (str): Full path of the .PcbDoc; empty for the focused
            board, or the one the PCB tools last used.

    Returns:
        str: JSON with board, unit, outline (the board's outline read back
             from Altium, in the form given above), vertex_count,
             bounding_box (x1, y1, x2, y2, width, height, from Altium),
             region (area, outline_area as Altium holds the outline; found
             false when there is none),
             board_modified, and with mechanical_layer from_layer (layer,
             pieces used, other_closed_shapes as boxes, not_closed).
    """
    import project_setup

    board_path = long_path(board_path)
    factor, error = project_setup.unit_factor(unit)
    if error:
        return json.dumps({"success": False, "error": error})
    unit = "mm" if factor != 1.0 else "mil"
    if (outline is None) == (not mechanical_layer):
        return json.dumps({"success": False, "error": "give outline or mechanical_layer, one of the two"})

    from_layer = None
    if outline is not None:
        verts, error = project_setup.parse_outline(outline, unit)
        if error:
            return json.dumps({"success": False, "error": error})
    else:
        response = await altium_bridge.execute_command("board_layer_shapes", {
            "layer": mechanical_layer, "board_path": board_path})
        if not response.get("success", False):
            return json.dumps({"success": False, "error": response.get("error", "unknown error")})
        recs = _shape_lines(response.get("result", ""))
        layer = recs.get("L", ["L|" + mechanical_layer])[0].split("|", 1)[1]

        def mils(f):
            return [int(v) / project_setup.COORD_PER_MIL for v in f]

        tracks = [mils(r.split("|")[1:5]) for r in recs.get("T", [])]
        arcs = [mils(r.split("|")[1:4]) + [int(v) / 1000 for v in r.split("|")[4:6]] for r in recs.get("A", [])]
        loops, problems = project_setup.chain_loops(tracks, arcs)

        def in_unit(p):
            return [round(v / factor, 4 if unit == "mil" else 5) for v in p]

        not_closed = [{k: ([in_unit(e) for e in v] if k == "open_ends" else in_unit(v)) for k, v in p.items()}
                      for p in problems]
        chosen, others, error = project_setup.pick_outline(loops)
        if error:
            return json.dumps({"success": False, "error": f"{error} on {layer} ({len(tracks)} tracks, "
                                                          f"{len(arcs)} arcs)",
                               "not_closed": not_closed}, indent=2)
        from_layer = {"layer": layer, "pieces": len(chosen),
                      "other_closed_shapes": [in_unit(b) for b in others], "not_closed": not_closed}
        # The same checks as a given outline
        verts, error = project_setup.parse_outline(
            [{"x": v["x"], "y": v["y"], "arc_center": list(v["arc"]["center"]),
              "clockwise": v["arc"]["clockwise"]} if v["arc"] else [v["x"], v["y"]] for v in chosen], "mil")
        if error:
            return json.dumps({"success": False, "error": f"the closed shape on {layer}: {error}",
                               "from_layer": from_layer}, indent=2)

    response = await altium_bridge.execute_command("set_board_outline", {
        "outline": project_setup.encode(verts), "region": project_setup.region_records(verts),
        "board_path": board_path})
    if not response.get("success", False):
        return json.dumps({"success": False, "error": response.get("error", "unknown error")})
    recs = _shape_lines(response.get("result", ""))
    vertex_recs = [r for r in str(response.get("result", "")).splitlines() if r[:2] in ("L|", "A|")]
    shape, read_mils = project_setup.decode(vertex_recs, unit)
    box = [int(v) / project_setup.COORD_PER_MIL for v in recs["B"][0].split("|")[1:5]]
    digits = 4 if unit == "mil" else 5
    result = {
        "success": True,
        "board": recs.get("F", ["F|"])[0].split("|", 1)[1],
        "unit": unit,
        "outline": shape,
        "vertex_count": len(shape),
        "bounding_box": {k: round(v / factor, digits) for k, v in zip(
            ("x1", "y1", "x2", "y2", "width", "height"),
            (box[0], box[1], box[2], box[3], box[2] - box[0], box[3] - box[1]))},
        "board_modified": recs.get("M", ["M|0"])[0] == "M|1",
    }
    if from_layer:
        result["from_layer"] = from_layer
    # What Altium holds must be what was asked
    asked = project_setup.decode(project_setup.encode(verts).split(";"), unit)[0]
    if shape != asked:
        result["success"] = False
        result["error"] = "Altium's board outline differs from the one asked for"
        result["asked"] = asked
    # The outline's area as Altium holds it in this session (AreaSize, the
    # polygon PointInPolygon reads too): it lagged the shape until a save and
    # reload when set before its segments (A25)
    want_area = project_setup.outline_area(verts)
    try:
        outline_area = float(recs["OA"][0].split("|", 1)[1].replace(",", "."))
    except (KeyError, IndexError, ValueError):
        outline_area = None
    # The board's own region (A25) must be the outline too: Altium leaves it
    # on the old one, and a pour, a DRC check or the Gerber profile reads it
    if recs.get("RN", ["RN|0"])[0] != "RN|1":
        result["region"] = {"found": False}
    else:
        points = [tuple(int(v) / project_setup.COORD_PER_MIL for v in r.split("|")[1:3]) for r in recs.get("R", [])]
        try:
            altium_area = float(recs["RA"][0].split("|", 1)[1].replace(",", "."))
        except (KeyError, IndexError, ValueError):
            altium_area = 0.0
        got, want, same = project_setup.check_region(points, altium_area, verts)
        area = {"area": round(got / factor ** 2, 3),
                "outline_area": round((want if outline_area is None else outline_area) / factor ** 2, 3)}
        result["region"] = area
        if not same and result["success"]:
            result["success"] = False
            result["error"] = (f"the board's own region does not follow the outline: it encloses {area['area']} "
                               f"{unit}² (Altium gives it {round(altium_area / factor ** 2, 3)}), the outline "
                               f"{round(want / factor ** 2, 3)} {unit}²")
    if outline_area is not None and not project_setup.same_area(outline_area, want_area) and result["success"]:
        result["success"] = False
        result["error"] = (f"Altium's board outline encloses {round(outline_area / factor ** 2, 3)} {unit}² in this "
                           f"session (BoardOutline.AreaSize, what PointInPolygon reads), the shape "
                           f"{round(want_area / factor ** 2, 3)} {unit}²; reload_document(save=true) on the board "
                           "heals it")
    return json.dumps(result, indent=2)


MUTATING_COMMANDS.add("set_board_outline")


@_tool(read_only=True)
async def get_component_primitives(ctx: Context, designators: list) -> str:
    """
    List the primitives of PCB components with the layer each one is on.

    Read-only. Useful to check footprints that were flipped to the bottom
    side (e.g. fiducials: the copper and the pad that opens the solder mask
    must end up on the same layer) and pad mask expansions.

    Args:
        designators (list): Component designators, e.g. ["FD1", "FD3"]

    Returns:
        str: JSON with components [{designator, footprint, layer, x_mm, y_mm,
             rotation, primitives [{type, layer, ...}]}] and
             missing_designators
    """
    return await _simple_command("get_component_primitives", {"designators": designators},
                                 "component primitives")


@_tool()
async def run_output_jobs(ctx: Context, container_names: list, outjob_path: str = "") -> str:
    """
    Run specified output job containers

    The OutJob's project must be open in Altium. A PDF (Publish) container
    reports output_file and output_verified: true once Altium has written
    that file, waiting up to 300 s for it (a large schematic PDF takes
    longer than a minute). output_verified is false for generated-file containers and
    for PDFs that Altium names itself (after each output, or from an
    expression). When a PDF already exists and the container prompts before
    overwriting (the default), Altium asks in a dialog and the run waits for
    the answer.

    Args:
        container_names (list): List of container names to run
        outjob_path (str): Full path to the OutJob file (optional). When empty,
            the first OutJob found in the open projects is used, in project
            order, regardless of which document has focus.

    Returns:
        str: JSON object with outjob_path (the file actually used) and the
             results of running the output jobs
    """
    logger.info(f"Running output jobs from {outjob_path or 'the first open OutJob'}")
    logger.info(f"Containers to run: {container_names}")

    # Execute the command in Altium to run output jobs
    response = await altium_bridge.execute_command(
        "run_output_jobs",
        {"outjob_path": outjob_path, "container_names": container_names}
    )
    
    # Check for success
    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error running output jobs: {error_msg}")
        return json.dumps({"error": f"Failed to run output jobs: {error_msg}"})
    
    # Get the result data
    result_data = response.get("result", {})
    
    logger.info(f"Output jobs execution completed")
    
    # If result_data is a string, it's already in JSON format
    if isinstance(result_data, str):
        return result_data
    
    # Otherwise, convert to JSON
    return json.dumps(result_data, indent=2)

@_tool()
async def create_pcb_footprint(ctx: Context, footprint_name: str, description: str, pads: list, courtyard_x_mm: float = 0, courtyard_y_mm: float = 0) -> str:
    """
    Create a new PCB footprint in the currently active PcbLib document.
    The PcbLib (e.g. Discrete.PcbLib) must be the focused document in Altium.

    Pad format: each element is "pad_number|x_mm|y_mm|width_mm|height_mm|shape"
                shape options: Rect (default), Round, Oval
                Coordinates are in mm relative to component origin (0,0).
                Pin 1 is indicated by a gap in the top-left silkscreen corner.
                Pads are created locked.

    Courtyard & silkscreen are auto-generated from pad extents + 0.25 mm margin
    unless courtyard_x_mm / courtyard_y_mm are provided explicitly (half-dimensions).
    The gap is always at the top-left corner of the outline, wherever pad 1
    is, and the courtyard is always on Mechanical 15. For other conventions
    use create_footprints_batch, which takes layers by name and any tracks.

    Args:
        footprint_name (str): Footprint name as it will appear in the library
        description (str): Description string
        pads (list): List of pad definitions, e.g. ["1|-0.9|0.55|1.0|0.8|Rect", ...]
        courtyard_x_mm (float): Half-width of courtyard in mm (0 = auto)
        courtyard_y_mm (float): Half-height of courtyard in mm (0 = auto)

    Returns:
        str: JSON object with result
    """
    logger.info(f"Creating PCB footprint: {footprint_name} with {len(pads)} pads")

    response = await altium_bridge.execute_command(
        "create_pcb_footprint",
        {
            "footprint_name": footprint_name,
            "description": description,
            "pads": pads,
            "courtyard_x_mm": courtyard_x_mm,
            "courtyard_y_mm": courtyard_y_mm,
        }
    )

    if not response.get("success", False):
        error_msg = response.get("error", "Unknown error")
        logger.error(f"Error creating footprint: {error_msg}")
        return json.dumps({"success": False, "error": f"Failed to create footprint: {error_msg}"})

    result = response.get("result", {})
    logger.info(f"Footprint {footprint_name} created successfully")
    return json.dumps(result, indent=2)

@_tool()
async def answer_altium_message(ctx: Context, button: str = "", title: str = "",
                                wait_seconds: int = 60) -> str:
    """
    Answer a message Altium is showing (a Yes/No, OK/Cancel or other modal
    box), or list the open ones.

    A message with choices that Altium puts up during a call is left open,
    and the call fails naming it; every later call is refused while it is
    up. The server never picks an answer: "No" to a save question can throw
    work away, "Cancel" in the middle of a command can leave the design half
    changed. Look at the message (its picture), decide from what you were
    doing, and ask the user when unsure.

    Args:
        button: The caption of the button to press, e.g. "No" or "Cancel"
            (the & mark and case do not matter). Empty: list the open messages
            (title, class, buttons, picture), changing nothing; it also gives
            the reply of a command that waited on a message once it is in.
        title: Which message, when more than one is open (its title, any case).
        wait_seconds: How long to wait, without progress, for the reply of the
            command that waited on the message (default 60).

    Returns:
        str: JSON. Listing: success, messages [{title, class, text, buttons,
             picture, command_waiting}], reply when one is in. Answering:
             success (the button was pressed and the window is gone),
             answered {title, buttons, picture, button}, command (the call
             that waited on it, or null), outcome ("replied", "no_reply_yet",
             "another_message" with altium_messages, or "no_command_waiting"),
             reply (the command's own reply, or the script's result) and a
             note. A caption the message does not have fails, naming its
             buttons, and nothing is pressed.
    """
    wait = max(1, min(int(wait_seconds), RESPONSE_TIMEOUT_MAX))
    out = await altium_bridge.answer_message(button.strip(), title.strip(), wait)
    return json.dumps(out, indent=2, ensure_ascii=False)


@_tool(read_only=True)
async def get_server_status(ctx: Context) -> str:
    """Get the current status of the Altium MCP server"""
    altium_bridge.config.discover_altium()
    status = {
        "server": "Running",
        # Which code answered: the manifest's version and, in a packaged copy,
        # its BUILD.txt line (None in a git checkout).
        **build_info.build_info(),
        "altium_exe": altium_bridge.config.altium_exe_path,
        "script_path": altium_bridge.config.script_path,
        "altium_found": os.path.exists(altium_bridge.config.altium_exe_path),
        "script_found": os.path.exists(altium_bridge.config.script_path),
        "altium_responding": await _altium_responding(),
        # Where Altium runs for this server: "Default" is the user's own
        # desktop, any other one is not on the screen (hidden_desktop.py)
        "desktop": hidden_desktop.current(),
        "hidden_desktop": hidden_desktop.is_hidden(),
        "resident_bridge": _resident_status(),
    }

    return json.dumps(status, indent=2)


async def _altium_responding() -> Optional[bool]:
    """Whether Altium answers window messages, by the reading the calls are
    refused on (sandbox.altium_hung), so nothing is sent to it and nothing
    waits on it; None when it is not running (A106)."""
    if not await asyncio.to_thread(hidden_desktop.altium_pids):
        return None
    return not await asyncio.to_thread(sandbox.altium_hung)


def _resident_status() -> Dict[str, Any]:
    """The resident bridge (A30): on or off, this build's tag, the residents
    Altium holds now, and how the last call reached Altium."""
    b = altium_bridge
    out: Dict[str, Any] = {"enabled": b.config.resident_bridge}
    try:
        b.resident.prepare(b._resolve_msix_path(b.config.script_path))
        out["tag"] = b.resident.tag
    except (OSError, ValueError) as e:
        out["tag"] = None
        out["error"] = f"its project could not be prepared: {e}"
    now = time.time()
    try:
        out["windows"] = [{"tag": w.tag, "this_build": w.tag == b.resident.tag,
                           "alive": w.fresh(now), "enabled": w.enabled,
                           "beat_age_s": None if w.beat is None else round(now - w.beat, 1)}
                          for w in resident.windows()]
    except Exception as e:
        out["windows"] = f"not read: {e}"
    out["start_failures"] = b._resident_failures
    out["last_call"] = b.last_route
    return out

if __name__ == "__main__":
    logger.info("Starting Altium MCP Server...")
    logger.info(f"Using MCP directory: {MCP_DIR}")
    
    # Initialize the directory
    MCP_DIR.mkdir(exist_ok=True)
    
    # Create the AltiumScript directory if it doesn't exist
    script_dir = MCP_DIR / "AltiumScript"
    script_dir.mkdir(exist_ok=True)
    
    # Paths are verified, with a file dialog if need be, on the first command
    # that needs Altium: a dialog here would hold up the client's initialize.
    # Logged, not printed: under the stdio transport stdout is the protocol.
    logger.info(f"Altium executable: {altium_bridge.config.altium_exe_path or '(not found yet)'}")
    logger.info(f"Script path: {altium_bridge.config.script_path}")
    
    # Run the server
    mcp.run(transport='stdio')
