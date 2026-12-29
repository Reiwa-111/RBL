#!/usr/bin/env python3
"""Live keyboard-only Quick Open check against the native Windows GUI.

Uses only key events (Ctrl+P, typed filter, Up/Down, Enter, Esc); the only
window messages are read-only queries of the native dialog controls.
"""
from __future__ import annotations

import ctypes
import os
import pathlib
import shutil
import subprocess
import tempfile
import time

import win32api
import win32con
import win32gui
import win32process

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHIPPED = ROOT / "bin" / "win-x86_64" / "studio"
BUILD_DIR = pathlib.Path(os.environ.get("RBL_STUDIO_GUI_BUILD_DIR", ROOT / "build" / "output" / "wx-ui-win"))
GUI = pathlib.Path(os.environ.get(
    "RBL_STUDIO_GUI",
    SHIPPED / "rbl-studio-wx.exe" if (SHIPPED / "rbl-studio-wx.exe").is_file() else BUILD_DIR / "rbl-studio-wx.exe",
))
WORKER = pathlib.Path(os.environ.get(
    "RBL_STUDIO_WORKER",
    SHIPPED / "rbl-studio-worker.exe" if (SHIPPED / "rbl-studio-worker.exe").is_file() else BUILD_DIR / "rbl-studio-worker.exe",
))

SCI_GETLENGTH = 2006
LB_GETCOUNT = 0x018B
LB_GETCURSEL = 0x0188


def key(vk: int, flags: int = 0) -> None:
    win32api.keybd_event(vk, 0, flags, 0)


def tap(vk: int, extended: bool = False) -> None:
    down_flags = win32con.KEYEVENTF_EXTENDEDKEY if extended else 0
    key(vk, down_flags)
    time.sleep(0.04)
    key(vk, down_flags | win32con.KEYEVENTF_KEYUP)
    time.sleep(0.04)


def chord(vk: int) -> None:
    key(win32con.VK_CONTROL)
    key(vk)
    time.sleep(0.05)
    key(vk, win32con.KEYEVENTF_KEYUP)
    key(win32con.VK_CONTROL, win32con.KEYEVENTF_KEYUP)
    time.sleep(0.05)


def wait_for(predicate, timeout: float = 10.0, interval: float = 0.1):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = predicate()
        if result:
            return result
        time.sleep(interval)
    return predicate()


def window_for(pid: int, title: str):
    found = []

    def collect(hwnd, _):
        if (win32gui.IsWindowVisible(hwnd)
                and win32process.GetWindowThreadProcessId(hwnd)[1] == pid
                and win32gui.GetWindowText(hwnd) == title):
            found.append(hwnd)

    win32gui.EnumWindows(collect, None)
    return found[0] if found else 0


def children(dialog: int) -> tuple[int, int]:
    edits, lists = [], []

    def collect(hwnd, _):
        class_name = win32gui.GetClassName(hwnd)
        if class_name == "Edit":
            edits.append(hwnd)
        elif class_name == "ListBox":
            lists.append(hwnd)

    win32gui.EnumChildWindows(dialog, collect, None)
    return edits[0] if edits else 0, lists[0] if lists else 0


def list_count(listbox: int) -> int:
    return win32gui.SendMessage(listbox, LB_GETCOUNT, 0, 0)


def list_selection(listbox: int) -> int:
    return win32gui.SendMessage(listbox, LB_GETCURSEL, 0, 0)


def editor_length(editor: int) -> int:
    return win32gui.SendMessage(editor, SCI_GETLENGTH, 0, 0)


def visible_editors(frame: int) -> list[int]:
    editors: list[int] = []

    def collect(hwnd, _):
        if win32gui.GetClassName(hwnd) == "Scintilla" and win32gui.IsWindowVisible(hwnd):
            editors.append(hwnd)

    win32gui.EnumChildWindows(frame, collect, None)
    return editors


def active_editor(frame: int) -> int:
    editors = visible_editors(frame)
    return editors[0] if editors else 0


def type_text(text: str) -> None:
    for ch in text:
        if not ch.isalpha() or not ch.isascii() or not ch.islower():
            raise ValueError(f"keyboard test supports lowercase ASCII letters only: {text!r}")
        tap(ord(ch.upper()))


def main() -> int:
    if not GUI.is_file() or not WORKER.is_file():
        raise SystemExit(f"GUI/worker not found: {GUI}, {WORKER}")
    fixture = pathlib.Path(tempfile.mkdtemp(prefix="rbl-quick-open-"))
    profile = pathlib.Path(tempfile.mkdtemp(prefix="rbl-quick-open-profile-"))
    alpha = fixture / "alpha_target.rbl"
    zeta = fixture / "zeta_target.rbl"
    alpha_text = "func main() {\n    print(\"alpha\")\n}\n"
    zeta_text = "func main() {\n    print(\"zeta\")\n    print(\"zeta again\")\n}\n"
    alpha.write_text(alpha_text, encoding="utf-8", newline="\n")
    zeta.write_text(zeta_text, encoding="utf-8", newline="\n")
    (profile / "ui.ini").write_text(
        "[Setup]\nCompleted=1\n[Workspace]\nRoot=" + fixture.as_posix() + "\n",
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["RBL_STUDIO_CONFIG_DIR"] = str(profile)
    env["RBL_STUDIO_WORKER"] = str(WORKER)
    env["RBL_PYTHON"] = os.sys.executable
    process = subprocess.Popen([str(GUI)], cwd=ROOT, env=env)
    attached_tid = 0
    try:
        frame = wait_for(lambda: window_for(process.pid, "RBL Studio"), timeout=20.0)
        if not frame:
            raise RuntimeError("RBL Studio main frame did not appear")

        editor = wait_for(lambda: active_editor(frame), timeout=15.0)
        if not editor:
            raise RuntimeError("Scintilla editor did not appear")
        time.sleep(1.5)
        if editor_length(editor) != 0:
            raise RuntimeError("new workspace editor is not empty")

        frame_tid = win32process.GetWindowThreadProcessId(frame)[0]
        current_tid = ctypes.windll.kernel32.GetCurrentThreadId()
        ctypes.windll.user32.AttachThreadInput(current_tid, frame_tid, True)
        attached_tid = frame_tid
        key(win32con.VK_MENU)
        time.sleep(0.03)
        try:
            win32gui.SetForegroundWindow(frame)
        except Exception:
            pass
        key(win32con.VK_MENU, win32con.KEYEVENTF_KEYUP)
        win32gui.SetFocus(editor)

        # Ctrl+P opens Quick Open with the search field focused.
        chord(ord("P"))
        dialog = wait_for(lambda: window_for(process.pid, "Quick Open"), timeout=10.0)
        if not dialog:
            raise RuntimeError("Ctrl+P did not open Quick Open")
        search, listbox = wait_for(lambda: children(dialog) if all(children(dialog)) else None, timeout=5.0) or (0, 0)
        if not search or not listbox:
            raise RuntimeError("Quick Open search/list controls missing")
        time.sleep(0.2)
        focus = win32gui.GetFocus()
        if not focus or win32gui.GetClassName(focus) != "Edit":
            raise RuntimeError(f"Quick Open search field did not receive focus: {focus}")

        # Wait for the workspace index, then filter by typing; both target files match.
        if not wait_for(lambda: list_count(listbox) == 2, timeout=15.0):
            raise RuntimeError(f"initial Quick Open index expected 2 files, got {list_count(listbox)}")
        if win32gui.GetForegroundWindow() != dialog:
            raise RuntimeError(f"Quick Open dialog is not foreground: {win32gui.GetWindowText(win32gui.GetForegroundWindow())!r}")
        type_text("target")
        if not wait_for(
            lambda: win32gui.SendMessage(search, 0x000E, 0, 0) == 6 and list_count(listbox) == 2,
            timeout=10.0,
        ):
            raise RuntimeError(
                f"expected 2 filtered results, got {list_count(listbox)} "
                f"(search length {win32gui.SendMessage(search, 0x000E, 0, 0)})"
            )
        if list_selection(listbox) != 0:
            raise RuntimeError("Quick Open initial selection is not the first result")

        # Down/Up navigation is handled by the dialog char hook.
        tap(win32con.VK_DOWN, extended=True)
        if not wait_for(lambda: list_selection(listbox) == 1, timeout=2.0):
            raise RuntimeError(f"Down arrow did not move selection to 1: {list_selection(listbox)}")
        tap(win32con.VK_UP, extended=True)
        if not wait_for(lambda: list_selection(listbox) == 0, timeout=2.0):
            raise RuntimeError(f"Up arrow did not move selection back to 0: {list_selection(listbox)}")

        # Enter opens the selected file and closes the dialog.
        tap(win32con.VK_RETURN)
        if not wait_for(lambda: not win32gui.IsWindow(dialog), timeout=5.0):
            raise RuntimeError("Enter did not close Quick Open")
        expected_length = len(alpha_text.encode("utf-8"))
        if not wait_for(
            lambda: bool(active_editor(frame)) and editor_length(active_editor(frame)) == expected_length,
            timeout=10.0,
        ):
            raise RuntimeError(f"selected file did not open (length {editor_length(editor)} != {expected_length})")
        editor = active_editor(frame)

        # Reopen, filter to zeta (one result), then Esc cancels without opening.
        win32gui.SetFocus(editor)
        chord(ord("P"))
        dialog = wait_for(lambda: window_for(process.pid, "Quick Open"), timeout=10.0)
        if not dialog:
            raise RuntimeError("second Ctrl+P did not open Quick Open")
        search, listbox = wait_for(lambda: children(dialog) if all(children(dialog)) else None, timeout=5.0) or (0, 0)
        if not search or not listbox:
            raise RuntimeError("second Quick Open controls missing")
        time.sleep(0.2)
        if win32gui.GetForegroundWindow() != dialog:
            raise RuntimeError("second Quick Open dialog did not receive foreground focus")
        type_text("zeta")
        if not wait_for(lambda: list_count(listbox) == 1, timeout=10.0):
            raise RuntimeError(f"expected 1 zeta result, got {list_count(listbox)}")
        tap(win32con.VK_ESCAPE)
        if not wait_for(lambda: not win32gui.IsWindow(dialog), timeout=5.0):
            raise RuntimeError("Esc did not close Quick Open")
        time.sleep(0.3)
        if editor_length(editor) != expected_length:
            raise RuntimeError("Esc unexpectedly opened a different document")

        # Close the main window cleanly.
        win32gui.PostMessage(frame, win32con.WM_CLOSE, 0, 0)
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            raise RuntimeError("GUI did not exit after WM_CLOSE")
        print(
            "Quick Open keyboard-only: PASS "
            "(Ctrl+P, typed filter, Down/Up selection, Enter open, Esc cancel)",
            flush=True,
        )
        return 0
    finally:
        if attached_tid:
            ctypes.windll.user32.AttachThreadInput(
                ctypes.windll.kernel32.GetCurrentThreadId(),
                attached_tid,
                False,
            )
        if process.poll() is None:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(fixture, ignore_errors=True)
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
