# RBL 0.8.2 / 0.8.1 / 0.8.0 — release notes

Last verified: 2026-12-29

## RBL 0.8.2 — published release (2026-12-29)

RBL Studio 0.8.2 was published on 2026-12-29 as [`v0.8.2`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.2)
from the tagged repository source tree. This is a major IDE overhaul based on
the published 0.8.1 baseline: it consolidates the desktop application around
one native frontend, completes key editor and console workflows, hardens the
Rust worker lifecycle and adds compiler fast-path optimizations. Disclosed
technical limitations remain listed below.

### Added

- Find/Replace gains Whole word, Find Regex and In-selection modes; Esc closes
  the Find pane and returns focus to the editor.
- System UI theme (follows the OS theme), bringing the total to six themes
  (RBL Dark, RBL Light, Nord, Monokai, High Contrast and System); reworked
  High Contrast palette; compact mode; block guides.
- Console-native stdin: type at the prompt, Enter sends a line, Ctrl+D sends
  EOF (the separate input strip and Send/EOF buttons are gone). Printed output
  and IDE messages are protected ranges; typed input is unprotected and
  accent-coloured. POSIX protected ranges are a no-op.
- Single smart right-aligned Run/Stop toolbar control; Check, Build, ASM, Tests
  and Bench moved to the Run menu and keep their shortcuts. The toolbar height
  is locked, the bottom status pane is a fixed 21 DIP grouped bar (workspace at
  the left; state, position, encoding and backend at the right), the active tab
  has an accent underline, and Windows uses native dark scrollbars.
- Worker discovery is resilient to obsolete saved paths: the launcher-selected
  worker takes precedence to keep the GUI/worker pair matched; otherwise a valid
  saved path or the worker beside the GUI is used. A stale preference is
  repaired and persisted automatically. `RBLStudio.cmd` prefers the last
  successful build pointer and falls back to the packaged `bin/` runtime.
- Worker startup sweeps stale `rbl-snapshot-safe-*.rbl` snapshots only when the
  per-user lifecycle lock is unowned. Legacy `source-*.rbl` snapshots are left
  untouched because older workers do not participate in that lock protocol.
- 64th direct regression case `tests/cases/error_set_twice_in_helper.rbl`
  (duplicate `set` in a helper is rejected with `already declared`).
- Compiler fast paths: rotated fast loops with
  `break`/`continue`, multi-statement fast functions, leaf inlining of eligible
  single-return integer calls (`int_expr_inlinable`), direct conditional jumps,
  shared noreturn overflow traps, leaf-direct fast-call arguments and a
  hot-local loop register pass. See `benchmarks/RESULTS.md` (2026-12-12).

### Changed

- RBL Studio has one desktop frontend: the native C++20/wxWidgets 3.2 +
  Scintilla application with the Rust worker. The previous Rust desktop
  frontend source tree, its Cargo binary target, optional feature and GUI-only
  dependencies were removed, and the CMD/VBS/SH launchers no longer accept a
  fallback override. Cargo builds only `rbl-studio-worker`; license notices and
  the dependency inventory were updated accordingly.
- `examples/game_of_life.rbl` was restored to valid UTF-8; the compiler corpus
  is now 131 sources (60 examples and 71 compiler-test sources), with 124
  expected positives and 7 expected rejects. The uppercase `.RBL` IDE-search
  fixture is intentionally excluded because it is plain text, not RBL source.
- Version headers, documentation, license notices and the release manifest were
  brought to 0.8.2; the documentation validator reports 104 Markdown files and
  517 relative links, 0 missing targets and 0 bad fragments, with matching EN/RU
  heading hierarchies.

### Fixed

- Stale worker frames from a previous task are ignored by `request_id`, so late
  output, snapshot, stdin or finished events cannot mutate a newer task's state.
- Reopen Closed Tab keeps its entry when the file cannot be opened, and opening
  an already-open file activates its tab without re-reading it from disk
  (identity-checked callers still validate against on-disk metadata).
- An auto-check that becomes due while a task is running is re-armed instead of
  dropped, so edits made during a long task are checked afterwards.
- The Problems list is cleared at the start of every task, including
  non-compiler tasks.
- Find in Files no longer reports a partial trailing line after cancellation.
- The GUI drains worker stderr with the same per-turn budget as stdout, and
  legacy `settings.json` migration caps the file size it reads.
- Collapsing and re-expanding a project folder rescans it so external changes
  appear without reopening the project.
- Tab-artifact clipping is fixed; closing the window detaches the worker cleanly
  (`worker_->Detach()`), resolving the close-path crash.
- Toolbar labels are readable in every theme, and the bottom status pane no
  longer drifts or clips.
- Launching from `RBLStudio.cmd` no longer fails when `ui.ini` contains a worker
  path from an older build directory; the current launcher's worker path is
  used and the stale setting is repaired automatically.

### Verification and disclosed limitations

- `python rbl.py test`: PASS; 64/64 direct RBL regression cases and 63/63
  compiler diagnostics. `python tests/check_corpus.py`: 131 sources, 124
  positive, 124 assembled, 7 expected rejects, 0 failures.
- Windows CTest 16/16; native Windows worker `cargo test` 33/33, including
  cross-process LockFileEx; Windows GNU Clippy `-D warnings`; DPI static checks
  12/12; wx visual consistency 47/47; theme
  smoke 6/6 (all six themes); close probes 6/6 clean exit (idle, saved file,
  unsaved discard, diagnostics, active task cancel and deferred Find in Files).
- Installed Windows `SaveDocument` GUI byte-roundtrip: 30/30, including UTF-8,
  BOM, UTF-16, line endings, hard-link decisions, read-only retry, Save As,
  external-change conflicts and dirty-tab/window close. Installed theme/focus
  smoke passed all six themes and Ctrl+F/Esc; installed worker startup passed
  1/1. Linux CTest passed 15/15, and the live tmpfs ENOSPC retry test passed
  byte-for-byte (8,322 bytes) after confirming the first failed save left the
  original file untouched and successful retry removed all temp artifacts.
- Additional 2026-12-29 verification: WSL Ubuntu 24.04 worker `cargo test`
  35/35 and Clippy `-D warnings` passed; `tests/test_wx_worker_lifecycle.py`
  passed 22/22. Live Windows keyboard-only Quick Open passed
  (`tests/wx_gui_quick_open_keyboard.py`): Ctrl+P, search/filter, Down/Up,
  Enter-open and Esc-cancel.
- Owner disposition: CVE-2026-90801 is closed as a 0.8.2 release blocker by
  accepting residual risk strictly within the supported compiler-generated COFF
  workflow. This is not an upstream fix or a claim that arbitrary ELF input is
  safe; current MSYS2 Binutils inventory and Debian's tracker still list the
  issue. Live DPI, 7,200-second soak and the earlier post-December Linux CTest
  were marked PASS by user confirmation; the additional Linux CTest 15/15 and
  live ENOSPC retry acceptance were independently run in this pass. The
  pristine-VM run remains excluded as infeasible, not marked PASS.
  The two worker P2 implementation findings now have code fixes. Active snapshot
  tasks hold a shared per-user cross-process lifecycle lock; cleanup requires a
  nonblocking exclusive lock and only sweeps the new rbl-snapshot-safe prefix,
  which legacy workers do not match.
  Legacy source-* snapshots are left untouched because older workers do not
  participate in the lock protocol. The worker reports discarded output through
  one request-scoped output_truncated event before Finished, and the GUI displays
  the frame/byte totals. A native Windows Release rebuild replaced the installed
  GUI and worker. Windows CTest passed 16/16; native worker tests passed 33/33,
  including real cross-process LockFileEx contention. Native NDJSON lifecycle,
  backpressure/recovery, shutdown ordering and GUI-worker startup all passed.
  The installed-GUI `tests/wx_gui_output_truncation.py` acceptance also passed:
  a synthetic worker sent a stale and then matching truncation event; UI
  automation confirmed that only the matching event displayed one warning with
  the exact 7-frame/8,192-byte totals, that the warning status survived Finished,
  and that a subsequent normal task completed without another warning. This
  validates the GUI consumer path; real-worker loss accounting and recovery are
  independently covered by the native backpressure stress test.
  `tests/wx_gui_worker_startup.py` also passed through the actual `RBLStudio.cmd`
  with a stale `wx-ui-win-0.8.1` saved path: the matching installed pair started,
  one worker was detected, and the saved path was repaired and persisted.
  RBLStudio.cmd and RBLStudio.vbs both passed launch/argument-forwarding and
  clean-shutdown checks; the VBS launcher was corrected because its old hidden
  window style hid the IDE itself. Pristine-VM acceptance remains excluded as
  infeasible and is not marked PASS. RBL Studio 0.8.2 was published from the
  tagged source tree with disclosed limitations; clean-machine installation
  acceptance and legal sign-off are not claimed.
  File watching remains unavailable in the MSYS2 wxWidgets build
  (`wx/fs_watcher.h` is absent, `wxUSE_FILESYSTEM_WATCHER=0`); collapse-to-rescan
  is the shipped fallback.

The annotated tag `v0.8.2` points to release commit
`683e35e439845e130687493a8ac6565ed9a28489`. The GitHub Release has no manually
attached assets; the tagged repository source tree is the published source
snapshot.

## RBL 0.8.1 — published release (2026-11-17)

RBL Studio 0.8.1 was published on 2026-11-17 as [`v0.8.1`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.1). The
previous `v0.8.0-r2` source snapshot remains unchanged.

### Added

- Native first-run setup and installer wizard in the wxWidgets IDE. It checks
the application root, worker, Python runtime and compiler toolchain, records
per-user setup preferences, supports an explicit source-checkout development
path, and can run the platform user-scope Install / Repair workflow
asynchronously when a complete installer payload is available. The wizard can
also be reopened from Settings.
- Linux native wxWidgets GUI + Rust worker build and shell install path, verified
on Ubuntu 24.04 with system wxWidgets 3.2.4 (`RBL_USE_SYSTEM_WX=1`). GTK 3 and
the host display stack remain host dependencies for this native path.
- Flatpak payload preparation using the Linux app-local CPython runtime and
excluding Windows runtime files and transient Python bytecode from the staged
payload. A local Flatpak bundle was built and installed; sandbox CLI checks
(`version`, `doctor`, `check`, `run`) passed.
- Eight runnable RBL 0.8.x examples under `examples/v081/` and ten bilingual
  tutorials covering f-string formatting, managed strings/containers, diagnostics,
  Runtime ABI, first-run setup, native IDE workflows and Linux/Flatpak scope.
  The original twenty beginner lessons from 0.7.2 were rechecked on 0.8.1.

### Changed

- GitHub release policy is the tagged repository source tree. No separately
assembled ZIP/portable archive, binary release asset or corresponding-source
archive is a release deliverable or publication gate. Third-party notices,
license texts, provenance URLs and hashes remain in the repository; this policy
does not waive obligations that apply when bundled third-party binaries are
redistributed.
- Windows DPI acceptance now includes the user's confirmation that the real
mixed-DPI scenario was tested successfully. The work log separately records
the automated/live two-monitor persistence, floating-pane restoration, saved
layout migration and off-screen recovery checks.

### Verification and disclosed limits

- `python rbl.py test`: PASS; 63/63 direct ASM cases and 63/63 compiler
diagnostics. Windows CTest: 15/15. Linux CTest: 14/14. DPI static tests: 12/12.
- Flatpak payload tests: 6/6. Documentation validation: 103 Markdown files,
538 relative links, no broken links, and matching English/Russian heading
hierarchy.
- The user confirms that the two-hour (7,200-second) Windows resource soak completed successfully. It is marked PASS by user confirmation; raw CSV/verdict and final GUI/worker hashes have not yet been independently re-audited in this workspace. A pristine-VM run is not recorded.
- The Flatpak GUI/display/portal path and Flathub publication are not claimed as
accepted. Native Linux GUI/install verification is scoped to Ubuntu 24.04.
- Binutils 2.47-4 remains listed for CVE-2026-90801; the documented residual-risk
scope is limited to the supported compiler-generated COFF workflow and does not
mean the upstream finding is fixed. The Windows `ReplaceFileW` destination-leaf
race remains documented for 0.9. POSIX existing-target saves fail closed when
atomic exchange is unavailable.
- Third-party notices and provenance are present, but this changelog is not a
formal legal opinion or a blanket clearance to redistribute bundled binaries.

The 0.8.1 release is published. Content, cleanup and regression validation are complete. The two-hour soak is user-confirmed PASS; pristine-VM and interactive Flatpak GUI/portal checks remain unverified. The annotated tag points to the release commit; the main branch also contains this post-publication documentation update.

## RBL 0.8.0 — full release

RBL Studio 0.8.0 is the full 0.8 release of the RBL language, its native
compiler/runtime, and the wxWidgets IDE. The Windows x86-64 payload ships as a
ready-to-run checkout: the project root contains the GUI, the Rust worker,
app-local CPython and the assembler/linker runtime needed to build and run RBL
programs. Run `RBLStudio.cmd` (GUI) or `rbl.cmd` (CLI) directly from the project
root; no separate distribution archive is produced. The same sources build the
Linux x86-64 payload.

**Publication status:** the 0.8.0 checkout was published on 2026-11-15 as the
**`v0.8.0-r2` full release**
(`https://github.com/Reiwa-111/RBL/releases/tag/v0.8.0-r2`). No binary assets are
attached: the source checkout at that tag is the distributable payload. The
older GitHub `v0.8.0` entry published on 2026-11-10 remains the pre-release
placeholder with zero assets and still contains the damaged example; it was not
moved. The acceptance and legal gates that remain open are listed under
[Known limitations and publication gates](#known-limitations-and-publication-gates).

## Distribution layout

The 0.8.0 payload is the repository checkout root. It is a portable application
directory, not an installer database: there is no install manifest, uninstaller
or registry/XDG integration. No separate ZIP/tar.zst release archives are
produced. The earlier packaged archives (Windows 578 files / Linux 5,149 files)
were removed on 2026-11-15 when the distribution model changed; their hashes
remain in the historical audit and verification material.

### Included in the checkout

- `bin/win-x86_64/studio/rbl-studio-wx.exe` — native wxWidgets 3.2 + Scintilla
  IDE, together with the wxWidgets/MinGW runtime DLLs it loads.
- `bin/win-x86_64/studio/rbl-studio-worker.exe` — Rust compiler/tool backend.
- App-local CPython 3.14.10 under `runtime/python`, pruned to the modules the
  RBL backend and regression suite use (~9 MB; optional TLS/SQLite/zstd/decimal/
  XML extensions removed).
- The RBL compiler, runtime and CLI (`rbl`, `rbl.py`, `rbl.cmd`, `RBLStudio.cmd`,
  `RBLStudio.sh`, `RBLStudio.vbs`).
- The assembler/linker closure needed to compile user programs: GNU `as`/`ld`
  from the pinned MinGW-w64 UCRT64 bundle on Windows; Clang integrated assembler
  and LLD on Linux.
- Third-party notices under `THIRD_PARTY_NOTICES.txt` and per-component licences
  under `licenses/`, `runtime/python/licenses/` and `toolchain/*/`.

### Windows quick start

1. Open the repository checkout; there is no archive to extract.
2. Start `RBLStudio.cmd` from the project root (or
   `bin\win-x86_64\studio\rbl-studio-wx.exe` directly).
3. The launcher sets the application root; the GUI finds the worker next to its
   executable and app-local Python under `runtime/python`. No `RBL_*`
   environment variable, Python installation, MSYS2 or compiler is required.

### Linux quick start

The ready-made Linux archive was removed on 2026-11-15 when the distribution
model changed. Build the native payload from the same sources with
`tools/build_wx_ide.sh`, then run:

```bash
./RBLStudio.sh          # GUI
./rbl version           # CLI
```

The native Linux build was produced and audited on Ubuntu 24.04. Its current
ELF floor is GLIBC 2.39 / GLIBCXX 3.4.32 (see `LINUX_ABI_AUDIT.txt`); older
distributions need a rebuild against an older sysroot. The native shell package
uses the host GTK 3/display stack. The Flatpak path supplies GTK through
`org.gnome.Platform` 51.

## Added

- Bounded f-string format specifications with fill, alignment, minimum width,
  floating-point precision and explicit integer/float/string conversion types.
  The supported grammar and bounds are defined in the
  [syntax reference](reference/syntax.md).
- Source diagnostics with file, line, column, compiler-stage labels, source
  excerpts and caret positioning across lexing, parsing, semantic validation and
  code generation.
- Runtime-managed dynamic-string lifetime integrated with the conservative
  non-moving collector for strings and containers. Native C borrowing limits and
  collector boundaries are documented explicitly.
- Runtime ABI descriptor and compatibility checks, independently versioned from
  the RBL compiler/language version. The current Runtime ABI is `1.2.0`.
- A prebuilt wxWidgets IDE package with an app-local Python backend and a
  bundled native assembler/linker closure, so installed check/build/run/format
  actions work without a developer checkout or system Python.

## Changed

- Split the compiler implementation into focused C translation units with
  private module interfaces. Variable, function and string-pool lookups use hash
  indexes while preserving deterministic source ordering and function-resolution
  behavior.
- Added Runtime-owned dynamic strings. RBL programs must not manually free
  managed string payloads; see the
  [execution model](explanation/execution-model.md).
- Added compiler-emitted garbage-collection safe points and a non-allocating
  fast-loop path that omits redundant per-iteration safe points only when the
  compiler proves the loop cannot allocate or mutate pointer roots.
- Extended the build system to track compiler modules, private headers, ABI
  sources and the version dependency, with separate object files for incremental
  and parallel builds.
- Centralized the shared container Runtime C entry-point declarations in
  `runtime/rbl_abi.h` and enabled strict missing/redundant-prototype checks in
  Linux/Windows bootstrap paths.
- Added the accurately named `bench5way` CLI/Makefile target for the
  five-implementation comparison; retained `bench3way` as a backwards-compatible
  alias and renamed the methodology guide.
- Promoted the C++20/wxWidgets 3.2 + Scintilla frontend to the primary RBL Studio
  launcher/install target, with a separate Rust `rbl-studio-worker` process. The
  IDE edits supported text documents with arbitrary extensions while compiler
  integration remains restricted to `.rbl` files.
- Tightened editor memory accounting, page-history capacity handling and Replace
  All boundary checks; project-tree traversal now has a global scan limit.
- Split disposable state into `build/cache/` (compiled user programs and
  downloaded upstream sources) and `build/output/` (IDE, Cargo, bootstrap and
  packaging). `rbl.py clean`/`make clean-cache` touch only the cache;
  `make clean-build`/`make clean` touch only outputs.

## Fixed

- Improved source-position tracking for UTF-8 text, LF/CRLF/CR line endings and
  f-string interpolation fragments so diagnostics point into the original source
  file.
- Made collector allocation failures transactional: failed collection preserves
  the heap state and can be retried. Deterministic OOM probes cover the
  collector's allocation structures.
- Aligned Linux and Windows f-string formatting, including Unicode code-point
  width and fill/alignment edge cases.
- Corrected build dependencies so the Linux rebuild script and both platform
  toolchain paths include the ABI and formatting runtime objects.
- Fixed SysV AMD64 stack alignment at Linux Runtime libc/helper call sites,
  including error exits and shared arithmetic overflow paths; added an
  instrumented call-site regression harness and static control-flow
  verification.
- Isolated build artifacts by source identity and target backend so equal
  basenames and concurrent WSL/native builds cannot reuse or overwrite each
  other's outputs.
- Fixed a POSIX save-rollback gap where a symlink could replace the destination
  during the final exchange window. The displaced entry is now identified
  without following it, and rollback is allowed only while both names still
  match their observed identities. Windows orphan-temp cleanup now deletes by
  open handle.

## Verification record

All results below were re-run on 2026-11-15 from the current checkout.

- 63/63 RBL direct-assembly regression tests pass (`tests/run_tests.py`).
- 63-scenario diagnostics suite: 45 invalid sources, 8 valid controls,
  4 expected runtime errors and 6 malformed-UTF-8 cases.
- Windows wx CTest: **12/12 passed**. Linux wx CTest: **11/11 passed**.
- The checkout root was assembled from the portable installer staging tree;
  install state, build caches and CMake build directories are absent.
- Native Windows launch from the checkout root with a System32-only PATH and no
  `RBL_*` variables: `rbl.cmd version` → `RBL 0.8.0`, `rbl.cmd check` and
  `rbl.cmd run` pass; `rbl-studio-wx.exe` opens the `RBL Studio` window and
  starts the worker.
- Earlier native Linux launch from the removed `tar.zst` on ext4 under WSLg (historical evidence): the GUI
  window is alive with a worker child process.
- Linux installed CLI/worker acceptance passes in a minimal PATH containing only
  coreutils plus `bash`/`dirname` — no system `python3`, `cc`, `gcc` or `make`.
  The app-local CPython 3.14.10 backend performs `initialize`, `check`, `run`,
  worker and `clean` actions.
- Corresponding source in the checkout: the Rust worker source tree
  (`rbl-ide/worker`), the wxWidgets IDE sources (`rbl-ide/wx-ui`) and the pinned
  Windows toolchain bundle with `SOURCE_CODE.md` and the toolchain manifest. The
  large upstream corresponding-source archives (MSYS2 toolchain, CPython,
  python-build-standalone, wxWidgets) are not bundled in the checkout; their
  exact source locations and hashes are recorded in
  `toolchain/windows-x86_64/SOURCE_CODE.md`. The public source-delivery route
  still requires owner/legal approval.

## Known limitations and publication gates

These are real, measured limits of this payload, not pre-release framing:

1. **Interactive IDE acceptance is incomplete.** The full manual GUI checklist,
   live 125–200% multi-monitor DPI acceptance, all-theme visual acceptance and
   the 7,200-second resource soak have not been completed. Startup smoke and the
   static GUI suites pass.
2. **Pristine-environment acceptance is incomplete.** The packages were verified
   on the build host and in isolated directories, but not yet on a freshly
   provisioned VM with no developer caches.
3. **Legal/source-delivery sign-off is pending.** Corresponding-source archives
   are bundled and hash-verified, but the public disclosure text and written
   offer for the release page have not received owner/legal approval.
4. **Linux baseline.** The native Linux binary targets GLIBC 2.39 / GLIBCXX
   3.4.32 and uses the host GTK 3 stack. It is not a universal Linux binary.
5. **Windows save race.** `ReplaceFileW` has no destination-identity
   compare-and-swap; the remaining path-based leaf race is documented for 0.9.
   The supported workflow accepts residual CVE-2026-90801 risk only for
   compiler-generated COFF objects, with no arbitrary object input and no
   `--gc-sections`.
6. **Tag history.** The public `v0.8.0` tag still contains the damaged
   `examples/utilities/source-WUDMB5.rbl`. The working tree and both release
   archives contain the corrected 1,093-byte file. The final release must be cut
   from a new commit/tag; the existing tag must not be moved retroactively.

No publication, upload, tag movement or release-status change was performed
while preparing these notes.

## Changelog maintenance

- Record only implemented, user-visible behavior under **Added**, **Changed** or
  **Fixed**.
- Keep proposals and roadmap items out of the release notes until they are
  implemented and tested.
- Add the publication date and final asset links only after the release is
  actually published.
