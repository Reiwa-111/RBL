#!/usr/bin/env bash
# Live Linux/X11 regression for saving again after an ENOSPC failure.
# Requires unshare/user namespaces, mount, xdotool, Python 3 and an X11 display.
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
BUILD_DIR="${RBL_STUDIO_GUI_BUILD_DIR:-$ROOT/build/output/wx-ui-linux}"
for required in rbl-studio-wx rbl-studio-worker; do
    [[ -x "$BUILD_DIR/$required" ]] || { echo "Missing $BUILD_DIR/$required" >&2; exit 1; }
done
for command in unshare mount xdotool python3; do
    command -v "$command" >/dev/null 2>&1 || { echo "Missing command: $command" >&2; exit 1; }
done
[[ -n "${DISPLAY:-}" ]] || { echo "An active X11 DISPLAY is required." >&2; exit 1; }

TMP_BASE="$(mktemp -d "${TMPDIR:-/tmp}/rblstudio-enospc.XXXXXX")"
trap 'rm -rf -- "$TMP_BASE"' EXIT
mkdir -p "$TMP_BASE/mnt" "$TMP_BASE/profile"
cat >"$TMP_BASE/profile/ui.ini" <<EOF
[Setup]
Completed=1
[Workspace]
Root=$TMP_BASE/mnt
EOF
export RBL_ENOSPC_ROOT="$ROOT"
export RBL_ENOSPC_BUILD="$BUILD_DIR"
export RBL_ENOSPC_TMP="$TMP_BASE"

unshare --user --map-root-user --mount bash -s <<'INNER'
set -euo pipefail
ROOT="$RBL_ENOSPC_ROOT"
BUILD_DIR="$RBL_ENOSPC_BUILD"
TMP_BASE="$RBL_ENOSPC_TMP"
MNT="$TMP_BASE/mnt"
PROFILE="$TMP_BASE/profile"
GUI_LOG="$TMP_BASE/gui.log"
ORIGINAL="$TMP_BASE/original.bin"

mount --make-rprivate /
mount -t tmpfs -o size=64k tmpfs "$MNT"
python3 - "$MNT" "$ORIGINAL" <<'PY'
from pathlib import Path
import sys

directory = Path(sys.argv[1])
target = directory / "target.rbl"
lines = ["func main() ("]
lines.extend(f'    print("line {index:04d}")' for index in range(360))
lines.append(")")
original = ("\n".join(lines) + "\n").encode("utf-8")
target.write_bytes(original)
Path(sys.argv[2]).write_bytes(original)
filler_bytes = max(0, 64 * 1024 - len(original) - 4096)
(directory / "filler.bin").write_bytes(b"x" * filler_bytes)
print(f"Fixture: {len(original)} bytes; filler: {filler_bytes} bytes")
PY

export DISPLAY GDK_BACKEND=x11 NO_AT_BRIDGE=1
export RBL_STUDIO_ROOT="$ROOT"
export RBL_STUDIO_WORKER="$BUILD_DIR/rbl-studio-worker"
export RBL_STUDIO_CONFIG_DIR="$PROFILE"
export RBL_PYTHON="$(command -v python3)"
export LD_LIBRARY_PATH="$BUILD_DIR/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

GUI_PID=""
cleanup_inner() {
    if [[ -n "$GUI_PID" ]] && kill -0 "$GUI_PID" 2>/dev/null; then
        kill "$GUI_PID" 2>/dev/null || true
        for _ in $(seq 1 50); do
            kill -0 "$GUI_PID" 2>/dev/null || break
            sleep 0.1
        done
        kill -9 "$GUI_PID" 2>/dev/null || true
    fi
    if [[ -n "$GUI_PID" ]]; then wait "$GUI_PID" 2>/dev/null || true; fi
    umount "$MNT" 2>/dev/null || true
}
trap cleanup_inner EXIT

wait_window() {
    local pattern="$1" wid=""
    for _ in $(seq 1 150); do
        wid="$(xdotool search --onlyvisible --name "$pattern" 2>/dev/null | head -n 1 || true)"
        [[ -z "$wid" ]] || { printf '%s' "$wid"; return 0; }
        sleep 0.2
    done
    return 1
}

"$BUILD_DIR/rbl-studio-wx" "$MNT/target.rbl" >"$GUI_LOG" 2>&1 &
GUI_PID=$!
WID="$(wait_window '^RBL Studio$')" || { cat "$GUI_LOG" >&2 || true; exit 1; }
xdotool windowactivate --sync "$WID"
sleep 0.3
xdotool mousemove --window "$WID" 80 122 click --repeat 2 --delay 120 1
sleep 1
xdotool mousemove --window "$WID" 600 150 click 1
xdotool key --clearmodifiers ctrl+End
xdotool type --delay 25 '// enospc-retry-regression'
sleep 0.3
xdotool mousemove --window "$WID" 126 40 click 1

FAILED_DIALOG="$(wait_window '^Save failed$')" || {
    cat "$GUI_LOG" >&2 || true
    echo "Expected first Save failed dialog was not shown." >&2
    exit 1
}
echo "First save failed as expected: $(xdotool getwindowname "$FAILED_DIALOG")"
python3 - "$MNT" "$ORIGINAL" <<'PY'
from pathlib import Path
import sys

directory = Path(sys.argv[1])
if (directory / "target.rbl").read_bytes() != Path(sys.argv[2]).read_bytes():
    raise SystemExit("The failed save modified the original file.")
PY

xdotool key --clearmodifiers Return
for _ in $(seq 1 50); do
    xdotool search --onlyvisible --name '^Save failed$' >/dev/null 2>&1 || break
    sleep 0.1
done
if xdotool search --onlyvisible --name '^Save failed$' >/dev/null 2>&1; then
    echo "The first Save failed dialog did not close." >&2
    exit 1
fi
rm -f -- "$MNT/filler.bin"
xdotool windowactivate --sync "$WID"
sleep 0.3
xdotool mousemove --window "$WID" 126 40 click 1

python3 - "$MNT" "$ORIGINAL" <<'PY'
from pathlib import Path
import sys
import time

directory = Path(sys.argv[1])
expected = Path(sys.argv[2]).read_bytes() + b"// enospc-retry-regression"
target = directory / "target.rbl"
deadline = time.monotonic() + 10
actual = target.read_bytes()
while time.monotonic() < deadline and actual != expected:
    time.sleep(0.1)
    actual = target.read_bytes()
if actual != expected:
    differences = [
        (index, actual[index], expected[index])
        for index in range(min(len(actual), len(expected)))
        if actual[index] != expected[index]
    ]
    raise SystemExit(
        f"Retry save mismatch: actual={len(actual)}, expected={len(expected)}, "
        f"first differences={differences[:32]}"
    )
entries = sorted(path.name for path in directory.iterdir())
if entries != ["target.rbl"]:
    raise SystemExit(f"Unexpected files remain after retry: {entries}")
print(f"ENOSPC retry byte-for-byte PASS ({len(expected)} bytes)")
PY

echo "GUI log tail:"
tail -n 5 "$GUI_LOG" || true
echo "ENOSPC_LIVE_ACCEPTANCE=PASS"
INNER
