# last verified: v0.8.2 | 2026.12.29 | CURRENT IDE ACCEPTANCE / 0.8.2 RELEASE READINESS

# RBL Studio 0.8.2 — engineering audit and readiness status

Record date: 2026-12-29. This is a current engineering status report, not an
instruction to publish. RBL Studio 0.8.1 was published on 2026-11-17 as [`v0.8.1`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.1);
`v0.8.0-r2` remains the previous 0.8.0 source snapshot.

## Current status — 0.8.2

**RBL Studio 0.8.2 is the final release version based on the published 0.8.1 baseline and is ready for the defined tagged source-tree release.** The GitHub tag/release publication is a separate final action and has not yet been performed. The wxWidgets 3.2 + Scintilla GUI with the separate Rust worker is the only desktop frontend: the previous Rust frontend source tree, Cargo binary target, optional feature and GUI-only dependencies were removed, and the launchers have no fallback executable. Cargo builds only `rbl-studio-worker`.

Current 0.8.2 evidence in this workspace: Windows CTest 16/16; the full `python rbl.py test` suite passes 64/64 direct RBL regression cases and 63/63 compiler diagnostics; the native Windows worker passes `cargo test` 33/33, including cross-process LockFileEx, and Windows GNU Clippy `-D warnings` passes; the corpus checker passes 131 sources (60 examples and 71 compiler-test sources; 124 positive, 124 assembled and 7 expected rejects). One uppercase `.RBL` fixture is intentionally excluded because it is plain-text IDE search data, not compiler input. wx visual consistency 47/47; DPI static checks 12/12; theme smoke 6/6 across all six themes; close probes 6/6 with clean exit (idle, saved file, unsaved discard, diagnostics, active task cancel and deferred Find in Files). The shipped `bin/win-x86_64/studio/` GUI and worker were rebuilt from current source on 2026-12-29; the CMD/VBS launchers were checked to forward Unicode/spaced file arguments, start the GUI with one worker child and shut down cleanly. The 0.8.2 working tree contains the WP-A..I IDE workflow pass and December fixes: stale worker frames rejected by `request_id`, document reopen and auto-check fixes, per-task Problems clearing, Find in Files cancellation and stderr caps, stale snapshot sweeping, Whole word/Find Regex/In-selection, the System theme, console-native stdin with protected output ranges, the smart right-aligned Run/Stop toolbar, the grouped 21 DIP status pane, native dark scrollbars, active-tab underline, compact mode, block guides, High Contrast rework, tab-artifact clipping and clean close via `worker_->Detach()`. Compiler fast paths add rotated fast loops, multi-statement fast functions, leaf inlining (`int_expr_inlinable`), direct conditional jumps and a hot-local loop register pass.

The 0.8.1 release baseline remains recorded in the dated sections below. On that baseline Windows SaveDocument byte-roundtrip acceptance passed 27/27; 60/120/300-second resource smoke runs passed with 32 documents and all four task types; the user confirms that the two-hour (7,200-second) Windows resource soak completed successfully (PASS by user confirmation; raw CSV/verdict and final GUI/worker hashes have not been independently re-audited here). The user also confirmed the real Windows mixed-DPI scenario on the 0.8.1 baseline; the separate live two-monitor run verified window movement, floating-pane persistence, saved-layout migration and off-screen recovery. Linux CTest passed 14/14 on 2026-12-12 (before the December 13-29 changes); the Linux wxWidgets GUI + Rust worker build and native shell install path were verified on Ubuntu 24.04 with system wxWidgets 3.2.4. Flatpak payload tests passed 6/6 and sandbox CLI `version`, `doctor`, `check` and `run` passed in the 0.8.1 baseline; interactive Flatpak GUI/display/portal acceptance and Flathub publication are not claimed.

Owner disposition on 2026-12-29: CVE-2026-90801 is closed as a 0.8.2 release blocker by acceptance of residual risk strictly for the supported compiler-generated COFF workflow. This is not an upstream fix and does not establish safety for arbitrary ELF input. The shipped linker remains Binutils 2.47-4; the live MSYS2 inventory lists the CVE against its newer 2.47-5 package, while Debian still reports 2.47.50.20261212-1 as unfixed. Live DPI, the 7,200-second soak and the earlier post-December Linux CTest are marked PASS by user confirmation; the additional Linux CTest 15/15 and live ENOSPC retry acceptance were independently run in this pass. The ENOSPC test verifies that the original file survives the first failed save and that the retry writes all 8,322 expected bytes and leaves no temporary artifacts. The pristine-VM run remains excluded as infeasible, not passed.

SaveDocument no longer calls `GetText().ToUTF8()` on a temporary wxString. The conversion could return a non-owning UTF-8 view whose parent string had already been destroyed before the bytes were copied. The save path now copies Scintilla UTF-8 bytes from the owning `GetTextRaw()` buffer and checks the raw buffer length against `GetTextLength()` before writing.

The keyboard-only Quick Open test is PASS: `tests/wx_gui_quick_open_keyboard.py` exercised Ctrl+P, search focus and filtering, Down/Up, Enter and Esc against the shipped Windows GUI.

The worker implementation findings have now been addressed and verified on native Windows. Active snapshot tasks hold a shared per-user cross-process lifecycle lock; cleanup requires a nonblocking exclusive lock and only sweeps the new `rbl-snapshot-safe-*.rbl` prefix, which older workers do not match. Legacy `source-*.rbl` snapshots are left untouched because workers from older builds do not participate in the lock protocol. The native Windows worker test harness passed 33/33, including a real two-process `LockFileEx` contention test. For output backpressure, the worker counts discarded frames and UTF-8 bytes and emits one request-scoped `output_truncated` event before `Finished`; the GUI displays the totals. Native Windows stress verification reconciled 2,220,032 delivered bytes plus 59,279,968 reported discarded bytes to the 61,500,000-byte stream; the next task delivered its complete stream. A single NDJSON initialize/start/output/stdin/cancel/finished/shutdown/bye test passed on Windows. The native wxWidgets GUI was rebuilt and the installed GUI-worker startup path passed. `RBLStudio.cmd` and `RBLStudio.vbs` both passed Unicode/spaced-path argument forwarding and clean shutdown; the VBS launcher was corrected to show the IDE window rather than inheriting a hidden window style. CTest passed 16/16 and `tests/test_wx_worker_lifecycle.py` passed 22/22. `tests/wx_gui_output_truncation.py` now passes against the installed GUI and verifies the visible warning, request scoping, exact loss totals and normal-task behavior. Pristine-VM acceptance remains excluded as infeasible, not passed. File watching is unavailable in the MSYS2 wxWidgets build (`wx/fs_watcher.h` is absent, `wxUSE_FILESYSTEM_WATCHER=0`); collapse-to-rescan is the shipped fallback.

The GitHub release model is the tagged repository source tree. No ZIP/portable archive, binary asset or separately assembled corresponding-source archive is a release deliverable or publication gate. Third-party notices and provenance inventories are present, but this report is not formal legal clearance for redistribution of bundled binaries. Binutils 2.47-4 remains unpatched; CVE-2026-90801 is no longer a 0.8.2 release blocker within the owner-accepted compiler-generated COFF scope (not an upstream fix). MSYS2 currently still lists the CVE on 2.47-5 and Debian still reports 2.47.50.20261212-1 as unfixed; the Windows `ReplaceFileW` destination-leaf race is documented for 0.9; POSIX existing-target saves fail closed when atomic exchange is unavailable. The dated 0.8.0 checkpoints below are retained as historical evidence and do not override this current 0.8.2 status.

## Architecture


- The primary UI is C++20 + wxWidgets 3.2 + `wxStyledTextCtrl`/Scintilla in `rbl-ide/wx-ui/`, with a separate Rust `rbl-studio-worker` process.
- RBL Studio has one desktop frontend. The Cargo workspace builds only `rbl-studio-worker`; there is no alternative GUI binary or launcher fallback.
- The Python/Tkinter GUI was removed. `tools/rbltool.py` remains the compiler/toolchain backend driver and does not render the UI.
- Earlier Cargo dependency scans found no Wry/WebView/CEF/Chromium/Electron/WebKit engine packages. External links may be opened in the system browser; that does not embed a browser engine.
- The IDE edits ordinary text files regardless of extension. Compiler operations are restricted to `.rbl` and checked again at the backend boundary.
- Project traversal/search, process output, tabs and editor history have software limits. These are not a hard allocator/OS quota for the entire process.

## Historical 0.8.0 transition and acceptance log

### Initial native frontend transition snapshot (2026-11-09; historical)

This snapshot records the 2026-11-09 baseline of the native wxWidgets frontend, which is now the only launcher/install target. It provides Run/Build/Check/ASM/Tests/Benchmarks/Doctor, streamed stdin/EOF/cancel, tabs and a project tree, UTF-8/BOM and UTF-16 LE/BE, find/replace, Find in Files, a Problems list with source navigation, editor settings, a command palette and quick reference. Search traversal is bounded by entry/byte/result limits; the project tree does not follow symlinks. The worker uses a bounded NDJSON protocol and reuses `rbl-ide/worker/process.rs`.

Initial verification at that point: Windows UCRT64 and Linux/WSL CMake Release builds; worker unit tests (20 Windows / 21 Linux), Clippy `-D warnings`, and the interactive two-`input()` `unit_converter.rbl` smoke test on both platforms. One Windows idle sample measured ~30.5 MiB GUI Working Set + ~9.8 MiB worker Working Set. These are historical baseline figures, not the final acceptance evidence; current tests and remaining gaps are recorded below. See [`rbl-ide/wx-ui/README.md`](../../../rbl-ide/wx-ui/README.md) for implementation and build details.

## Independent audits

Independent read-only reviews covered layout/panel ordering, editor/folding/scrolling, and process/stdin lifecycle. The follow-up corrected the bottom-panel order (status is now the bottom-most strip), made the Project panel bounded-resizable, keyed the editor scroll state by document page, replaced the faulty guide-span calculation, and added an explicit stdin EOF command. A process-level test now runs `examples/utilities/unit_converter.rbl`, waits for both flushed prompts, sends `1` and `10`, and checks the formatted conversion result. EOF has a separate child-process test. Earlier confirmed issues in shortcut routing, duplicate Save As ownership, Replace All caret restoration, asynchronous project traversal/search bounds, filesystem-error reporting, stream-read status and Windows Job Object launch ordering remain covered by regression tests.

Known editor limitation: folding still uses a bounded lexical scanner rather than the compiler AST. While any fold is active, the projected view is read-only; clicking the code area expands the current page before editing. This avoids corrupting source offsets, but it is not yet equivalent to an editor with a source-aware display map. The 30 px visual strip reported by the user is consistent with the reserved 18-point RBL fold gutter when line numbers are disabled; its exact on-screen location still needs GUI confirmation.

Each finding must include file/line, reproducible evidence, severity, minimal fix and retest result. Assumptions and UX suggestions must not be labelled confirmed defects.

## Historical engineering exit checklist

The six-point checklist retained in this section was written during the early
November 2026 development audit, before the final 0.8.2 scope and owner
dispositions were established. It is historical audit context, not the current
release gate, and its blanket **NOT RELEASE-READY** conclusion is superseded by
the 2026-12-29 status at the top of this report and in `RELEASE_MANIFEST.txt`.
The current verdict is READY WITH DISCLOSED LIMITATIONS for the defined tagged
repository-source-tree release model. In particular, pristine-VM acceptance is
excluded as infeasible, clean-machine installation acceptance and legal
certification are not claimed, and publication still requires a separately
authorised commit/tag/push/release operation.

## Related documents

- [RBL Studio guide](../how-to/ide.md)
- [Memory and CPU measurements](../../../benchmarks/IDE_RESOURCE_USAGE.md)
- [Release notes](../release-notes.md)
- [Manifest](../../../RELEASE_MANIFEST.txt)

## Native wxWidgets IDE — primary frontend (2026-11-09 onward)

This section applies to the `rbl-ide/wx-ui/` implementation using wxWidgets
3.2, `wxStyledTextCtrl`/Scintilla and the Rust worker, which is the only RBL
Studio desktop frontend as of 0.8.2. The measurements below describe the wx
application; the resource report in `benchmarks/IDE_RESOURCE_USAGE.md` is the
current reference.

Latest confirmed verification (2026-12-29 for 0.8.2):

- Windows UCRT64/MinGW CMake build passed; Windows CTest passed 16/16.
- The full Windows `python rbl.py test` suite passed: 64/64 direct RBL
  regression cases and 63/63 compiler diagnostics, plus Runtime ABI, SysV call
  alignment, GC pressure, stdin and streaming checks. `tests/check_corpus.py`
  passed 131 sources (124 positive, 124 assembled, 7 expected rejects; 60 examples plus 71 compiler-test sources).
- Native Windows GNU worker `cargo test` passed 33/33, including cross-process
  LockFileEx contention; Windows GNU Clippy with `-D warnings` passed.
- wx visual consistency passed 47/47, DPI static checks passed 12/12, theme
  smoke passed 6/6 across RBL Dark, RBL Light, Nord, Monokai, High Contrast and
  System, and close probes passed 6/6 with clean exit (idle, saved file,
  unsaved discard, diagnostics, active task cancel and deferred Find in Files).
- Find in Files, diagnostics navigation, console stdin (Enter line/Ctrl+D EOF),
  protected output ranges, Find/Replace options (Whole word, Regex,
  In-selection), settings migration, task dispatch, cancel/stop and file
  roundtrip checks passed in earlier/current verification logs. The latest
  installed-GUI worker-startup and output-truncation checks are recorded in the
  release manifest; acceptance is limited to the explicit scenarios listed
  there rather than every possible interaction combination.
- Baseline items recorded earlier: Linux/WSL worker 32/32 tests and Clippy
  `-D warnings` passed on 2026-12-12; Linux CTest passed 14/14 on 2026-12-12
  (before the December 13-29 changes); Windows worker 22/22 and 23/23 Linux
  worker suites passed on the 2026-11-09 baseline; one post-load sample with the
  project tree expanded measured about 86.9 MiB GUI Working Set and 10.0 MiB
  worker Working Set. These are historical baseline figures, not current peak
  profiles.

The current Windows GNU Rust worker suite passes 33/33 on 2026-12-29; the
earlier 22/22 Windows and 23/23 Linux worker counts are historical baseline
records, and the earlier MSVC-profile relink failure is historical.
Remaining engineering limitations include continuous compiler/search stress
beyond the recorded workloads, large diagnostic-list profiles, filesystem
permission/error edge cases and the cross-platform check-to-replace TOCTOU
boundary. Live mixed-DPI acceptance and the 7,200-second resource soak are PASS
by owner confirmation; pristine-VM acceptance remains excluded as infeasible.
The 512 MiB target passed the measured workloads, including the 200.5 s sample,
10,000 search results and directory-heavy tree expansion, but is not a hard
allocator quota or proof for every possible workload. These limitations are
disclosed and are not blockers to the defined source-tree release scope. The wx
frontend is selected by the repository launchers and user-scope installers.
No commit, push, tag or GitHub publication has been performed yet.

The latest visual pass adds a compact File/Run/Tools action toolbar, project
tree and Console/Problems/Search icons, a distinct RBL file glyph, a custom
window icon, hand-drawn folder/file glyphs, a consistent dark palette,
active-tab styling, workspace/task/caret status fields, and recovery for older
AUI layouts that predate the toolbar. PyCharm Community Edition 2024.3 was
launched locally with this repository and captured as a visual reference
(`build/wx-ui-win/reference-pycharm.png`). The latest wx window was captured as
`build/wx-ui-win/ide-final-visual.png` and inspected directly.

Direct GUI acceptance now includes opening `examples/utilities/unit_converter.rbl`
through the Open dialog, starting Run from the toolbar, sending `1` and `10`
through the GUI input field, and observing `10.000 km = 6.214 mi` followed by
exit code 0 and Finished status (`build/wx-ui-win/ide-run-complete.png`). Check
was also invoked through the GUI; the Problems panel remained empty for this
valid program (`build/wx-ui-win/ide-check-pass.png`). The console's text colour
and toolbar palette were corrected after reviewing the first live screenshot.
Windows and Linux builds passed after the icon and theme changes.

## wx frontend follow-up — 2026-11-10

The wxWidgets frontend is the only launcher/install path and the only desktop
frontend in the source tree. The latest follow-up source changes:

- Selects Scintilla's inserted-line EOL mode from the first CRLF/CR/LF found in
  the loaded source before `SetText`, and accepts CR-only newlines in the
  character-added indentation handler. Windows UCRT64 and WSL CMake builds
  passed after these two changes. Exact-byte GUI round-trip acceptance remains
  open; no claim is made that all encoding/EOL cases have passed.
- Cancels Find in Files and defers final frame close until the search completion
  event is processed, avoiding the normal close path's unbounded destructor
  join. A real close-during-search GUI test is still required; a filesystem call
  blocked by the OS can still delay worker completion.
- Windows `python rbl.py test` exited 0: 61 direct ASM cases, 63 diagnostics
  cases, Runtime ABI/call alignment, GC/string I/O pressure, streaming and
  toolchain/build-cache checks. Two developer-only native C probes skipped due
  to the intentionally minimal Windows bundle lacking GCC `cc1`/headers.
- Windows corpus check exited 0 (121 candidates, 114 positive assembled, 7
  expected rejects). Documentation check exited 0 (66 Markdown, 474 links,
  no missing targets/fragments). `git diff --check` exited 0.
- WSL rebuilt the wx CMake target after the close-during-search patch; after the
  final worker stream-reader change, `cargo fmt -- --check`, 23/23 worker tests,
  Clippy `-D warnings`, stdin/EOF smoke and backpressure integration passed.
- Both Windows UCRT64 and Ubuntu 24.04/WSL wx CMake targets were rebuilt after
  the final Save revalidation patch.
- `tools/build_wx_ide.ps1` now pins GCC's assembler/linker search to the
  repository's signature-verified Binutils 2.47-4 through `COMPILER_PATH` and
  fails closed if `gcc -print-prog-name` resolves either tool elsewhere. Each
  build directory gets a separate Cargo target directory so the worker is
  relinked under that environment. A standalone GCC compile/link smoke passed.
- Windows GNU worker build and 22/22 unit tests passed; Windows stdin/EOF smoke
  and backpressure integration passed against the rebuilt worker.

The native Windows Save/Save As automation attempted during this follow-up did
not reliably open a source file through the actual file dialog. It did not
prove that Save or Save As modified a file. Treat it as inconclusive, not a
pass. External-change/delete/conflict prompts, dirty-close behavior, exact-byte
UTF-8/BOM/UTF-16 and EOL round-trips, malformed surrogate rejection, diagnostic
navigation in unsaved buffers, Find in Files cancellation/responsiveness,
settings migration/persistence, sustained memory/CPU sampling and DPI scaling
remain open acceptance criteria.

The later real GUI round-trip test `python tests/wx_gui_file_roundtrip.py`
passed 21/21. It exercised Save and Save As for new/existing documents; exact
bytes for UTF-8 LF/CRLF/CR, UTF-8 BOM, UTF-16 LE/BE, mixed EOL, Cyrillic/non-BMP
content and Cyrillic filenames; edited-buffer Save; external modification and
deletion decisions; dirty tab/window close Cancel/No/Yes; and rejection of both
malformed surrogate fixtures without changing their source bytes.

Independent wx frontend review (read-only, worker-19) additionally identified:

- MEDIUM (mitigated, not eliminated): Save re-hashes the destination after the
  temporary file is flushed and closed, and prompts again if the file changed
  since the initial check. POSIX Save pins the parent directory and uses
  descriptor-relative operations throughout. On Linux filesystems supporting
  renameat2(RENAME_EXCHANGE), it atomically swaps the new temp name with the
  destination, verifies the displaced identity and bytes, and conditionally
  exchanges back if the displaced leaf is not the checked original. Filesystems
  without exchange support (notably DrvFS) fail closed for existing-target saves
  with operation_not_supported; the unsafe unconditional renameat fallback was
  removed. First-time saves still use exclusive linkat creation. DrvFS can also
  reject relative operations through a pinned directory FD after a parent
  directory rename; those operations fail closed rather than switching paths.
  If a raced symlink is displaced by exchange, `QueryEntryIdentityAt` records
  its inode through `fstatat(AT_SYMLINK_NOFOLLOW)`; rollback proceeds only
  while both names still match their observed identities. The Linux integration
  test exercises this case.
  Windows holds no-delete handles for the parent chain, but the destination leaf
  can still change before path-based ReplaceFileW; its backup path and identity
  validation preserve the displaced object on mismatch but do not provide
  compare-and-swap. Recovery artifacts are reopened with reparse-point handles,
  checked by file ID, and cleaned by handle rather than re-resolving a pathname.
- POSIX metadata: `fchown` preserves owner/group and `fchmod` preserves mode bits
  including special bits. Linux copies access ACLs and supported xattrs; inherited
  destination-only access ACLs are removed. `security.*`/`trusted.*` labels are
  intentionally not copied and trigger a warning; non-Linux POSIX platforms warn
  that ACL/xattr preservation is unavailable. Windows `ReplaceFileW` preserves
  the existing DACL and named streams by documented behavior, but owner/group and
  SACL preservation are not verified.
- Atomic replacement breaks a multiply hard-linked destination's link set: only
  the selected pathname receives the new file. Save now warns and defaults to No;
  other hard-link names retain the previous bytes if the user confirms.
- Temp-file creation is exclusive (`CREATE_NEW` on Windows, `O_EXCL` on POSIX),
  not the old non-exclusive `ofstream` mode. POSIX file opens use `O_NONBLOCK` so
  a raced FIFO cannot block the GUI before regular-file validation. On Windows,
  the exclusive temporary handle includes `DELETE` access; if a write, flush or
  metadata query fails, cleanup first marks that exact still-open file object
  delete-pending with `SetFileInformationByHandle` before closing it. Identity-
  checked pathname cleanup is only a fallback when a file ID was obtained. If
  the OS rejects both safe cleanup paths, the retained temporary pathname is
  included in the Save failure message.
- POSIX save fsyncs the same pinned directory descriptor before replacement
  (making recovery links durable), after replacement and before cleanup, and
  again after cleanup. A failed pre-replacement sync aborts the save; a failed
  post-replacement sync retains recovery links. Recovery hard-links are not
  immutable snapshots against concurrent in-place writes.
- Undo-budget accounting sums edit-event lengths rather than measuring the
  editor's actual retained undo allocation; it clears the undo buffers at a
  conservative threshold but is not an exact allocation cap.
- POSIX Find in Files traversal is rooted at a pinned directory FD and uses
  `fdopendir`/`readdir`, `fstatat(AT_SYMLINK_NOFOLLOW)` and `openat`; file identities
  are carried into search results and checked again on activation. Focused security
  tests pass 4/4. POSIX Project Tree uses one shared root FD, relative component
  walks and expected identities (12/12 tests); Save dirfd tests pass 4/4. The
  POSIX metadata harness passes all 16 named scenarios.
- Diagnostics parsing accepts only worker events marked as stderr. Worker exit
  without a `finished` event finalizes the received diagnostic stream; the
  10,000-row GUI/crash acceptance is pending on the rebuilt Windows binary.

The search-close change above mitigates the ordinary window-close join path,
but does not prove cancellation can interrupt a blocking OS filesystem read.

The latest independent worker/backend read-only audit (worker-17) found the
output high-water pause/resume, bounded writer batching, control-event flush,
snapshot cleanup and Finished ordering coherent in source. The final pending
UTF-8 fragment's ignored send failure was fixed in `rbl-ide/worker/process.rs` and covered
by `output_reader_reports_disconnected_receiver_for_final_utf8_fragment`.
Current WSL worker tests pass 23/23; Windows GNU worker tests pass 22/22 (one
platform-specific test is absent). Windows and WSL stdin/EOF smoke and 6.1 MB
backpressure integration tests pass.

Remaining backend lifecycle risks from that audit:

- MEDIUM Unix: an abrupt worker panic/crash/SIGKILL bypasses normal process-group
  cleanup and can orphan the direct child; no Linux parent-death signal or
  process-group RAII guard is installed.
- LOW/MEDIUM Unix: a descendant that calls `setsid()` while retaining inherited
  stdout/stderr can escape the original process group. Reader-thread joins may
  then remain blocked and delay `Finished`/shutdown.
- LOW protocol semantics: duplicate `stdin_eof` and valid `cancel` requests are
  fire-and-forget rather than acknowledged individually; this should remain
  explicit in the protocol contract.

The first worker-20 report described a stale coordinator snapshot. Re-reading
current rbl-ide/worker/rbl-studio-worker.rs and exercising a fresh Linux build confirmed
that the normal shutdown path drains pending output and enqueues bye on the same
FIFO channel; the shutdown-order test passed (385 output events, Finished before
bye, exit 0).

A second-pass review found a separate P2 control-event loss edge: process-event
intake paused at the output high-water mark, but protocol-request intake remained
active and could consume the eight reserved control slots. The coordinator now
applies the same high-water gate to request_rx and event_rx, propagating bounded
backpressure to stdin before the reserve can be consumed. A focused unit test
covers the gate, all 27 current worker unit tests pass, and the new
10,000-frame stdout-stall integration test retained every protocol_error response
and emitted bye last (exit 0).

The bounded writer still cannot guarantee delivery if the parent permanently
stops reading stdout: after its 100 ms send and 250 ms completion deadlines it
uses the documented abandonment path. This is a bounded transport-failure
policy, not a normal-path FIFO ordering defect. Other backend caveats remain the
Unix abrupt-worker process-group cleanup gap, descendants that escape via
setsid(), fire-and-forget stdin_eof/cancel semantics, and a very small post-reap
PGID reuse race.

Resource figures for wx are recorded separately in
[`benchmarks/IDE_RESOURCE_USAGE.md`](../../../benchmarks/IDE_RESOURCE_USAGE.md).
The earlier 200.4 s sample is historical. A later 319.5 s run on GUI hash
`3735FC7C08608E464DD0313C586BE82E7C39F0625AA6826A66C1E2E61F501AE2` opened 32
documents / 64 MiB, exercised Scintilla append/undo/redo, dispatched the actual
Tests task and closed all tabs. Across 313 process-tree samples, peak tree
working set/private bytes were 257.2/191.1 MiB; peak GUI-only values were
192.2/169.9 MiB. Final post-close tree values were 57.6/17.7 MiB. The measured
workload stayed below 512 MiB, but the task's child processes were active only
briefly; this is not continuous compiler stress or a worst-case allocator bound.

The latest rebuilt GUI/worker hashes were
`F84AEE828DD9E9F5A782C46623BF6B32E21FDBF06CA9D88FE763DA6F7E5665CB` and
`05B144E3AF0FE31D2D7E9696DED305F0AA9E1B7443D6BA642F84EDDE504790AE`. A sustained
319.9 s sample on those binaries retained 313 process-tree samples: peak Working
Set / Private Bytes were 263.0 / 192.4 MiB, mean Working Set 205.5 MiB, and
post-close values 57.9 / 16.2 MiB.

A separate project-tree run expanded 34 × 1,500 files to 50,000 nodes without
exceeding the global limit. Peak process-tree memory during that run was 276.3
MiB RSS / 224.7 MiB USS. A directory-heavy workload with 35 × 1,500 child
directories reached 49,999 nodes; directory placeholders are now counted as
real nodes. Peak process-tree RSS was 88.5 MiB. The single-directory 1,500-entry
limit was separately checked with 1,501 entries.

Legacy `settings.json` numeric migration no longer uses exception-throwing
`std::stof`/`std::stoi` on untrusted oversized values; integer prefixes are
parsed with `std::from_chars` and out-of-range values leave safe defaults. The
isolated-profile GUI test now passes 4/4 for valid, oversized, negative and
malformed legacy settings, and verifies the persisted values through the actual
Editor Settings dialog after a second GUI launch. `RBL_STUDIO_CONFIG_DIR` now
provides an explicit per-application profile override for portable and isolated
acceptance runs.

### GUI acceptance follow-up — 2026-11-10

- File round-trip GUI suite: 21/21 PASS, including Save As for new and existing
  files, exact encoding/EOL bytes, external modification/deletion decisions and
  dirty tab/window prompts.
- File-size boundary GUI test: 2/2 PASS; exactly 16 MiB opens and 16 MiB + 1
  byte is rejected by the real warning dialog without closing the IDE.
- Diagnostic navigation: saved-file and unsaved-snapshot navigation passed;
  activating a stale diagnostic after closing its source tab did not crash or
  close the IDE.
- Find in Files: CR-only, CRLF and LF result positions passed 3/3. Cancellation,
  search re-entry and close-during-search passed real GUI tests. A 12,000-hit
  workload was capped at 10,000 and populated in 50-row timer batches. Latest
  isolated run: 3.72 s, 76.9 MiB process-tree RSS / 29.2 MiB USS, 92.0 ms maximum
  UI ping. A combined test batch under concurrent load once exceeded the 1 s
  timeout; isolated rerun passed.
- Worker GUI integration: Stop disables stdin/Send/EOF immediately and two
  consecutive runs cancel cleanly with exit 130. A line followed immediately by
  EOF reaches the child in FIFO order; the child persists the line before
  observing EOF.
- Worker shutdown: a saturated stdout pipe was drained without losing accepted
  events; `finished` preceded `bye` on Windows and WSL.
- Worker startup: restoring a saved workspace starts exactly one worker.
  Check, Build, Run and Tests each reached `Finished` through GUI command
  dispatch (4/4). A separate process-level test observed the actual
  `python.exe .../tests/run_tests.py` child from GUI Tests command ID 6020 and
  verified its successful `Finished` status.
- Project tree: 1,500 entries per directory and 50,000 nodes globally are
  enforced and dynamically tested, including directory placeholders. Find in Files remains bounded by 100,000
  entries, 128 MiB scanned, 2 MiB per file, 10,000 results and depth 32.
- Windows `python rbl.py test` exited 0 (61 direct ASM, 63 diagnostics plus
  runtime ABI, GC, I/O, streaming, manifest and cache checks); corpus validation
  passed 121 candidates / 114 positive / 7 expected negative. Documentation
  validation passed 66 Markdown / 474 links. WSL wx build and worker 23/23,
  Windows GNU worker 22/22, formatting, Clippy, stdin/EOF, backpressure and
  shutdown-order checks passed.

The 2026-11-10 follow-up closed several targeted acceptance items:

- Save/Save As round-trip: 27/27, including UTF-8/BOM/UTF-16, LF/CRLF/CR,
  read-only failure/retry, external deletion, overwrite confirmation and
  repeated external writes while a modal conflict prompt is open, plus the
  hard-link warning/cancel/confirm behavior.
- POSIX metadata harness: PASS for permission bits, owner/group, user xattrs,
  explicit ACL copy, removal of inherited default ACL, hard-link count, symlink
  refusal, FIFO rejection without blocking, static path substitution and
  same-directory backup/recovery hard-links. This is not a proof of a fully
  atomic compare-and-swap.
- Diagnostics: 10,000-row cap and sort order PASS; measured UI ping 14 ms and
  process-tree RSS 66.4 MiB in the synthetic scale test. Oversized-line discard,
  navigation and edit-before-first-output stale invalidation PASS.
- Find in Files: EOL 3/3, inaccessible-directory handling, depth bound,
  directory symlink/junction non-following and external-junction containment
  PASS. File-symlink creation was INCONCLUSIVE where host policy prevented it.
- Current Windows GNU Release and Linux/WSL Release builds completed with exit 0.

The recovered `wx-resource-soak-20261110-070042.csv` contains 313 samples over
approximately 321 seconds. Peak process-tree Working Set / Private Bytes were
261.8 / 192.2 MiB; UI ping p95/p99/max was 0.1 / 0.3 / 106.9 ms. The 512 MiB and
500 ms thresholds passed for that sample, but it did not run for the requested
two hours. The acceptance script has since been hardened to fail on early exit
or insufficient duration and to record process handles plus GDI/USER objects;
the corrected multi-hour rerun is pending.

The corrected script's 60-second smoke (`wx-resource-soak-20261110-080424.csv`)
completed with 80 samples over 60.5 seconds. Peak Working Set / Private Bytes
were 265.2 / 193.4 MiB; peak process-tree handles 1,218; peak GDI/USER objects
355 / 110; UI ping p95/p99/max 0.1 / 0.4 / 109.7 ms. `DURATION=PASS`; this validates
the new metrics and duration guard, not the multi-hour leak criterion.

Still NOT TESTED: 125/150/175/200% multi-monitor visual DPI acceptance, a
completed strengthened multi-hour GUI/worker leak soak, prolonged compiler/search
stress with real child processes, and interactive Linux GUI acceptance. The
second strengthened 7,200-second attempt failed early after task #45 without a
CSV. A subsequent strengthened 480-second run exited 1 after the initial Run
Tests dispatch and produced no CSV/verdict. No current-RC long-duration soak
PASS is available.

POSIX existing-target saves fail closed when RENAME_EXCHANGE is unavailable;
the unconditional renameat fallback is removed. This is an intentional
capability restriction, not a data-loss/security defect: first-time saves use
exclusive linkat, while existing-target saves require exchange support on the
actual destination filesystem. A displaced symlink is now identified without
following it, and guarded exchange-back restores the original symlink only
while both names still match their observed inode identities. The Linux C++
integration test exercises this exact case. Windows retains a path-based
ReplaceFileW leaf race: the preflight and recovery hard links preserve the
displaced/original bytes on mismatch, but do not provide compare-and-swap on the
destination name. The previously reported LOW orphan-temp edge after an
immediate file-metadata failure is fixed by marking the exact exclusive
temporary handle for deletion before close; static source checks and the
Windows handle-cleanup API test pass.

The 20 exact-version source archives for the compiler toolchain and wx/runtime
dependency closure have been collected and signature-verified. Upstream hashes
and Git source commits were checked; see
toolchain/windows-x86_64/SOURCE_ARCHIVE_AUDIT.md. The Rust worker dependency
closure is separately inventoried as 28 exact active default-feature crates;
the Cargo workspace builds only `rbl-studio-worker` and has no separate GUI dependency graph.
The complete worker source bundle is build/source-material/RBL-0.8.0-Rust-Worker-Source-Materials-20261114-release-recheck-r4.tar.zst
(8,255,104 bytes; SHA-256 0ddd19ba6b4c049fcbef95d32462f6f8b9ebf5788a9077f389c5a1c53ec4340c).
Both build scripts now copy it into source/Rust-worker-source.tar.zst, and both
installers require, verify and retain it in the installed application tree.
Existing RC output directories predate this change and must be rebuilt. The
separate 330,067,308-byte MSYS2 toolchain/wx source bundle remains outside the
runtime package. No legally reviewed source-distribution procedure or written
offer has been completed; binary redistribution remains blocked.

The bundled Binutils package has been updated to signed MSYS2 2.47-4. The
shipped linker emits PE/COFF (i386pep/i386pe), and readelf is not included, but
the BFD input target vector also recognizes ELF objects. A source-level review
of the exact signed archive confirmed that `cache_bwrite` is reachable during
ordinary PE output writes through the COFF final-link foreign-section path. The
default RBL build links compiler-generated COFF objects and does not accept
arbitrary object inputs or pass `--gc-sections -w`; this narrows exposure but
does not prove the vulnerable read-size condition unreachable. CVE-2026-90801
remains unresolved and release-blocking, not a claimed upstream fix.

**Historical status at the 2026-11-11 checkpoint: ENGINEERING TESTS PASS / GUI
ACCEPTANCE SUBSTANTIAL WITH REMAINING GAPS / RELEASE BLOCKED.** No new commit,
push or tag was created during that verification; the existing `v0.8.0` tag
remained at HEAD and no release publication was performed at that checkpoint.

## Historical acceptance checkpoint - 2026-11-11

The latest Windows SaveDocument suite passed 27/27 with an isolated fixture. Path-backed resource smoke passed at 60/120/300 seconds with 32 documents and all four task types; the 300-second run completed 84 cycles and 316 samples. The GUI exited with code 0 and the worker shut down gracefully. The 7,200-second attempt failed before sampling due to notebook-focus acquisition and was not retried after the user's explicit request to stop further IDE launches. Gate D remains PARTIAL; live DPI, interactive Linux desktop and remaining manual workflows are NOT RUN.

The Windows orphan-temp cleanup edge is fixed by marking the exact exclusive temporary-file handle delete-pending before close. The path-based `ReplaceFileW` destination-leaf race remains. Binutils 2.47-4 / CVE-2026-90801 remains unresolved and release-blocking. Gate E is therefore BLOCKED for stable/binary distribution. Full security evidence: `verification/2026-11-11-Gate-E/GATE_E_REVIEW.md`.

Gate F's final-reviewed Windows corresponding-source bundle is locally verified (331,187,540 bytes; SHA-256 `2ca37857afbda2d34d67379b5c12a02ca10f07e12d6d8df2423e00addb708066`). At archive creation, all four embedded audit snapshots matched the live repository. Gate G later corrected the dead MSYS2 security-index URL in the live `SOURCE_ARCHIVE_AUDIT.md`; the frozen archive therefore retains the earlier URL and is no longer byte-identical on that one file (the other three snapshots still match). Its checksums and signatures remain valid, but a new final-reviewed revision must be rebuilt and reverified before any public source delivery. The embedded Rust notice also omits the live-only line naming its own archive/hash, avoiding a circular self-digest; the 60 copied upstream license/notice files remain byte-identical. The archive is not attached to the public pre-release; legal delivery review and installer retention acceptance remain open.
