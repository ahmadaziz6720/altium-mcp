"""Run the server and Altium on a Windows desktop of their own.

Altium brings its main window to the front on every script command line, and
its dialogs do the same. The guard (foreground.py) can only give the
foreground back afterwards, and what the user types in between goes to
Altium. Only the desktop on the screen has a foreground window and gets the
keyboard, so an Altium on another desktop of the same session (CreateDesktop;
not the virtual desktops of Win+Tab) cannot take either.

A process is on the desktop its parent is on unless it is started with
another one, so it is enough to start the server there: the Altium it starts
follows. start_server.py does that with ALTIUM_MCP_HIDDEN_DESKTOP=1 in the
server's environment. From a terminal:

    python hidden_desktop.py run <command...>   run a command there, with this
                                                terminal's input and output
    python hidden_desktop.py start              start Altium there and wait
                                                until its window is up
    python hidden_desktop.py close              ask that Altium to close
    python hidden_desktop.py status             where Altium runs

Altium's "one running instance" is per desktop (probed 2026-12-31): X2.EXE
started on another desktop does not hand over to the Altium that runs, it
starts one more. So the user can open Altium as usual meanwhile, and a server
works only with the Altium on its own desktop (altium_pids), through an
exchange folder of its own (exchange_dir): in a shared one the other Altium's
resident bridge could take its requests.

What it costs: Altium cannot be seen or clicked there, and that Altium stays
open, unseen, until it is closed. get_screenshot has no screen to copy: it has
Altium's windows draw themselves, and draws a board's or a sheet's canvas from
the data (main._hidden_desktop_capture). Two Altiums with one project open do
not know of each other's changes.

Standard library only: start_server.py imports this before the venv exists.
"""
import ctypes
import os
import subprocess
import sys
import threading
import time
from ctypes import wintypes
from pathlib import Path
from typing import Callable, List, NamedTuple, Optional

ENV = "ALTIUM_MCP_HIDDEN_DESKTOP"
NAME = "altium-mcp"
USER_DESKTOP = "Default"
ALTIUM_EXE = "X2.EXE"
MAIN_CLASS = "TDocumentForm"      # Altium's main window, once it is up

GENERIC_ALL = 0x10000000
DESKTOP_READOBJECTS = 0x0001
DESKTOP_ENUMERATE = 0x0040
UOI_NAME = 2
STARTF_USESTDHANDLES = 0x00000100
DUPLICATE_SAME_ACCESS = 0x00000002
INFINITE = 0xFFFFFFFF
WM_CLOSE = 0x0010


def wanted(env=None) -> bool:
    """Whether the server is asked onto the hidden desktop."""
    value = (os.environ if env is None else env).get(ENV, "")
    return os.name == "nt" and value.strip().lower() in ("1", "true", "yes", "on")


class STARTUPINFOW(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("lpReserved", wintypes.LPWSTR),
        ("lpDesktop", wintypes.LPWSTR),
        ("lpTitle", wintypes.LPWSTR),
        ("dwX", wintypes.DWORD),
        ("dwY", wintypes.DWORD),
        ("dwXSize", wintypes.DWORD),
        ("dwYSize", wintypes.DWORD),
        ("dwXCountChars", wintypes.DWORD),
        ("dwYCountChars", wintypes.DWORD),
        ("dwFillAttribute", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("wShowWindow", wintypes.WORD),
        ("cbReserved2", wintypes.WORD),
        ("lpReserved2", ctypes.c_void_p),
        ("hStdInput", wintypes.HANDLE),
        ("hStdOutput", wintypes.HANDLE),
        ("hStdError", wintypes.HANDLE),
    ]


class PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = [("hProcess", wintypes.HANDLE), ("hThread", wintypes.HANDLE),
                ("dwProcessId", wintypes.DWORD), ("dwThreadId", wintypes.DWORD)]


if os.name == "nt":
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

_dlls = None


def _api():
    """(user32, kernel32), bound on private instances (see win_processes.py)."""
    global _dlls
    if _dlls is None:
        u = ctypes.WinDLL("user32", use_last_error=True)
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        u.CreateDesktopW.restype = wintypes.HANDLE
        u.CreateDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p,
                                     wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
        u.OpenDesktopW.restype = wintypes.HANDLE
        u.OpenDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        u.CloseDesktop.argtypes = [wintypes.HANDLE]
        u.SetThreadDesktop.argtypes = [wintypes.HANDLE]
        u.GetThreadDesktop.restype = wintypes.HANDLE
        u.GetThreadDesktop.argtypes = [wintypes.DWORD]
        u.GetUserObjectInformationW.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                                wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
        u.GetProcessWindowStation.restype = wintypes.HANDLE
        u.EnumDesktopsW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.LPARAM]
        u.EnumDesktopWindows.argtypes = [wintypes.HANDLE, WNDENUMPROC, wintypes.LPARAM]
        u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        u.IsWindowVisible.argtypes = [wintypes.HWND]
        u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        k.GetStdHandle.restype = wintypes.HANDLE
        k.GetStdHandle.argtypes = [wintypes.DWORD]
        k.GetCurrentProcess.restype = wintypes.HANDLE
        k.DuplicateHandle.argtypes = [wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE,
                                      ctypes.POINTER(wintypes.HANDLE), wintypes.DWORD,
                                      wintypes.BOOL, wintypes.DWORD]
        k.CreateProcessW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, ctypes.c_void_p, ctypes.c_void_p,
                                     wintypes.BOOL, wintypes.DWORD, ctypes.c_void_p, wintypes.LPCWSTR,
                                     ctypes.POINTER(STARTUPINFOW), ctypes.POINTER(PROCESS_INFORMATION)]
        k.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        k.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        k.OpenProcess.restype = wintypes.HANDLE
        k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
        _dlls = u, k
    return _dlls


def _failed(what: str) -> OSError:
    e = ctypes.WinError(ctypes.get_last_error())
    return OSError(f"{what}: {e}")


def _open(name: str = NAME):
    """The desktop called name, made when there is none. It lasts as long as a
    process on it, or an open handle to it."""
    u, _ = _api()
    desk = u.CreateDesktopW(name, None, None, 0, GENERIC_ALL, None)
    if not desk:
        raise _failed(f"the desktop '{name}' could not be made")
    return desk


def current() -> str:
    """The name of the desktop this thread is on ('' when not read)."""
    if os.name != "nt":
        return ""
    u, _ = _api()
    desk = u.GetThreadDesktop(threading.get_native_id())
    buf, need = ctypes.create_unicode_buffer(256), wintypes.DWORD()
    if not u.GetUserObjectInformationW(desk, UOI_NAME, buf, ctypes.sizeof(buf), ctypes.byref(need)):
        return ""
    return buf.value


def is_hidden() -> bool:
    """Whether this process is on a desktop other than the user's."""
    name = current()
    return bool(name) and name.lower() != USER_DESKTOP.lower()


class Process:
    """A command started on a desktop. wait() gives its exit code."""

    def __init__(self, handle, pid: int, desk):
        self._handle, self.pid, self._desk = handle, pid, desk

    def ended(self) -> bool:
        return _api()[1].WaitForSingleObject(self._handle, 0) == 0

    def wait(self) -> int:
        u, k = _api()
        # In slices: a Ctrl+C is seen between two of them only
        while k.WaitForSingleObject(self._handle, 200) != 0:
            pass
        code = wintypes.DWORD()
        k.GetExitCodeProcess(self._handle, ctypes.byref(code))
        self.close()
        return code.value

    def close(self) -> None:
        u, k = _api()
        if self._handle:
            k.CloseHandle(self._handle)
            u.CloseDesktop(self._desk)
            self._handle = self._desk = None


def popen(cmd: List[str], env: Optional[dict] = None, name: str = NAME, quiet: bool = False) -> Process:
    """Start cmd on the desktop called name, with this process's standard
    input, output and error, or with none of them when quiet (subprocess has
    no way to name a desktop)."""
    u, k = _api()
    desk = _open(name)
    me = k.GetCurrentProcess()
    info, made = STARTUPINFOW(), PROCESS_INFORMATION()
    info.cb = ctypes.sizeof(info)
    info.lpDesktop = "WinSta0\\" + name
    if not quiet:
        info.dwFlags = STARTF_USESTDHANDLES
    copies = []
    block = None
    if env is not None:
        block = ctypes.create_unicode_buffer(
            "\0".join(f"{key}={value}" for key, value in sorted(env.items(), key=lambda i: i[0].upper())) + "\0")
    try:
        for field, number in () if quiet else (("hStdInput", -10), ("hStdOutput", -11), ("hStdError", -12)):
            source = k.GetStdHandle(number & 0xFFFFFFFF)
            copy = wintypes.HANDLE()
            if source and k.DuplicateHandle(me, source, me, ctypes.byref(copy), 0, True, DUPLICATE_SAME_ACCESS):
                copies.append(copy)
                setattr(info, field, copy)
        line = ctypes.create_unicode_buffer(subprocess.list2cmdline(cmd))
        flags = 0x00000400 if block is not None else 0  # CREATE_UNICODE_ENVIRONMENT
        if not k.CreateProcessW(None, line, None, None, not quiet, flags, block, None,
                                ctypes.byref(info), ctypes.byref(made)):
            raise _failed(f"{cmd[0]} could not be started on the desktop '{name}'")
    except BaseException:
        u.CloseDesktop(desk)
        raise
    finally:
        for copy in copies:
            k.CloseHandle(copy)
    k.CloseHandle(made.hThread)
    return Process(made.hProcess, made.dwProcessId, desk)


def call(cmd: List[str], env: Optional[dict] = None, name: str = NAME) -> int:
    """subprocess.call on the desktop called name."""
    process = popen(cmd, env, name)
    while True:
        try:
            return process.wait()
        except KeyboardInterrupt:
            pass  # the command has it too, and says how it ends


class Window(NamedTuple):
    desktop: str
    hwnd: int
    pid: int
    cls: str
    title: str


def desktops() -> List[str]:
    """The names of this session's desktops."""
    u, _ = _api()
    names: List[str] = []
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.LPWSTR, wintypes.LPARAM)
    proc = proto(lambda name, _: names.append(name) or True)
    u.EnumDesktopsW(u.GetProcessWindowStation(), ctypes.cast(proc, ctypes.c_void_p), 0)
    return names


def windows_of(pids, hidden_too: bool = False) -> List[Window]:
    """The visible top windows of the processes pids (hidden_too: every one),
    on whichever desktop; EnumWindows lists only the caller's. Nothing is
    sent to them."""
    u, _ = _api()
    pids, found = set(pids), []
    for name in desktops():
        desk = u.OpenDesktopW(name, 0, False, DESKTOP_READOBJECTS | DESKTOP_ENUMERATE)
        if not desk:
            continue  # the secure desktop, or one gone meanwhile

        def one(hwnd, _):
            pid = wintypes.DWORD()
            u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value in pids and (hidden_too or u.IsWindowVisible(hwnd)):
                cls, title = ctypes.create_unicode_buffer(256), ctypes.create_unicode_buffer(512)
                u.GetClassNameW(hwnd, cls, 256)
                u.GetWindowTextW(hwnd, title, 512)
                found.append(Window(name, int(hwnd), pid.value, cls.value, title.value))
            return True

        try:
            u.EnumDesktopWindows(desk, WNDENUMPROC(one), 0)
        finally:
            u.CloseDesktop(desk)
    return found


def altium_pids() -> List[int]:
    """The Altiums this process can work with: every running X2.EXE but those
    whose windows are all on another desktop. One with no window yet counts.
    Raises OSError when the process list cannot be read."""
    import win_processes
    pids = win_processes.pids_by_name(ALTIUM_EXE)
    if not pids:
        return pids
    here, places = current().lower(), {}
    for w in windows_of(pids, hidden_too=True):
        places.setdefault(w.pid, set()).add(w.desktop.lower())
    return [pid for pid in pids if not here or pid not in places or here in places[pid]]


def exchange_dir(base: Path) -> Path:
    """The exchange folder of a server on this desktop: base on the user's
    desktop, a folder under it on any other."""
    return base / f"desktop-{current()}" if is_hidden() else base


def _altium_on(name: str) -> List[Window]:
    import win_processes
    pids = win_processes.pids_by_name(ALTIUM_EXE)
    return [w for w in windows_of(pids) if w.desktop.lower() == name.lower()] if pids else []


def _on_desktop(name: str, fn: Callable[[], object]) -> None:
    """Run fn in a thread attached to the desktop called name, where alone
    its windows take a message."""
    def run():
        u, _ = _api()
        if u.SetThreadDesktop(_open(name)):
            fn()

    thread = threading.Thread(target=run)
    thread.start()
    thread.join()


def _cpu_seconds(pid: int) -> Optional[float]:
    """The processor time pid has used, None when it is not read."""
    _, k = _api()
    handle = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return None
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        if not k.GetProcessTimes(handle, *(ctypes.byref(t) for t in times)):
            return None
        return sum((t.dwHighDateTime << 32 | t.dwLowDateTime) / 1e7 for t in times[2:])
    finally:
        k.CloseHandle(handle)


def _settle(pid: int, timeout: float, quiet_for: float = 6.0, share: float = 0.2) -> None:
    """Wait until pid has used less than share of one processor for quiet_for
    seconds: Altium's window is up well before it has loaded its projects, and
    until then its calls are slow or refused."""
    end = time.monotonic() + timeout
    calm, last = 0.0, _cpu_seconds(pid)
    while last is not None and calm < quiet_for and time.monotonic() < end:
        time.sleep(1)
        now = _cpu_seconds(pid)
        calm = calm + 1 if now is not None and now - last < share else 0.0
        last = now


def start_altium(exe: str, name: str = NAME, timeout: float = 150) -> bool:
    """Start Altium on the desktop called name, if none runs there; True once
    its main window is up and it has done loading (up to 90 s more)."""
    # The handle is held until then: with no process on it yet, the desktop
    # would go with it, and Altium ends at once where its desktop is gone
    process = None if _altium_on(name) else popen([exe], name=name, quiet=True)
    try:
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            up = [w for w in _altium_on(name) if w.cls == MAIN_CLASS]
            if up:
                if process is not None:
                    _settle(up[0].pid, 90)
                return True
            if process is not None and process.ended():
                return False
            time.sleep(0.5)
        return False
    finally:
        if process is not None:
            process.close()


def close_altium(name: str = NAME, timeout: float = 30) -> List[Window]:
    """Ask the Altium on the desktop called name to close, as its close button
    does. Nothing is forced: what is left of its windows is returned, a
    question about unsaved documents among them, and empty means it closed."""
    import win_processes
    u, _ = _api()
    mains = [w for w in _altium_on(name) if w.cls == MAIN_CLASS]
    pids = {w.pid for w in mains}
    if mains:
        _on_desktop(name, lambda: [u.PostMessageW(w.hwnd, WM_CLOSE, 0, 0) for w in mains])
    end = time.monotonic() + timeout
    while time.monotonic() < end and pids & set(win_processes.pids_by_name(ALTIUM_EXE)):
        time.sleep(0.5)
    return _altium_on(name)


def main(argv: List[str]) -> int:
    action, rest = (argv[0], argv[1:]) if argv else ("", [])
    if action == "run" and rest:
        return call(rest)
    if action == "start" and not rest:
        import altium_install
        exe = altium_install.find_altium_exe()
        if not exe:
            print("Altium was not found")
            return 1
        up = start_altium(exe)
        print(f"Altium is up on the desktop '{NAME}'" if up else "Altium's window did not come up")
        return 0 if up else 1
    if action == "close" and not rest:
        left = close_altium()
        for w in left:
            print(f"still open: {w.cls} '{w.title}'")
        print("Altium did not close; nothing was forced" if left else f"no Altium on the desktop '{NAME}'")
        return 1 if left else 0
    if action == "status" and not rest:
        import win_processes
        pids = win_processes.pids_by_name(ALTIUM_EXE)
        for w in windows_of(pids) if pids else []:
            if w.title:
                print(f"{w.desktop}: pid {w.pid} {w.cls} '{w.title}'")
        print(f"{len(pids)} Altium process(es)")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
