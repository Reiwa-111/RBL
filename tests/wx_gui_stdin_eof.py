import os
import pathlib
import subprocess
import tempfile
import shutil
import time
import ctypes
import win32api
import win32con
import win32gui
import win32process

ROOT = pathlib.Path.cwd()
BUILD_DIR = pathlib.Path(os.environ.get("RBL_STUDIO_GUI_BUILD_DIR", ROOT / "build/output/wx-ui-win"))
GUI = pathlib.Path(os.environ.get("RBL_STUDIO_GUI", BUILD_DIR / "rbl-studio-wx.exe"))
WORKER = pathlib.Path(os.environ.get("RBL_STUDIO_WORKER", BUILD_DIR / "rbl-studio-worker.exe"))
FIXTURE = BUILD_DIR / "gui-acceptance/gui-stdin-eof.rbl"
OUTPUT = BUILD_DIR / "gui-acceptance/gui-stdin-eof-output.txt"
ES_READONLY = 0x800


def output_control(frame):
    edits = []

    def collect(hwnd, _):
        if win32gui.GetClassName(hwnd) == "RICHEDIT50W":
            rect = win32gui.GetWindowRect(hwnd)
            edits.append((rect[3] - rect[1], hwnd))

    win32gui.EnumChildWindows(frame, collect, None)
    return max(edits)[1] if edits else 0


def console_readonly(hwnd):
    style = ctypes.windll.user32.GetWindowLongW(hwnd, -16)
    return (style & ES_READONLY) != 0


def caret_to_end(hwnd):
    ctypes.windll.user32.SendMessageW(hwnd, 0xB1, 0xFFFFFFFF, 0xFFFFFFFF)


def insert_text(hwnd, text):
    buf = ctypes.create_unicode_buffer(text)
    user32 = ctypes.windll.user32
    user32.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_void_p]
    user32.SendMessageW(hwnd, 0xC2, 1, ctypes.cast(buf, ctypes.c_void_p))


def focus_console(frame, hwnd):
    tid = win32process.GetWindowThreadProcessId(frame)[0]
    cur = ctypes.windll.kernel32.GetCurrentThreadId()
    ctypes.windll.user32.AttachThreadInput(cur, tid, True)
    try:
        win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
        time.sleep(0.03)
        try:
            win32gui.SetForegroundWindow(frame)
        except Exception:
            pass
        win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
        win32gui.SetFocus(hwnd)
        win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
        win32api.keybd_event(win32con.VK_END, 0, 0, 0)
        win32api.keybd_event(win32con.VK_END, 0, win32con.KEYEVENTF_KEYUP, 0)
        win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
    finally:
        ctypes.windll.user32.AttachThreadInput(cur, tid, False)


def type_text(text):
    for ch in text:
        vk = win32con.VK_OEM_MINUS if ch == "-" else ord(ch.upper())
        win32api.keybd_event(vk, 0, 0, 0)
        win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.02)


def press_ctrl_d():
    win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
    win32api.keybd_event(ord("D"), 0, 0, 0)
    win32api.keybd_event(ord("D"), 0, win32con.KEYEVENTF_KEYUP, 0)
    win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)


def status(pid, frame):
    k = ctypes.windll.kernel32
    u = ctypes.windll.user32
    k.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_uint]
    k.OpenProcess.restype = ctypes.c_void_p
    k.VirtualAllocEx.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint, ctypes.c_uint]
    k.VirtualAllocEx.restype = ctypes.c_void_p
    k.ReadProcessMemory.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
    k.ReadProcessMemory.restype = ctypes.c_int
    k.VirtualFreeEx.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint]
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    u.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
    u.SendMessageW.restype = ctypes.c_ssize_t
    bars = []
    win32gui.EnumChildWindows(frame, lambda h, _: bars.append(h) if win32gui.GetClassName(h) == "msctls_statusbar32" else None, None)
    process = k.OpenProcess(0x0438, False, pid)
    remote = k.VirtualAllocEx(process, None, 512, 0x3000, 4)
    try:
        parts = []
        for part in range(4):
            u.SendMessageW(bars[0], 0x040D, part, remote)
            buf = ctypes.create_string_buffer(512)
            copied = ctypes.c_size_t()
            k.ReadProcessMemory(process, remote, buf, 512, ctypes.byref(copied))
            parts.append(buf.raw.decode("utf-16le", errors="replace").split("\0", 1)[0])
        return parts
    finally:
        k.VirtualFreeEx(process, remote, 0, 0x8000)
        k.CloseHandle(process)


def main():
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.unlink(missing_ok=True)
    FIXTURE.write_text(
        "func main() (\n"
        "    set first = input()\n"
        f"    write_file(\"{OUTPUT.as_posix()}\", first)\n"
        "    set second = input()\n"
        "    print(first)\n"
        ")\n",
        encoding="utf-8",
    )
    profile = pathlib.Path(tempfile.mkdtemp(prefix="rbl-wx-stdin-profile-"))
    (profile / "ui.ini").write_text("[Setup]\nCompleted=1\n", encoding="utf-8")
    env = os.environ.copy()
    env["RBL_STUDIO_CONFIG_DIR"] = str(profile)
    env["RBL_STUDIO_WORKER"] = str(WORKER)
    env["RBL_PYTHON"] = __import__("sys").executable
    process = subprocess.Popen([str(GUI), str(FIXTURE)], cwd=ROOT, env=env)
    try:
        time.sleep(4)
        frames = []
        win32gui.EnumWindows(
            lambda h, _: frames.append(h)
            if win32gui.IsWindowVisible(h)
            and win32process.GetWindowThreadProcessId(h)[1] == process.pid
            and win32gui.GetWindowText(h) == "RBL Studio"
            else None,
            None,
        )
        if not frames:
            raise RuntimeError("main frame missing")
        frame = frames[0]
        output_hwnd = output_control(frame)
        if not output_hwnd:
            raise RuntimeError("console output control missing")
        win32gui.PostMessage(frame, win32con.WM_COMMAND, 6005, 0)
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if status(process.pid, frame)[2] == "Running" and not console_readonly(output_hwnd):
                break
            time.sleep(.05)
        else:
            raise RuntimeError("console stdin did not become editable for Run")
        caret_to_end(output_hwnd)
        before_len = ctypes.windll.user32.SendMessageW(output_hwnd, 0x000E, 0, 0)
        insert_text(output_hwnd, "ordered-line")
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            # Cross-process WM_GETTEXT on RichEdit returns nothing; length
            # growth is the reliable observable for the inserted tail.
            if ctypes.windll.user32.SendMessageW(output_hwnd, 0x000E, 0, 0) >= before_len + len("ordered-line"):
                break
            time.sleep(.05)
        else:
            raise RuntimeError("typed stdin line did not appear in console")
        ctypes.windll.user32.SendMessageW(output_hwnd, 0x0102, 4, 0)  # WM_CHAR Ctrl+D -> EOF
        deadline = time.monotonic() + 20
        final_status = ""
        while time.monotonic() < deadline:
            final_status = status(process.pid, frame)[2]
            if final_status.startswith("Exit code 1"):
                break
            time.sleep(.05)
        if final_status != "Exit code 1":
            raise RuntimeError(f"child did not finish after EOF: {final_status}")
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != "ordered-line":
            raise RuntimeError("queued stdin line was not delivered before EOF")
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and not console_readonly(output_hwnd):
            time.sleep(.05)
        if not console_readonly(output_hwnd):
            raise RuntimeError("console stdin remained editable after EOF")
        print("wx GUI stdin line + immediate EOF ordering: PASS", flush=True)
    finally:
        if process.poll() is None:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        shutil.rmtree(profile, ignore_errors=True)
        OUTPUT.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
