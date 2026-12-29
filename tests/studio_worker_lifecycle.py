"""Exercise one complete worker NDJSON lifecycle, including stdin and cancel.

Run after building `rbl-studio-worker`, optionally setting RBL_STUDIO_WORKER
to the exact worker executable to test.
"""

from __future__ import annotations

import json
import os
import queue
import subprocess
import threading
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUEST_ID = "lifecycle-cancel"


def main() -> None:
    suffix = ".exe" if os.name == "nt" else ""
    worker = Path(
        os.environ.get(
            "RBL_STUDIO_WORKER",
            ROOT / "target" / "debug" / f"rbl-studio-worker{suffix}",
        )
    )
    if not worker.is_absolute():
        worker = ROOT / worker
    if not worker.is_file():
        raise SystemExit(f"worker executable not found: {worker}")

    source = (
        'func main() (\n'
        '    print("lifecycle-ready")\n'
        '    set first = input()\n'
        '    print("lifecycle-echo:" + first)\n'
        '    set wait_for_cancel = input()\n'
        '    print("unexpected input:" + wait_for_cancel)\n'
        ')\n'
    )
    process = subprocess.Popen(
        [str(worker)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        bufsize=1,
        start_new_session=(os.name != "nt"),
    )
    lines: queue.Queue[str | None] = queue.Queue()

    def read_events() -> None:
        assert process.stdout is not None
        try:
            for line in process.stdout:
                lines.put(line)
        finally:
            lines.put(None)

    reader = threading.Thread(target=read_events, name="worker-lifecycle-reader", daemon=True)
    reader.start()
    events: list[dict[str, object]] = []

    def send(message: dict[str, object]) -> None:
        if process.poll() is not None:
            stderr = process.stderr.read() if process.stderr else ""
            raise RuntimeError(f"worker exited early ({process.returncode}): {stderr}")
        assert process.stdin is not None
        process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        process.stdin.flush()

    def receive(timeout: float = 15.0) -> dict[str, object]:
        try:
            line = lines.get(timeout=timeout)
        except queue.Empty as error:
            stderr = ""
            if process.stderr is not None:
                process.stderr.flush()
                stderr = process.stderr.read() if process.poll() is not None else ""
            raise TimeoutError(
                f"worker lifecycle timed out after {timeout}s; "
                f"exit={process.poll()}; stderr={stderr}"
            ) from error
        if line is None:
            stderr = process.stderr.read() if process.stderr else ""
            raise RuntimeError(f"worker closed stdout unexpectedly; stderr={stderr}")
        event = json.loads(line)
        if not isinstance(event, dict):
            raise RuntimeError(f"worker emitted a non-object NDJSON frame: {event!r}")
        events.append(event)
        return event

    try:
        started = receive()
        assert started.get("event") == "worker_started", started
        send({"command": "initialize", "root": str(ROOT)})
        ready = receive()
        assert ready.get("event") == "ready" and ready.get("protocol") == 1, ready

        send(
            {
                "command": "start",
                "request_id": REQUEST_ID,
                "task": "run",
                "workspace_root": str(ROOT),
                "source_path": None,
                "is_rbl": True,
                "snapshot": source,
            }
        )

        saw_started = False
        saw_ready_output = False
        while not saw_ready_output:
            event = receive()
            name = event.get("event")
            if name in {"started", "snapshot_created", "output", "finished"}:
                assert event.get("request_id") == REQUEST_ID, event
            if name == "started":
                saw_started = True
            elif name == "output" and "lifecycle-ready" in str(event.get("text", "")):
                saw_ready_output = True
            elif name == "finished":
                raise RuntimeError(f"task finished before the stdin handshake: {event}")
            elif name == "error":
                raise RuntimeError(f"worker rejected lifecycle start: {event}")
        assert saw_started, events

        send({"command": "stdin_line", "request_id": REQUEST_ID, "line": "hello"})
        saw_stdin_accepted = False
        saw_echo = False
        while not (saw_stdin_accepted and saw_echo):
            event = receive()
            name = event.get("event")
            if name in {"stdin_accepted", "output", "finished"}:
                assert event.get("request_id") == REQUEST_ID, event
            if name == "stdin_accepted":
                saw_stdin_accepted = True
            elif name == "output" and "lifecycle-echo:hello" in str(event.get("text", "")):
                saw_echo = True
            elif name == "finished":
                raise RuntimeError(f"task finished before cancellation: {event}")
            elif name == "error":
                raise RuntimeError(f"worker rejected stdin: {event}")

        send({"command": "cancel", "request_id": REQUEST_ID})
        finished = None
        while finished is None:
            event = receive()
            name = event.get("event")
            if name in {"output", "finished"}:
                assert event.get("request_id") == REQUEST_ID, event
            if name == "finished":
                finished = event
            elif name == "error":
                raise RuntimeError(f"worker rejected cancellation: {event}")
        assert finished.get("exit_code") == 130, finished

        send({"command": "shutdown"})
        bye = receive()
        assert bye.get("event") == "bye", bye
        assert process.wait(timeout=10) == 0, process.returncode

        names = [str(event.get("event")) for event in events]
        assert names.index("worker_started") < names.index("ready")
        assert names.index("started") < names.index("output")
        assert names.index("stdin_accepted") < names.index("finished")
        assert names.index("finished") < names.index("bye")
        print(
            "RBL Studio complete NDJSON lifecycle: PASS "
            "(initialize/start/output/stdin/cancel/finished/shutdown/bye)"
        )
    finally:
        if process.poll() is None:
            try:
                if process.stdin is not None and not process.stdin.closed:
                    process.stdin.write(json.dumps({"command": "shutdown"}) + "\n")
                    process.stdin.flush()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)
            except (BrokenPipeError, OSError):
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)
        if process.stdin is not None:
            process.stdin.close()
        if process.stdout is not None:
            process.stdout.close()
        reader.join(timeout=2)


if __name__ == "__main__":
    main()
