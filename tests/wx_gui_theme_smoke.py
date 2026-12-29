#!/usr/bin/env python3
"""Live GUI theme smoke: each UI theme's editor background matches its palette.

Also exercises the keyboard-only find flow (Ctrl+F opens Find, Esc closes it
and returns focus to the editor) on the System theme launch.
"""
import os
import pathlib
import subprocess
import tempfile
import time
import ctypes

import win32api
import win32con
import win32gui
import win32process

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUILD_DIR = pathlib.Path(os.environ.get("RBL_STUDIO_GUI_BUILD_DIR", ROOT / "build" / "output" / "wx-ui-win"))
GUI = pathlib.Path(os.environ.get("RBL_STUDIO_GUI", BUILD_DIR / "rbl-studio-wx.exe"))
WORKER = pathlib.Path(os.environ.get("RBL_STUDIO_WORKER", BUILD_DIR / "rbl-studio-worker.exe"))

SCI_STYLEGETBACK = 2050

EXPECTED = {
    "RBL Dark": (24, 27, 33),
    "RBL Light": (255, 255, 255),
    "Nord": (38, 43, 54),
    "Monokai": (39, 40, 34),
    "High Contrast": (0, 0, 0),
}
SYSTEM_OK = {(24, 27, 33), (255, 255, 255)}


def terminate_tree(pid):
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def key(vk, flags=0):
    win32api.keybd_event(vk, 0, flags, 0)


def tap(vk):
    key(vk)
    time.sleep(0.04)
    key(vk, win32con.KEYEVENTF_KEYUP)
    time.sleep(0.04)


def chord(vk):
    key(win32con.VK_CONTROL)
    key(vk)
    time.sleep(0.05)
    key(vk, win32con.KEYEVENTF_KEYUP)
    key(win32con.VK_CONTROL, win32con.KEYEVENTF_KEYUP)
    time.sleep(0.05)


def frame_for(pid):
    found = []
    def collect(hwnd, _):
        if (win32gui.IsWindowVisible(hwnd)
                and win32process.GetWindowThreadProcessId(hwnd)[1] == pid
                and win32gui.GetWindowText(hwnd) == "RBL Studio"):
            found.append(hwnd)
    win32gui.EnumWindows(collect, None)
    return found[0] if found else 0


def editor_hwnd(frame):
    editors = []
    win32gui.EnumChildWindows(
        frame,
        lambda h, _: editors.append(h) if win32gui.GetClassName(h) == "Scintilla" else None,
        None)
    return editors[0] if editors else 0


def style_back(editor):
    # Editor background is a global Scintilla back colour (no SCI_GETBACK);
    # sample the dominant pixel colour over the client area instead.
    from collections import Counter
    left, top, right, bottom = win32gui.GetClientRect(editor)
    origin = win32gui.ClientToScreen(editor, (left, top))
    dc = win32gui.GetDC(editor)
    votes = Counter()
    try:
        y = top + 4
        while y < bottom - 2:
            x = left + 4
            while x < right - 2:
                try:
                    color = win32gui.GetPixel(dc, x, y)
                except Exception:
                    x += 7
                    continue
                votes[(color & 0xFF, (color >> 8) & 0xFF, (color >> 16) & 0xFF)] += 1
                x += 7
            y += 7
    finally:
        win32gui.ReleaseDC(editor, dc)
    return votes.most_common(1)[0][0] if votes else (0, 0, 0)


def launch(theme, source):
    profile = pathlib.Path(tempfile.mkdtemp(prefix="rbl-wx-theme-profile-"))
    (profile / "ui.ini").write_text(
        "[Setup]\nCompleted=1\n[Appearance]\nTheme=" + theme + "\n", encoding="utf-8")
    env = os.environ.copy()
    env["RBL_STUDIO_CONFIG_DIR"] = str(profile)
    env["RBL_STUDIO_WORKER"] = str(WORKER)
    env["RBL_PYTHON"] = __import__("sys").executable
    process = subprocess.Popen([str(GUI), str(source)], cwd=ROOT, env=env)
    return process, profile


def main():
    if not GUI.is_file() or not WORKER.is_file():
        raise SystemExit(f"Build the wx GUI and worker first: {GUI}")
    fixture = pathlib.Path(tempfile.mkdtemp(prefix="rbl-wx-theme-", dir=BUILD_DIR))
    source = fixture / "theme-smoke.rbl"
    source.write_text('func main() {\n    print("theme")\n}\n', encoding="utf-8")
    failures = []
    for theme, expected in list(EXPECTED.items()) + [("System", None)]:
        process, profile = launch(theme, source)
        try:
            deadline = time.monotonic() + 15
            frame = 0
            while time.monotonic() < deadline and not frame:
                time.sleep(0.2)
                frame = frame_for(process.pid)
            if not frame:
                failures.append(theme)
                print(f"{theme}: FAIL (no frame)", flush=True)
                continue
            time.sleep(1.0)
            editor = editor_hwnd(frame)
            actual = style_back(editor) if editor else None
            ok = actual in SYSTEM_OK if theme == "System" else actual == expected
            print(f"{theme}: back={actual} {'PASS' if ok else 'FAIL'}", flush=True)
            if not ok:
                failures.append(theme)
            if theme == "System" and ok:
                # Keyboard-only find flow: Ctrl+F opens Find, Esc closes it
                # and returns focus to the editor (thread-input attach needed
                # to move focus across processes).
                tid = win32process.GetWindowThreadProcessId(frame)[0]
                cur = ctypes.windll.kernel32.GetCurrentThreadId()
                attached = ctypes.windll.user32.AttachThreadInput(cur, tid, True)
                if not attached:
                    raise OSError(ctypes.get_last_error(), "AttachThreadInput failed")
                try:
                    key(win32con.VK_MENU)
                    time.sleep(0.03)
                    try:
                        win32gui.SetForegroundWindow(frame)
                    except Exception:
                        pass
                    key(win32con.VK_MENU, win32con.KEYEVENTF_KEYUP)
                    if win32gui.GetForegroundWindow() != frame:
                        raise RuntimeError("RBL Studio did not become the foreground window")
                    win32gui.SetFocus(editor)
                    if win32gui.GetFocus() != editor:
                        raise RuntimeError("Scintilla did not receive focus before Ctrl+F")
                    chord(ord("F"))
                    deadline = time.monotonic() + 3.0
                    while time.monotonic() < deadline:
                        focus_after_find = win32gui.GetFocus()
                        if focus_after_find and win32gui.GetClassName(focus_after_find) == "Edit":
                            break
                        time.sleep(0.05)
                    focus_after_find = win32gui.GetFocus()
                    tap(win32con.VK_ESCAPE)
                    deadline = time.monotonic() + 3.0
                    while time.monotonic() < deadline:
                        if win32gui.GetFocus() == editor:
                            break
                        time.sleep(0.05)
                    back = win32gui.GetFocus()
                finally:
                    ctypes.windll.user32.AttachThreadInput(cur, tid, False)
                focus_class = win32gui.GetClassName(focus_after_find) if focus_after_find else ""
                kb_ok = focus_class == "Edit" and back == editor
                print(f"keyboard Ctrl+F/Esc: focus_after_find={focus_class} refocus_editor={back == editor} "
                      f"{'PASS' if kb_ok else 'FAIL'}", flush=True)
                if not kb_ok:
                    failures.append("keyboard-find")
        finally:
            if process.poll() is None:
                terminate_tree(process.pid)
    print(f"theme smoke: {'PASS' if not failures else 'FAIL ' + str(failures)}", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
