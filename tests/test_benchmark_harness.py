#!/usr/bin/env python3
"""Regression tests for benchmark build-path and CPU-affinity handling."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
sys.path.insert(0, str(ROOT / "tools"))

import compare_all  # noqa: E402
import compiler_perf  # noqa: E402
import rbltool  # noqa: E402


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="rbl-benchmark-test-") as temp:
        temp_root = Path(temp)
        built: dict[str, Path] = {}

        def fake_build(source: Path, _settings: dict):
            executable = temp_root / source.stem
            executable.write_bytes(b"benchmark executable placeholder")
            built[source.stem] = executable
            return 0, "", str(executable)

        with mock.patch.object(rbltool, "build", side_effect=fake_build):
            actual = compare_all.build_rbl()

        expected_names = {source.stem for source in compare_all.RBL_SRCS.values()}
        if set(actual) != set(compare_all.RBL_SRCS):
            raise AssertionError(f"unexpected benchmark names: {set(actual)}")
        for name, executable in actual.items():
            source_stem = compare_all.RBL_SRCS[name].stem
            if executable.resolve() != built[source_stem].resolve() or not executable.is_file():
                raise AssertionError(f"{name} did not use the executable path returned by rbltool.build")
        if set(built) != expected_names:
            raise AssertionError(f"not all RBL workloads were built: {set(built)}")

    with mock.patch.object(compare_all.os, "sched_getaffinity", side_effect=AssertionError("implicit affinity query"), create=True):
        if compare_all.pin_current_process(None) is not None:
            raise AssertionError("five-way benchmark unexpectedly pinned a CPU by default")
    with mock.patch.object(compiler_perf.os, "sched_getaffinity", side_effect=AssertionError("implicit affinity query"), create=True):
        if compiler_perf.pin_current_process(None) is not None:
            raise AssertionError("compiler benchmark unexpectedly pinned a CPU by default")

    print("PASS: benchmark uses returned build paths and leaves CPU affinity unchanged by default")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
