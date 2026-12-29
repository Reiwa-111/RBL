#!/usr/bin/env python3
"""Verify GUI worker startup and repair of stale saved worker paths."""

from __future__ import annotations

import configparser
import os
import pathlib
import shutil
import subprocess
import tempfile
import time

import psutil
import win32con
import win32gui
import win32process

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "RBLStudio.cmd"


def launcher_payload() -> tuple[pathlib.Path, pathlib.Path]:
    pointer = ROOT / "build/output/wx-ui-current-win.path"
    if pointer.is_file():
        value = pointer.read_text(encoding="utf-8-sig").strip()
        build_dir = pathlib.Path(value)
        if not build_dir.is_absolute():
            build_dir = ROOT / build_dir
        gui = build_dir / "rbl-studio-wx.exe"
        worker = build_dir / "rbl-studio-worker.exe"
        if gui.is_file() and worker.is_file():
            return gui, worker
    fallback = ROOT / "bin/win-x86_64/studio"
    return fallback / "rbl-studio-wx.exe", fallback / "rbl-studio-worker.exe"


def main() -> int:
    expected_gui, expected_worker = launcher_payload()
    if not LAUNCHER.is_file():
        raise RuntimeError(f"launcher not found: {LAUNCHER}")
    if not expected_gui.is_file():
        raise RuntimeError(f"GUI not found: {expected_gui}")
    if not expected_worker.is_file():
        raise RuntimeError(f"worker not found: {expected_worker}")

    profile = pathlib.Path(tempfile.mkdtemp(prefix="rbl-wx-worker-startup-"))
    stale_worker = ROOT / "build/output/wx-ui-win-0.8.1/rbl-studio-worker.exe"
    if stale_worker.is_file():
        raise RuntimeError(f"stale-path fixture unexpectedly exists: {stale_worker}")
    (profile / "ui.ini").write_text(
        "[Setup]\nCompleted=1\nWorkerPath="
        + str(stale_worker)
        + "\n[Workspace]\nRoot="
        + ROOT.as_posix()
        + "\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    env["RBL_STUDIO_CONFIG_DIR"] = str(profile)
    env.pop("RBL_STUDIO_WORKER", None)
    env["RBL_PYTHON"] = str(
        ROOT / "runtime/python/python.exe"
        if os.name == "nt"
        else ROOT / "runtime/python/bin/python3"
    )
    process: subprocess.Popen[bytes] | None = None
    frame = 0
    try:
        process = subprocess.Popen(
            [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c", str(LAUNCHER)],
            cwd=ROOT,
            env=env,
        )
        deadline = time.monotonic() + 15
        gui_process: psutil.Process | None = None
        workers: list[psutil.Process] = []
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError(f"GUI exited early with code {process.returncode}")
            try:
                children = psutil.Process(process.pid).children(recursive=True)
            except psutil.NoSuchProcess:
                children = []
            gui_matches = [
                child
                for child in children
                if child.name().lower() == "rbl-studio-wx.exe"
            ]
            workers = [
                child
                for child in children
                if child.name().lower() == "rbl-studio-worker.exe"
            ]
            if gui_matches and workers:
                gui_process = gui_matches[0]
                break
            time.sleep(0.1)
        if gui_process is None or len(workers) != 1:
            raise RuntimeError(
                "expected one GUI and one worker after launcher startup, "
                f"got GUI={gui_process is not None}, workers={[w.pid for w in workers]}"
            )
        actual_worker = pathlib.Path(workers[0].exe())
        if actual_worker != expected_worker:
            raise RuntimeError(
                f"launcher started the wrong worker: expected {expected_worker}, got {actual_worker}"
            )

        windows: list[int] = []
        win32gui.EnumWindows(
            lambda hwnd, _: (
                windows.append(hwnd)
                if win32gui.IsWindowVisible(hwnd)
                and win32process.GetWindowThreadProcessId(hwnd)[1] == gui_process.pid
                and win32gui.GetWindowText(hwnd) == "RBL Studio"
                else None
            ),
            None,
        )
        if not windows:
            raise RuntimeError("RBL Studio main window was not found")
        frame = windows[0]

        parser = configparser.ConfigParser()
        parser.read(profile / "ui.ini", encoding="utf-8")
        saved_worker = pathlib.Path(parser.get("Setup", "WorkerPath", fallback=""))
        if saved_worker != expected_worker:
            raise RuntimeError(
                "stale WorkerPath was not repaired: "
                f"expected {expected_worker}, got {saved_worker}"
            )
        print(
            "RBLStudio.cmd selected the current matching GUI/worker pair: PASS",
            flush=True,
        )
        print("worker startup with stale saved path: PASS", flush=True)
        print("stale WorkerPath repaired and persisted: PASS", flush=True)

        return 0
    finally:
        if process is not None and process.poll() is None:
            if frame and win32gui.IsWindow(frame):
                win32gui.PostMessage(frame, win32con.WM_CLOSE, 0, 0)
                try:
                    process.wait(timeout=10)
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


if __name__ == "__main__":
    raise SystemExit(main())
