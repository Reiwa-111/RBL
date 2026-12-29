# last verified: v0.8.2 | 2026.12.29 | 0.8.2 IDE WORKFLOW

## RBL Studio — native IDE

RBL Studio's desktop IDE is a C++20 application built with wxWidgets 3.2 and `wxStyledTextCtrl`/Scintilla. A separate Rust `rbl-studio-worker` supervises compiler and toolchain processes through a bounded NDJSON protocol. This wx GUI and worker are the only RBL Studio desktop frontend: the Cargo workspace builds only `rbl-studio-worker`, and the launchers have no fallback executable. Chromium, Electron and embedded WebView engines are not used. Locally assembled Windows/Linux application payloads may include app-local CPython 3.14.10 for backend actions; an explicit `RBL_PYTHON` overrides it. A source checkout still needs Python 3.9+ for development. The native first-run setup wizard checks the application root, worker, Python runtime and compiler toolchain, stores initial per-user settings, and can run the platform's Install / Repair workflow asynchronously when a complete installer payload is available. It can be reopened from Settings; a source checkout remains an explicit development path when no installer payload is present.

The workflow includes a multi-tab Scintilla editor, project tree, Find/Replace (Match Case, Whole word, Find Regex and In-selection), Find in Files, command palette, Quick Open, diagnostics navigation, task output and console-native stdin/EOF. A full language server, semantic completion, refactorings and an integrated debugger are not implemented.

## Launch

Linux:

```bash
bash RBLStudio.sh
```

Windows PowerShell:

```powershell
.\RBLStudio.cmd
```

The top-level CMD/VBS/SH launchers prefer the checkout payload (`bin/win-x86_64/studio` on Windows, `bin/linux-x86_64/studio` on Linux), then the installed layout where applicable, then the pointer to the last successful build (`build/output/wx-ui-current-*.path`). There is no fallback frontend. Linux requires a working wxWidgets/GTK display environment (X11 or Wayland).

For a Linux installation that does not depend on host GTK, use the [Flatpak packaging guide](linux-packaging.md). It declares the GNOME Platform runtime, so Flatpak installs the GTK runtime into the application sandbox. The native shell installer still requires the host GTK 3 runtime.

**Windows development build:** use the MSYS2 UCRT64 wxWidgets 3.2 toolchain and the repository-pinned Binutils overlay. `tools/build_wx_ide.ps1` builds the C++ GUI and the Rust worker, collects the required runtime DLLs, stages a complete app-local CPython and toolchain under `build/output/wx-ui-win`, and updates `build/output/wx-ui-current-win.path`. It does not overwrite `bin/win-x86_64/studio`; refresh that checkout payload explicitly when shipping a rebuild. End users do not need MSYS2 on `PATH` when using the staged portable payload.

## Working with documents

- Open text files with any extension through **File → Open**. Files are also listed in the project tree, which supports folder collapse/expand; collapsing and re-expanding a folder rescans it so external changes appear. Scanning is bounded by 1,500 entries per directory and 50,000 nodes globally. File watching is not available in the MSYS2 wxWidgets build (`wx/fs_watcher.h` is absent, `wxUSE_FILESYSTEM_WATCHER=0`).
- Text documents support UTF-8, UTF-8 BOM, UTF-16 LE and UTF-16 BE. The original encoding, BOM and line-ending style (LF, CRLF or CR) are preserved when saving. Line endings are normalized to LF inside the editor. Mixed LF/CRLF/CR files use the first detected style; if restoring it would exceed the file-size limit, LF is used instead.
- Files containing NUL/binary data, invalid UTF-8/UTF-16 or unsupported ANSI code pages are rejected as text.
- Document guardrails: 16 MiB per file, 64 MiB aggregate editor text and at most 32 tabs. The exact encoded result size, including BOM and line-ending expansion, is checked before saving. These limits are safety bounds, not a guarantee that every workload stays below the separate 512 MiB whole-process-tree acceptance target.
- RBL syntax highlighting can be enabled or disabled in Settings. Other extensions remain plain text. The editor supports soft wrapping, indentation guides, block guides, compact mode, line numbers, font size and tab width. On Windows the editor uses native dark scrollbars.
- Save and Save As do not restrict the extension: `.txt`, `.md`, `.json`, `.py`, `.rs`, `.toml` and other text documents can be saved normally.
- Create a plain text document with **File → New Text File**; **File → New** creates a new RBL document.

**Compiler actions accept `.rbl` only.** Run, Build, Check and ASM reject every other extension. Ordinary text files can still be opened and saved without being renamed or treated as source.

## Navigation and keyboard shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+N` | New RBL document |
| `Ctrl+O` | Open any file |
| `Ctrl+Shift+O` | Open project folder |
| `Ctrl+S` | Save |
| `Ctrl+Shift+S` | Save All open documents |
| File → Save As | Save under another name/extension |
| `Ctrl+Z` / `Ctrl+Y` (`Ctrl+Shift+Z`) | Document-wide Undo / Redo, including Replace/Replace All and edits across large-file windows |
| `Ctrl+F` | Find in document |
| `Esc` | Close the Find pane and return focus to the editor |
| `Ctrl+H` | Replace in document |
| `Ctrl+G` | Go to line |
| `Ctrl+P` | Quick-open a project file |
| `Ctrl+Shift+P` | Command palette |
| `Ctrl+Shift+F` | Find in project files |
| `F5` | Run the active `.rbl` file |
| `Ctrl+B` | Build the active `.rbl` file |
| `F7` | Check the active `.rbl` file |
| `Ctrl+T` | Run project tests |
| `Ctrl+Shift+T` | Run benchmarks |
| `Ctrl+W` | Close current tab |
| `Shift+F5` | Stop the active task |
| `F1` | RBL Quick Reference |
| `Tab` / `Shift+Tab` | Indent / outdent current line |
| Click `▾` / `▸` in the gutter | Collapse / expand an RBL block |

The Project Tree is populated lazily when a directory is expanded, but enumeration currently runs synchronously on the UI thread; slow network or removable directories may temporarily delay the window. Find in Files runs on a background thread and is bounded to 100,000 entries, 128 MiB total scanned data, 2 MiB per file, 10,000 results and recursion depth 32. Symlinks and generated directories are excluded; cancellation does not emit a partial trailing line. Clicking a search result or diagnostic opens the file and moves the cursor to the relevant line.

## Panels and settings

- **Project** — lazily populated project tree, folder collapse/expand (re-expanding rescans), manual refresh and no file watcher.
- **Editor** — horizontally scrollable tabs with an accent underline on the active tab, dirty marker, find/replace, line numbers, block guides, compact mode, caret position and text encoding.
- **Run / Problems / Console / Search** — dockable tool windows. Diagnostics are parsed from worker output, including stderr-only diagnostics, and can navigate to the original source location.
- **Command palette** — quick access to common operations without navigating menus.
- **Settings** — six UI themes: RBL Dark, RBL Light, Nord, Monokai, High Contrast and System (follows the OS appearance); an independent editor color scheme; compact mode; editor font size, tab width, line numbers, RBL syntax highlighting, indentation guides, block guides, soft wrapping, automatic checks, save-before-Run/Build/Assembly and Windows toolchain/WSL mode. Window layout and workspace are persisted between launches.
- **View** — show/hide Project and Run/Output panes and restore the default layout.

The Scintilla editor provides native selection, undo/redo, line numbering, folding, brace matching, horizontal/vertical scrolling and block guides. The application preserves encoding and EOL metadata when saving supported text files. The bottom status pane is a fixed 21 DIP grouped bar: workspace at the left; task state, caret position, encoding and backend at the right. The toolbar height is locked, file/tooling actions sit on the left, and a single smart right-aligned Run/Stop control switches to Stop while a task is running; Check, Build, ASM, Tests and Bench are in the Run menu and keep their shortcuts.

RBL structural blocks have gutter fold markers and indentation guides. The custom scanner skips comments and string literals, but it is an approximation and is not shared with the compiler parser; unusual or malformed source may therefore be folded differently from compiler structure.

When an RBL program calls `input()`, the console itself is the stdin editor: type at the prompt and press Enter to send a line, or Ctrl+D to send EOF for programs that read until end-of-file. Printed output and IDE messages are protected ranges; typed input is unprotected and accent-coloured. On POSIX the protected-range guard is a no-op. `print()` and `input(prompt)` flush stdout so prompts and prior output appear before the next input is requested.

The **Stop** command cancels the active task. The worker remains alive between tasks and is restarted only when its lifecycle requires it.

The application checks external file changes before overwriting and warns when a save would split a multiply hard-linked file. Project Tree, Find in Files and Save use bounded traversal and filesystem identity checks. On Linux, existing-target saves require `renameat2(RENAME_EXCHANGE)`; unsupported filesystems fail closed with `operation_not_supported` rather than falling back to unconditional `renameat`. This is an intentional safety/availability restriction; first-time saves still use exclusive `linkat`. A displaced symlink is identified without following it so the exchange can be safely rolled back when both entry identities still match. Windows uses `ReplaceFileW` with recovery artifacts and identity checks, but the path-based target replacement is not a full compare-and-swap. See the engineering audit for exact limitations.

## Verification and measurements

Windows UCRT64 build:

```powershell
.\tools\build_wx_ide.ps1
```

Linux/WSL build:

```bash
./tools/build_wx_ide.sh
```

The Windows long-duration resource acceptance is run with `python benchmarks/wx_resource_acceptance.py --duration 7200 --interval 1 --cycle-interval 60 --max-ui-ping-ms 500`. Its CSV records process-tree memory, handles, GDI/USER objects and UI responsiveness. See [`../../../benchmarks/IDE_RESOURCE_USAGE.md`](../../../benchmarks/IDE_RESOURCE_USAGE.md) for measurement context. For backend diagnostics use `python3 rbl.py doctor` or **Run → Toolchain doctor**.

The GitHub `v0.8.0-r2` release publishes the tagged repository source tree directly and remains the published 0.8.0 release. RBL Studio 0.8.1 was published as [`v0.8.1`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.1) on 2026-11-17. It added the native first-run setup/installer wizard and the verified Ubuntu 24.04 wxWidgets GUI + Rust worker build/native shell install path. RBL Studio 0.8.2 is the final release version based on that published baseline and is ready for tagged source-tree publication; the GitHub tag/release is recorded after that final publication step. Root VERSION, CLI and compiler binaries report 0.8.2.

Current 0.8.2 evidence: Windows CTest 16/16; the full `python rbl.py test` suite passes 64/64 direct RBL regression cases and 63/63 compiler diagnostics; the corpus checker passes 131 sources (60 examples and 71 compiler-test sources: 124 positive, 7 expected rejects); wx visual consistency 47/47; DPI static checks 12/12; theme smoke 6/6 across all six themes; close probes 6/6 with clean exit. One uppercase `.RBL` IDE-search fixture is not compiler source and is excluded from that corpus count. The 0.8.2 working tree adds the WP-A..I workflow pass (stale-frame rejection by `request_id`, reopen/auto-check fixes, per-task Problems clearing, Find in Files cancellation and stderr caps, snapshot sweep, Whole word/Regex/In-selection, System theme, console-native stdin with protected output, smart Run/Stop toolbar, grouped 21 DIP status pane, native dark scrollbars, compact mode, block guides and High Contrast rework), the tab-artifact clipping fix, clean close via `worker_->Detach()`, and compiler fast-path optimizations. The previous Rust desktop frontend has been removed from the tree, Cargo manifests, tests, licenses and launchers.

On the 0.8.1/0.8.0 baseline, Windows SaveDocument passed 27/27 with an isolated fixture; resource smoke passed at 60/120/300 seconds with 32 documents, all four task types and graceful GUI/worker shutdown (the 300-second run completed 84 cycles). For 0.8.2, the user confirms PASS for the 7,200-second resource soak, live mixed-DPI acceptance and Linux CTest after the December changes; the raw soak artifacts and detailed CTest log were not independently re-audited in this turn. The live keyboard-only Quick Open test passed against the shipped Windows GUI: Ctrl+P, search focus/filter, Down/Up, Enter to open and Esc to cancel. A live Linux tmpfs ENOSPC retry acceptance now passes byte-for-byte (8,322 bytes) after confirming first-failure preservation; the pristine-VM run remains excluded as infeasible, not marked as passed. The two worker P2 implementation findings now have code fixes: active snapshot cleanup is coordinated by a cross-process lifecycle lock, and dropped output is reported through a task-scoped event displayed by the GUI. A native Windows Release rebuild replaced the installed GUI and worker. Windows CTest passed 16/16 and the native worker suite passed 33/33, including real LockFileEx contention. Native NDJSON lifecycle, backpressure/recovery, shutdown ordering and GUI-worker startup all passed. RBLStudio.cmd and RBLStudio.vbs passed Unicode/spaced-path forwarding and clean shutdown; the VBS launcher was corrected to show the IDE window. The installed-GUI test `tests/wx_gui_output_truncation.py` now verifies the visible warning, request scoping, exact loss totals and normal-task behavior. Pristine-VM acceptance remains excluded as infeasible, not passed. Flatpak payload and sandbox CLI checks passed locally on the 0.8.1 baseline, but the Flatpak GUI/portal path and Flathub publication are not claimed as accepted. File watching is unavailable in the MSYS2 wx build, so collapse-to-rescan is the shipped fallback. Third-party notices and provenance records remain in the repository; obligations for redistributing bundled binaries are separate from the source-only GitHub publication policy. Binutils 2.47-4 remains unpatched; CVE-2026-90801 is no longer a 0.8.2 blocker within the owner-accepted compiler-generated COFF scope (not an upstream fix). MSYS2 still lists it on 2.47-5 and Debian still reports 2.47.50.20261212-1 as unfixed. The Windows `ReplaceFileW` destination-leaf race and POSIX filesystems lacking atomic exchange are documented limitations; POSIX saves fail closed. See the [engineering audit](../explanation/ide-engineering-audit.md) and [release manifest](../../../RELEASE_MANIFEST.txt) for current evidence.

## Known limitations

- ANSI/code-page files must be converted to UTF-8 or UTF-16 first. The editor does not guess an encoding when there is no BOM, avoiding silent text corruption.
- Binary formats are not displayed or edited.
- File watching is unavailable in the MSYS2 wxWidgets build; collapse and re-expand a project folder to rescan it.
- Syntax highlighting for other languages, semantic completion, symbol indexing, rename/refactor and debugging are not available yet.
- Files larger than 16 MiB are intentionally not loaded; use an external viewer or split the file to stay within the memory budget.

## Frontend implementation and notices

RBL Studio has one native desktop frontend: the C++20/wxWidgets 3.2/Scintilla
GUI in `rbl-ide/wx-ui/` with the separate Rust `rbl-studio-worker`. The Cargo
workspace builds only that worker, and the launchers have no fallback executable.

The frontend's implementation, build instructions, historical test
records and remaining engineering acceptance items are maintained in
[`rbl-ide/wx-ui/README.md`](../../../rbl-ide/wx-ui/README.md). Corresponding-source
archives are not GitHub source-release deliverables or release gates. Keep the
[`wx third-party inventory`](../../../rbl-ide/wx-ui/THIRD_PARTY_NOTICES.md)
and applicable license notices with the repository; binary redistribution
obligations, if any, are a separate matter.
## Historical IDE acceptance record - 2026-11-11

Windows SaveDocument passed 27/27 with an isolated fixture. Resource smoke runs passed at 60, 120 and 300 seconds using 32 documents, the path-backed `resource-task.rbl`, all four task types and graceful GUI/worker shutdown. The 300-second run completed 84 cycles (316 samples); peak process-tree working set was 282.7 MiB, private bytes 208.0 MiB, handles 1,243, GDI/USER objects 441/132 and maximum UI ping 0.9 ms.

Historical checkpoint (2026-11-11): the earlier 7,200-second attempt failed before sampling because notebook focus was not acquired. The user has since confirmed a successful two-hour soak; current status is PASS by user confirmation. The old attempt remains historical and does not override the later result. Pristine-VM and interactive Flatpak GUI/portal checks remain unverified.

The Windows orphan-temp cleanup edge is fixed by delete-on-handle cleanup; if cleanup itself fails, the retained path is reported. At that 2026-11-11 checkpoint, the `ReplaceFileW` destination-leaf race and CVE-2026-90801 were recorded as release blockers; the current documented boundaries are summarized above and in the current release manifest. See the Gate E review and release manifest for evidence.
