#!/usr/bin/env python3
"""Verify GUI handling of request-scoped output_truncated worker events.

The synthetic worker exercises the GUI protocol consumer only. The real
worker's output-loss accounting and recovery are covered separately by
tests/studio_worker_backpressure.py.
"""

from __future__ import annotations

import configparser
import ctypes
import os
import pathlib
import shutil
import subprocess
import tempfile
import time

import win32con
import win32gui
import win32process

ROOT = pathlib.Path(__file__).resolve().parents[1]
GUI = pathlib.Path(
    os.environ.get("RBL_STUDIO_GUI", ROOT / "bin/win-x86_64/studio/rbl-studio-wx.exe")
)
RUN_COMMAND = 6005
EXPECTED_WARNING = (
    "[backend warning: output was truncated under UI backpressure "
    "(7 frames, 8192 bytes discarded).]"
)

STUB_C = r"""#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long long number_field(const char *line, const char *name, long long fallback) {
    char key[80];
    if (snprintf(key, sizeof(key), "\"%s\"", name) >= (int)sizeof(key)) return fallback;
    const char *p = strstr(line, key);
    if (!p || !(p = strchr(p, ':'))) return fallback;
    do { ++p; } while (isspace((unsigned char)*p));
    char *end = NULL;
    const long long value = strtoll(p, &end, 10);
    return end == p ? fallback : value;
}

static int string_field_is(const char *line, const char *name, const char *value) {
    char key[80];
    if (snprintf(key, sizeof(key), "\"%s\"", name) >= (int)sizeof(key)) return 0;
    const char *p = strstr(line, key);
    if (!p || !(p = strchr(p, ':'))) return 0;
    do { ++p; } while (isspace((unsigned char)*p));
    if (*p++ != '"') return 0;
    const size_t n = strlen(value);
    return strncmp(p, value, n) == 0 && p[n] == '"';
}

int main(void) {
    char line[65536];
    int runs = 0;
    puts("{\"event\":\"worker_started\"}");
    fflush(stdout);
    while (fgets(line, sizeof(line), stdin)) {
        if (string_field_is(line, "command", "initialize")) {
            puts("{\"event\":\"ready\"}");
            fflush(stdout);
        } else if (string_field_is(line, "command", "start")) {
            const long long request_id = number_field(line, "request_id", -1);
            if (request_id < 0) return 20;
            ++runs;
            printf("{\"event\":\"started\",\"request_id\":%lld,\"label\":\"GUI acceptance\"}\n", request_id);
            if (runs == 1) {
                printf("{\"event\":\"output_truncated\",\"request_id\":900001,\"dropped_frames\":99,\"dropped_bytes\":99999}\n");
                printf("{\"event\":\"output_truncated\",\"request_id\":%lld,\"dropped_frames\":7,\"dropped_bytes\":8192}\n", request_id);
            } else {
                printf("{\"event\":\"output\",\"request_id\":%lld,\"stderr\":false,\"text\":\"GUI_NORMAL_OUTPUT_OK\\n\"}\n", request_id);
            }
            printf("{\"event\":\"finished\",\"request_id\":%lld,\"exit_code\":0}\n", request_id);
            fflush(stdout);
        } else if (string_field_is(line, "command", "shutdown")) {
            puts("{\"event\":\"bye\"}");
            fflush(stdout);
            return 0;
        }
    }
    return 0;
}
"""


class CharRange(ctypes.Structure):
    _fields_ = [("cp_min", ctypes.c_long), ("cp_max", ctypes.c_long)]


class TextRangeW(ctypes.Structure):
    _fields_ = [("chrg", CharRange), ("text", ctypes.c_void_p)]


def find_main_frame(pid: int) -> int:
    frames: list[int] = []
    win32gui.EnumWindows(
        lambda hwnd, _: (
            frames.append(hwnd)
            if win32gui.IsWindowVisible(hwnd)
            and win32process.GetWindowThreadProcessId(hwnd)[1] == pid
            and win32gui.GetWindowText(hwnd) == "RBL Studio"
            else None
        ),
        None,
    )
    return frames[0] if frames else 0


def output_control(frame: int) -> int:
    controls: list[tuple[int, int]] = []

    def collect(hwnd: int, _data: object) -> None:
        if win32gui.GetClassName(hwnd) == "RICHEDIT50W":
            rect = win32gui.GetWindowRect(hwnd)
            controls.append((rect[3] - rect[1], hwnd))

    win32gui.EnumChildWindows(frame, collect, None)
    return max(controls)[1] if controls else 0


def status_parts(pid: int, frame: int) -> list[str]:
    kernel32 = ctypes.windll.kernel32
    user32 = ctypes.windll.user32
    kernel32.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_uint]
    kernel32.OpenProcess.restype = ctypes.c_void_p
    kernel32.VirtualAllocEx.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_uint,
        ctypes.c_uint,
    ]
    kernel32.VirtualAllocEx.restype = ctypes.c_void_p
    kernel32.ReadProcessMemory.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_size_t),
    ]
    kernel32.ReadProcessMemory.restype = ctypes.c_int
    kernel32.VirtualFreeEx.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_uint,
    ]
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    user32.SendMessageW.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint,
        ctypes.c_size_t,
        ctypes.c_ssize_t,
    ]
    user32.SendMessageW.restype = ctypes.c_ssize_t
    bars: list[int] = []
    win32gui.EnumChildWindows(
        frame,
        lambda hwnd, _: (
            bars.append(hwnd)
            if win32gui.GetClassName(hwnd) == "msctls_statusbar32"
            else None
        ),
        None,
    )
    if not bars:
        raise RuntimeError("native status bar was not found")
    handle = kernel32.OpenProcess(0x0438, False, pid)
    if not handle:
        raise ctypes.WinError()
    remote = kernel32.VirtualAllocEx(handle, None, 512, 0x3000, 0x04)
    if not remote:
        kernel32.CloseHandle(handle)
        raise ctypes.WinError()
    try:
        values: list[str] = []
        for part in range(4):
            user32.SendMessageW(bars[0], 0x040D, part, remote)  # SB_GETTEXTW
            data = ctypes.create_string_buffer(512)
            copied = ctypes.c_size_t()
            if not kernel32.ReadProcessMemory(
                handle, remote, data, 512, ctypes.byref(copied)
            ):
                raise ctypes.WinError()
            values.append(
                data.raw.decode("utf-16le", errors="replace").split("\0", 1)[0]
            )
        return values
    finally:
        kernel32.VirtualFreeEx(handle, remote, 0, 0x8000)
        kernel32.CloseHandle(handle)


def console_tail(pid: int, hwnd: int, max_chars: int = 12000) -> str:
    kernel32 = ctypes.windll.kernel32
    user32 = ctypes.windll.user32
    kernel32.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_uint]
    kernel32.OpenProcess.restype = ctypes.c_void_p
    kernel32.VirtualAllocEx.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_uint,
        ctypes.c_uint,
    ]
    kernel32.VirtualAllocEx.restype = ctypes.c_void_p
    kernel32.WriteProcessMemory.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_size_t),
    ]
    kernel32.WriteProcessMemory.restype = ctypes.c_int
    kernel32.ReadProcessMemory.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_size_t),
    ]
    kernel32.ReadProcessMemory.restype = ctypes.c_int
    kernel32.VirtualFreeEx.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_uint,
    ]
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    user32.SendMessageW.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint,
        ctypes.c_size_t,
        ctypes.c_ssize_t,
    ]
    user32.SendMessageW.restype = ctypes.c_ssize_t

    length = int(user32.SendMessageW(hwnd, 0x000E, 0, 0))  # WM_GETTEXTLENGTH
    start = max(0, length - max_chars)
    count = length - start
    handle = kernel32.OpenProcess(0x0438, False, pid)
    if not handle:
        raise ctypes.WinError()
    remote_text = kernel32.VirtualAllocEx(handle, None, (count + 1) * 2, 0x3000, 0x04)
    remote_range = kernel32.VirtualAllocEx(
        handle, None, ctypes.sizeof(TextRangeW), 0x3000, 0x04
    )
    if not remote_text or not remote_range:
        if remote_text:
            kernel32.VirtualFreeEx(handle, remote_text, 0, 0x8000)
        if remote_range:
            kernel32.VirtualFreeEx(handle, remote_range, 0, 0x8000)
        kernel32.CloseHandle(handle)
        raise ctypes.WinError()
    try:
        request = TextRangeW(CharRange(start, length), remote_text)
        request_data = ctypes.string_at(ctypes.byref(request), ctypes.sizeof(request))
        request_bytes = ctypes.create_string_buffer(request_data, len(request_data))
        written = ctypes.c_size_t()
        if not kernel32.WriteProcessMemory(
            handle,
            remote_range,
            request_bytes,
            len(request_data),
            ctypes.byref(written),
        ):
            raise ctypes.WinError()
        copied_chars = user32.SendMessageW(
            hwnd, 0x044B, 0, remote_range
        )  # EM_GETTEXTRANGE
        if copied_chars <= 0 and count:
            raise RuntimeError("RichEdit EM_GETTEXTRANGE returned no text")
        data = ctypes.create_string_buffer((count + 1) * 2)
        copied = ctypes.c_size_t()
        if not kernel32.ReadProcessMemory(
            handle, remote_text, data, (count + 1) * 2, ctypes.byref(copied)
        ):
            raise ctypes.WinError()
        return (
            data.raw[: copied.value]
            .decode("utf-16le", errors="replace")
            .split("\0", 1)[0]
        )
    finally:
        kernel32.VirtualFreeEx(handle, remote_range, 0, 0x8000)
        kernel32.VirtualFreeEx(handle, remote_text, 0, 0x8000)
        kernel32.CloseHandle(handle)


def build_stub(work: pathlib.Path) -> pathlib.Path:
    source = work / "output-truncation-worker.c"
    executable = work / "output-truncation-worker.exe"
    source.write_text(STUB_C, encoding="utf-8")
    candidates = [
        os.environ.get("RBL_MINGW_GCC"),
        shutil.which("gcc"),
        r"C:\msys64\ucrt64\bin\gcc.exe",
    ]
    compiler = next(
        (
            pathlib.Path(item)
            for item in candidates
            if item and pathlib.Path(item).is_file()
        ),
        None,
    )
    if compiler is None:
        raise RuntimeError(
            "GCC not found; set RBL_MINGW_GCC to a native Windows GCC executable"
        )
    compiler_env = os.environ.copy()
    # GCC's frontend is a child executable with MSYS2 DLL dependencies. The
    # normal build script prepends this directory before invoking GCC.
    compiler_env["PATH"] = (
        str(compiler.parent) + os.pathsep + compiler_env.get("PATH", "")
    )
    result = subprocess.run(
        [str(compiler), "-std=c11", "-O2", str(source), "-o", str(executable)],
        cwd=work,
        env=compiler_env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(
            f"could not build synthetic worker:\n{result.stdout}\n{result.stderr}"
        )
    return executable


def wait_until(predicate, timeout: float, description: str) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.05)
    raise RuntimeError(f"timed out waiting for {description}")


def main() -> int:
    if os.name != "nt":
        raise SystemExit("Windows GUI test only")
    if not GUI.is_file():
        raise RuntimeError(f"installed GUI not found: {GUI}")
    build_output = ROOT / "build/output"
    build_output.mkdir(parents=True, exist_ok=True)
    work = pathlib.Path(
        tempfile.mkdtemp(prefix="wx-output-truncation-", dir=build_output)
    )
    profile = pathlib.Path(tempfile.mkdtemp(prefix="rbl-wx-truncation-profile-"))
    process: subprocess.Popen[bytes] | None = None
    frame = 0
    try:
        worker = build_stub(work)
        source = work / "output-truncation.rbl"
        source.write_text('func main() (\n    print("fixture")\n)\n', encoding="utf-8")
        stale_worker = ROOT / "build/output/wx-ui-win-0.8.1/rbl-studio-worker.exe"
        (profile / "ui.ini").write_text(
            "[Setup]\nCompleted=1\nWorkerPath=" + str(stale_worker) + "\n",
            encoding="utf-8",
        )
        env = os.environ.copy()
        env["RBL_STUDIO_CONFIG_DIR"] = str(profile)
        env["RBL_STUDIO_WORKER"] = str(worker)
        env["RBL_PYTHON"] = __import__("sys").executable
        process = subprocess.Popen([str(GUI), str(source)], cwd=ROOT, env=env)
        wait_until(lambda: bool(find_main_frame(process.pid)), 15, "main GUI frame")
        frame = find_main_frame(process.pid)
        console = output_control(frame)
        if not console:
            raise RuntimeError("RichEdit console control was not found")
        wait_until(
            lambda: status_parts(process.pid, frame)[2] == "Ready",
            15,
            "worker ready status",
        )

        win32gui.PostMessage(frame, win32con.WM_COMMAND, RUN_COMMAND, 0)
        wait_until(
            lambda: (
                status_parts(process.pid, frame)[2] == "Output truncated"
                and console_tail(process.pid, console).count("[process exited: 0]") >= 1
            ),
            20,
            "first task truncation warning and completion",
        )
        first_output = console_tail(process.pid, console)
        if first_output.count("[backend warning: output was truncated") != 1:
            raise RuntimeError("expected exactly one visible output-truncation warning")
        if EXPECTED_WARNING not in first_output:
            raise RuntimeError(
                "visible warning did not contain the exact discarded frame/byte totals"
            )
        if "99 frames" in first_output or "99999 bytes" in first_output:
            raise RuntimeError(
                "GUI displayed a truncation event with a mismatched request_id"
            )
        print(
            "matching request_id: warning text shows 7 frames / 8192 bytes; stale request ignored: PASS"
        )
        print("status after Finished: Output truncated: PASS")

        win32gui.PostMessage(frame, win32con.WM_COMMAND, RUN_COMMAND, 0)
        wait_until(
            lambda: (
                status_parts(process.pid, frame)[2] == "Finished"
                and console_tail(process.pid, console).count("[process exited: 0]") >= 2
            ),
            20,
            "second normal task completion",
        )
        second_output = console_tail(process.pid, console)
        if second_output.count("[backend warning: output was truncated") > 1:
            raise RuntimeError(
                "normal-output task produced an extra truncation warning"
            )
        if "GUI_NORMAL_OUTPUT_OK" not in second_output:
            raise RuntimeError("normal-output task output was not displayed")
        persisted = configparser.ConfigParser()
        persisted.read(profile / "ui.ini", encoding="utf-8")
        configured_worker = persisted.get("Setup", "WorkerPath", fallback="")
        if pathlib.Path(configured_worker) != worker:
            raise RuntimeError(
                "the stale saved worker path was not repaired to the valid launcher worker"
            )
        print("stale saved WorkerPath repaired and persisted: PASS")
        print(
            "normal task: Finished, normal output visible, no additional warning: PASS"
        )
        print("GUI output_truncated acceptance: PASS")
        return 0
    finally:
        if process is not None and process.poll() is None:
            if frame and win32gui.IsWindow(frame):
                win32gui.PostMessage(frame, win32con.WM_CLOSE, 0, 0)
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    pass
            if process.poll() is None:
                subprocess.run(
                    ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
        shutil.rmtree(profile, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
