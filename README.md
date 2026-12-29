<!-- Last verified: RBL 0.8.2 | 2026-12-29 | published as v0.8.2 -->

# RBL — Reiwa Bat Language
*(the title-name will likely change in future)*

**RBL is a native compiled programming language and development toolchain.** It includes a C bootstrap compiler that generates x86-64 assembly directly, platform runtimes for Linux and Windows, a graphical IDE, a project-oriented command-line interface, regression tests and benchmark tools.

<p align="center">
  <strong>Documentation target: RBL 0.8.2</strong>
  ·
  <a href="docs/README.md">Documentation</a>
  ·
  <a href="examples/beginner/README_ENG.md">Beginner course</a>
  ·
  <a href="docs/eng/tutorials/README.md">0.8.x tutorials</a>
  ·
  <a href="docs/ru/README.md">Русская документация</a>
</p>

## Quick start

From the repository root, check the toolchain and run an example:

```bash
python3 rbl.py version
python3 rbl.py doctor
python3 rbl.py run examples/test.rbl
```

Create and run a project (PowerShell: use `python` instead of `python3`):

```bash
python3 rbl.py new hello
cd hello
python3 ../rbl.py run
```

The relative `../rbl.py` path assumes `hello` is a direct child of the RBL Studio checkout. For a project created elsewhere, use the `RBL_STUDIO_ROOT` instructions in its generated README.

**RBL Studio 0.8.2 was published on 2026-12-29 as [`v0.8.2`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.2).** It is a major IDE overhaul with the documented technical limitations. The release publishes the tagged repository source tree directly; no separate archive or binary assets are attached. See the [release notes](docs/eng/release-notes.md) and [release manifest](RELEASE_MANIFEST.txt) for scope and verification evidence.

RBL compiles user programs to native executables. **RBL source code is not translated into C**: the compiler parses the language, performs static analysis and selected optimizations, then emits x86-64 assembly. The C compiler is used to build parts of the compiler/runtime toolchain, not to transpile user programs.

---

## Contents

- [Quick start](#quick-start)
- [Project overview](#project-overview)
- [Release version and scope](#release-version-and-scope)
- [Highlights](#highlights)
- [Detailed project workflow](#detailed-project-workflow)
- [A small RBL program](#a-small-rbl-program)
- [Examples](#examples)
- [Language overview](#language-overview)
- [Compiler architecture](#compiler-architecture)
- [Targets and toolchains](#targets-and-toolchains)
- [Runtime and memory](#runtime-and-memory)
- [Standard library](#standard-library)
- [RBL Studio](#rbl-studio)
- [Command-line interface](#command-line-interface)
- [Project layout and manifest](#project-layout-and-manifest)
- [Testing](#testing)
- [Benchmarks](#benchmarks)
- [Documentation](#documentation)
- [Development roadmap](#development-roadmap)
- [Known limitations](#known-limitations)
- [Repository structure](#repository-structure)
- [License](#license)

---

## Project overview

RBL brings together a small programming language, a native compiler/runtime and an integrated development environment.

| Component | Role |
|---|---|
| RBL language | Expressions, functions, control flow, strings and collection types |
| Native compiler | C bootstrap compiler; direct x86-64 assembly generation |
| Linux runtime | Hand-written x86-64 assembly runtime |
| Windows runtime | C platform runtime built for Windows |
| Shared container runtime | C implementation of lists, dictionaries, tuples and container collection |
| RBL Studio | Optional native wxWidgets desktop IDE |
| Project CLI | Project creation, checking, building, running, formatting and diagnostics |
| Tests and benchmarks | Regression, standard-library, backend differential and performance tooling |

The compiler frontend and code generator are shared between targets where possible. Platform-specific runtime functions, object formats, assembler/linker invocation and system integration are handled by the corresponding target path. Linux uses the app-local Clang integrated assembler and LLD; Windows uses the bundled GNU assembler and MinGW GCC linker driver.

### Current version

The repository/compiler version is **RBL 0.8.2**, declared by [`VERSION`](VERSION) and the Cargo package manifest. Newly created user projects start with their own package version, `0.1.0`; this is independent of the compiler version.

- [`RELEASE_MANIFEST.txt`](RELEASE_MANIFEST.txt) records the 0.8.2 release scope, verification evidence, disclosed limitations and publication status.

The release version retains the established language/runtime contract and focuses on native IDE workflow completion and additional compiler fast paths. The sections below describe implemented behavior, not planned features.

---

## Release version and scope

RBL 0.8.2 is a single-file language and native compilation toolchain. Its compiler implementation is split across C translation units. The current implementation includes:

- Signed 64-bit integers, binary64 floating-point values, booleans, strings, `Unit` and `null`.
- Functions, recursion, typed function parameters and return statements.
- Conditional expressions, `if`/`elif`/`else`, `switch`, range loops, condition loops, `break` and `continue`.
- Lists, dictionaries, tuples and record-like `struct` declarations with receiver-method syntax.
- String concatenation, escape sequences, multiline strings and f-string interpolation with bounded format specifications.
- Global built-ins and the `rbl.io`, `rbl.math`, `rbl.string`, `rbl.fs`, `rbl.time` and `rbl.random` namespaces.
- Linux x86-64 ELF64 and Windows x86-64 PE/COFF native executable targets.
- A project CLI, optional graphical IDE, regression suite and benchmark runners.

RBL 0.8.2 uses **Runtime ABI 1.2.0**, versioned independently from the language/compiler version. Generated executables embed their required ABI descriptor and validate it before entering RBL `main`; see the [Runtime ABI reference](docs/eng/reference/runtime-abi.md).

The exact language contract is documented in the [syntax reference](docs/eng/reference/syntax.md). The [limitations reference](docs/eng/reference/limitations.md) distinguishes implemented behavior from features that are not available yet.

---

## Highlights

### Direct native compilation

```text
RBL source
    |
    v
UTF-8 lexer
    |
    v
Recursive-descent parser
    |
    v
AST
    |
    v
Static analysis and conservative optimizations
    |
    v
x86-64 assembly
    |
    v
                  target assembler + linker
    |
    v
Platform runtime + system libraries
    |
    v
Native executable
```

There is no generated C program between RBL source and assembly output.

### Two x86-64 operating-system targets

| Target | Executable format | Platform runtime |
|---|---|---|
| Linux x86-64 | ELF64 | `runtime/rbl_runtime.s` |
| Windows x86-64 | PE/COFF | `runtime/rbl_runtime_win.c` |

Both targets use `runtime/rbl_containers.c` for the shared container implementation.

### Native IDE and CLI

RBL Studio is a native wxWidgets/Scintilla IDE with a separate Rust worker; the
`rbl.py` CLI provides project creation and compiler/toolchain commands. The IDE
supports multi-tab editing, navigation, diagnostics, Run/Build/Check, interactive
stdin and integrated tests. See [RBL Studio](#rbl-studio) and the
[CLI reference](docs/eng/reference/cli.md) for details.

### Regression-oriented development

The repository includes direct compiler regression cases, standard-library smoke tests and a differential runner for comparing Linux and Windows execution paths where their behavior is expected to match.

---

## Detailed project workflow

### Requirements

The required toolchain depends on the target.

| Environment | Main requirements |
|---|---|
| Linux x86-64 CLI/compiler | Portable build/install: bundled CPython 3.14.10, Clang integrated assembler and LLD; system libc/libm remain required. GNU Binutils and system Python are not required. Source checkout/development: Python 3.9+ |
| Windows x86-64 CLI/compiler | Portable build/install: bundled CPython 3.14.10 and repository MinGW-w64/UCRT64 linker+assembler bundle. Source checkout/development: Python 3.9+; MSYS2 is needed for developer bootstrap/rebuilds or when using an external toolchain. |
| Windows with WSL | Windows host, WSL distribution with the Linux build tools, and the configured native/WSL integration |
| Linux desktop IDE (native shell installer) | Verified Ubuntu 24.04 build/install path using system wxWidgets 3.2.4 (STC/AUI); host GTK 3 and X11/Wayland display runtime remain required. The app-local wxWidgets build mode is a separate option |
| Linux desktop IDE (Flatpak) | Flatpak plus the automatically installed GNOME Platform 51 runtime; GTK is supplied inside the sandbox, and wxWidgets/CPython/LLVM are app-local |
| Windows desktop IDE | wxWidgets/MinGW runtime DLLs and app-local CPython 3.14.10 are included in the build/install payload |

The Windows 0.8.2 desktop IDE and CLI/compiler payload requires **Windows 10 or newer**. Windows 7, Windows 8 and Windows 8.1 are unsupported. This requirement follows the bundled CPython 3.14.10 and current MinGW-w64/UCRT64 toolchain; wxWidgets' standalone compatibility does not establish compatibility of the complete application bundle.

The Linux wxWidgets GUI + Rust worker build and native shell install path have been verified on Ubuntu 24.04 using system wxWidgets 3.2.4 (`RBL_USE_SYSTEM_WX=1`). GTK 3 and the host display stack remain runtime dependencies in this mode. The Flatpak payload was built and installed locally; sandbox CLI checks passed. Interactive Flatpak GUI startup, display integration, file dialogs/portals and Flathub publication are not claimed as accepted. Neither native Linux verification nor Flatpak checks establish compatibility with arbitrary distributions.

On Windows, the toolchain driver supports automatic selection, native Windows compilation and WSL fallback. Native Windows compilation does not require WSL when the MinGW-w64 toolchain is available.

For exact prerequisites and troubleshooting, see the [Windows and WSL guide](docs/eng/how-to/windows-toolchain.md).

### Get the repository

```bash
git clone https://github.com/Reiwa-111/RBL.git
cd RBL
```

The root [`VERSION`](VERSION) file identifies the version in the checked-out tree. Historical tag details are kept in the release records rather than in this setup guide.

### Check the toolchain

Linux:

```bash
python3 rbl.py doctor
python3 rbl.py version
```

Windows PowerShell:

```powershell
python rbl.py doctor
python rbl.py version
```

`doctor` reports the active backend and checks the compiler, assembler, linker and configured platform integration.

### Run an example

Linux:

```bash
python3 rbl.py run examples/test.rbl
```

Windows PowerShell:

```powershell
python rbl.py run examples\test.rbl
```

### Create a project

Run from the repository checkout:

```bash
python3 rbl.py new hello
cd hello
python3 ../rbl.py run
```

In Windows PowerShell:

```powershell
python rbl.py new hello
cd hello
python ..\rbl.py run
```

The project is created with an `rbl.toml` manifest and a starter source file at `src/main.rbl`.

**CLI invocation note:** RBL does not install a global `rbl` executable. Use `python3 rbl.py` on Linux/WSL or `python rbl.py` in PowerShell from the checkout root. From another project directory, invoke the script by its relative or absolute path. The repository also contains Bash and Windows wrapper scripts.

For a guided introduction from the first program through core language features, follow the [20-lesson beginner course](examples/beginner/README_ENG.md).

---

## A small RBL program

```rbl
func square(value int) int (
    return value * value
)

func main() (
    set total = 0

    for (i in 1..=5) (
        let total += square(i)
    )

    print("sum of squares:", total)
)
```

Expected output:

```text
sum of squares: 55
```

This example uses:

- `func` to declare a function.
- A typed function parameter (`value int`) and return annotation (`int`).
- `set` to declare a variable.
- `let` to update an existing variable.
- An inclusive range (`1..=5`).
- `return` to return a value from a function.

Save it as `hello.rbl` and run it through the CLI:

```bash
python3 rbl.py run hello.rbl
```

More examples and precise syntax rules are available in the [20-lesson beginner course](examples/beginner/README_ENG.md) and [syntax reference](docs/eng/reference/syntax.md).

---

## Examples

The [`examples/`](examples/README.md) directory contains **60 standalone RBL programs**: a 20-lesson beginner course, introductory and compatibility examples, a compiler-lookup demonstration, eight focused examples retained from the 0.8.1 line, and algorithmic, numerical, statistical, simulation, formatting and image-generation workloads. The catalog identifies the older examples separately.

### Learn RBL through 20 short lessons

The [20-lesson beginner course](examples/beginner/README.md) pairs short explanations with runnable `.rbl` files. It progresses from variables and control flow to functions, collections, strings, files, recursion and standard-library APIs.

- **[Русское руководство](examples/beginner/README_RUS.md)** · [English guide](examples/beginner/README_ENG.md)

Run any lesson from the repository root, for example:

```bash
python3 rbl.py check examples/beginner/01_hello_variables.rbl
python3 rbl.py run examples/beginner/01_hello_variables.rbl
```

The [example catalog](examples/README.md) documents the remaining programs, output formats, assumptions and platform-specific run commands. Several numerical and simulation examples emit CSV or plain-text PGM (P2) data to standard output.

```bash
python3 rbl.py run examples/simulations/double_pendulum.rbl > double_pendulum.csv
python3 rbl.py run examples/fractals/mandelbrot_256.rbl > mandelbrot_256.pgm
```

An optional Python visualization pipeline converts the scientific examples into PNG images, GIF animations and 2D/3D plots:

```bash
python3 -m pip install -r requirements-visualize.txt
python3 tools/visualize_examples.py
```

Generated images, animations and plots are saved under `build/visualizations/`. The [example catalog](examples/README.md) describes the visualizer's outputs and options.

---

## Language overview

This section is an introduction, not a replacement for the [complete syntax reference](docs/eng/reference/syntax.md).

### Values and variables

The language/runtime supports:

| Value | Description |
|---|---|
| `int` | Signed 64-bit integer |
| `float` | IEEE-754 binary64 floating-point value |
| `bool` | `true` or `false` |
| `string` | UTF-8 string |
| `Unit` | No meaningful return value |
| `null` | A distinct null value |
| list | Mutable indexed sequence |
| dictionary | Mutable key/value mapping |
| tuple | Ordered immutable sequence |
| struct instance | Record-like value represented by a dictionary |

Variables are declared and updated explicitly:

```rbl
set count = 10
let count = 11
let count += 4
let count++
```

- `set name = expression` declares a new variable.
- `let name = expression` updates an existing variable.
- Duplicate declarations and updates to unknown names are errors.

The language has dynamically typed runtime values. Function parameters can declare types, and argument values are checked when a function is called. This does not mean that RBL 0.8.2 has a complete static type system.

### Functions

```rbl
func add(a int, b int) int (
    return a + b
)

func main() (
    print(add(20, 22))
)
```

Functions support parameters, return values and recursion. Parameter types are declared after parameter names. Return annotations are parsed and used for limited compiler analysis, but the returned value is not checked against the annotation.

### Control flow

Conditional blocks use parentheses:

```rbl
if (score >= 90) (
    print("high")
) elif (score >= 60) (
    print("medium")
) else (
    print("low")
)
```

Range loops can be exclusive or inclusive:

```rbl
for (i in 0..5) (
    print(i)
)

for (i in 0..=5) (
    print(i)
)
```

`for (item in values)` iterates over a list or tuple. `break` exits the innermost loop and `continue` advances to its next iteration. RBL also supports condition loops and `switch`.

### Collections

Lists:

```rbl
set values = [10, 20, 30]
print(values[0])
let values[1] = 25
print(len(values))
```

Dictionaries:

```rbl
set config = {"mode": "safe", "retries": 3}
print(config["mode"])
let config["retries"] = 4
print("mode" in config)
```

Tuples:

```rbl
set pair = (10, 20)
print(pair[0])
```

Struct declarations and receiver-method syntax are available:

```rbl
struct Point (
    x int
    y int
)

func (p Point) move(dx int, dy int) (
    let p.x = p.x + dx
    let p.y = p.y + dy
)

func main() (
    set p = Point(3, 4)
    p.move(1, 2)
    print(p.x, p.y)
)
```

**Struct implementation note:** struct instances use dictionary storage. Field type annotations are parsed for syntax only; receiver annotations are not runtime type checks. Receiver methods are lowered to ordinary function calls with the receiver as their first argument. There is no separate runtime class identity or full object type system.

### Strings

RBL supports ordinary string literals, escape sequences, multiline strings, expression interpolation and bounded f-string format specifications:

```rbl
set name = "RBL"
set version = 7
print(f"{name} v0.{version}")
print(f"answer={42:>8d}; pi={3.14159:.2f}")
```

Triple quotes create multiline strings:

```rbl
set message = """
first line
second line
"""
```

F-string format specifications support the bounded grammar documented in the [syntax reference](docs/eng/reference/syntax.md). The [formatting example](examples/strings/fstring_formatting.rbl) demonstrates alignment, fill, width, precision and numeric bases. Nested/dynamic specs, sign flags, grouping and locale controls remain unsupported. Runtime strings are NUL-terminated, so embedded NUL escapes are rejected.

### Operators and evaluation details

RBL supports arithmetic, comparisons, logical operators, membership (`in`) and identity (`is`). The `%` operator is integer-only; use the global `fmod` function for floating-point remainder. For lists and tuples, `in` checks immediate scalar elements and skips nested containers; dictionary membership checks keys.

Some semantic boundaries matter:

- `and` and `or` evaluate both operands; they do not short-circuit.
- `null` and `Unit` are distinct values.
- A missing dictionary key evaluates to `Unit`, not `null`.
- List indexing is zero-based and requires an in-range integer.
- Negative indexing, slices, tuple destructuring and list concatenation with `+` are not implemented.

The [syntax reference](docs/eng/reference/syntax.md) describes these behaviors and their error cases in detail.

---

## Compiler architecture

RBL 0.8.2 uses a modular C bootstrap compiler:

```text
compiler/common.c       # diagnostics, allocation helpers and hashing
compiler/lexer.c        # UTF-8 lexer
compiler/ast.c          # AST nodes and vector helpers
compiler/parser.c       # recursive-descent parser
compiler/sema.c         # semantic/type analysis and symbol indexes
compiler/codegen.c      # direct x86-64 assembly backend
compiler/driver.c       # compiler CLI and pipeline orchestration
compiler/rblc_internal.h # private compiler data structures and interfaces
```

The compiler is built from separate C translation units with shared private
interfaces in `rblc_internal.h`. Its pipeline is lexing, parsing, semantic
analysis, code generation, then assembly and linking. The same frontend and
code generator serve Linux and Windows; semantic analysis determines whether a
fast path is safe before code generation. See the [architecture explanation](docs/eng/explanation/architecture.md)
for the module dependency graph.

1. Read and tokenize the RBL source.
2. Parse tokens into an abstract syntax tree.
3. Perform static checks and conservative analysis.
4. Apply eligible scalar and loop fast paths.
5. Emit target-specific x86-64 assembly.
6. Assemble and link the program with the matching runtime.

The compiler applies conservative scalar and loop optimizations when their
preconditions are proven; otherwise it uses the general tagged runtime path.
There is no explicit RBL IR/CFG or whole-function register allocator in 0.8.2.
See [optimization details](docs/eng/explanation/optimization.md).

---

## Targets and toolchains

### Linux x86-64

Linux executables use ELF64.

Main components:

```text
Compiler:       bin/linux-x86_64/rblc-asm
Platform runtime: runtime/rbl_runtime.s
Shared containers: runtime/rbl_containers.c
Assembler:      Clang 23.1.5 integrated assembler (app-local)
Linker:         LLD 23.1.5 (app-local)
Libraries:      libc and libm
```

The build path emits assembly, uses Clang's integrated assembler to create an ELF object and links it with app-local LLD, the Linux runtime objects and system libraries. The installer verifies both tools are present; packaged launchers require the bundled toolchain and do not silently fall back to system GNU Binutils. The LLVM binary requires GLIBC 2.27 and a host `libstdc++` exposing `GLIBCXX_3.4.22`. The native GUI binary may have a higher host baseline depending on its build environment; Flatpak uses its own runtime ABI.

### Windows x86-64

Windows executables use PE/COFF.

Main components:

```text
Compiler:       bin/win-x86_64/rblc-asm.exe
Platform runtime: runtime/rbl_runtime_win.c
Shared containers: runtime/rbl_containers.c
Toolchain:      MinGW-w64 (GCC + GNU assembler)
```

MinGW-w64 GCC builds the Windows runtime objects and acts as the linker driver. Generated RBL program code remains assembly; the compiler does not translate the program to C.

### Native Windows and WSL

On Windows, the toolchain driver can use the native MinGW-w64 path or WSL. Automatic mode prefers the native toolchain when available and can use WSL as a fallback.

The repository includes a private 43-file MinGW-w64/UCRT64 subset (about 21.8 MB) for ordinary Windows RBL user-program assembly and linking. It deliberately omits GCC's C frontend and headers, so it is not sufficient to rebuild the bootstrap compiler or to build the Rust IDE itself. Package versions and third-party license notices are documented in [`THIRD_PARTY_NOTICES.md`](toolchain/windows-x86_64/THIRD_PARTY_NOTICES.md).

Relevant configuration includes:

- `RBL_TOOLCHAIN` — toolchain selection override.
- `RBL_WSL_DISTRO` — WSL distribution selection; the documented default is `Ubuntu-24.04`.

For setup, supported modes and troubleshooting, see the [Windows toolchain guide](docs/eng/how-to/windows-toolchain.md).

---

## Runtime and memory

General runtime values use a tagged representation; selected, proven-safe
integer/Boolean fast paths use unboxed machine values. Lists, dictionaries,
tuples and dynamic strings are managed by a conservative, non-moving
mark-and-sweep collector. Stack scanning can retain unreachable allocations
when stale pointer-shaped values remain in memory. Only the generated RBL
entry thread's stack and reachable containers are roots; native heap/global
storage and other threads are not scanned. Runtime state is process-global
and unsynchronized.

Platform-observable values differ: `rbl.time.now_ms()` uses different clock
sources, `rbl.fs.cwd()` returns native paths, and pseudorandom sequences are
not expected to match between Linux and Windows. See the [execution model](docs/eng/explanation/execution-model.md)
and [Runtime ABI reference](docs/eng/reference/runtime-abi.md).

---

## Standard library

Built-ins and namespace functions are provided by the compiler/runtime. They are available without a source-level `import` statement.

Global built-ins include `print`, `len`, `input`, `read_file`, `write_file`,
numeric conversions and common math functions. The namespace APIs are:

| Namespace | Functionality |
|---|---|
| `rbl.io` | Input, prompts and text file I/O |
| `rbl.math` | Math functions and the `pi` / `e` constants |
| `rbl.string` | String length, ASCII case conversion, trimming and search |
| `rbl.fs` | File existence, deletion and current working directory |
| `rbl.time` | Millisecond clock value and sleep |
| `rbl.random` | Pseudorandom integer, float and Boolean values |

`rbl.math.pi` and `rbl.math.e` are predefined floating-point constants, not
functions or user-declared globals. For example: `2.0 * rbl.math.pi * radius`.
Logging helpers are also available:

```rbl
warn.log("message")
error.log("message")
```

Important caveats:

- `rbl.string.upper()` and `lower()` perform ASCII case conversion, not full Unicode case mapping.
- `len()` counts UTF-8 code points when string data is valid UTF-8. `input()` and file-reading functions do not validate the input encoding.
- The pseudorandom generator is not cryptographically secure.
- Clock behavior and random sequences differ by platform.
- Namespace names are compiler/runtime built-ins; they are not user-defined source modules.

For function details and platform behavior, see the [standard-library reference](docs/eng/reference/standard-library.md).

---

## RBL Studio

RBL Studio is the optional native IDE: a C++20 wxWidgets 3.2 / Scintilla GUI
paired with a separate Rust `rbl-studio-worker`. The worker launches the Python
`tools/rbltool.py` backend; Python handles compiler and toolchain work, not GUI
rendering. App-local builds use CPython 3.14.10, while a source checkout needs
Python 3.9+ for development. This is the only desktop frontend; it does not
embed Chromium, Electron or WebView.

The Windows checkout includes the GUI and worker under `bin/win-x86_64/studio/`, app-local CPython under `runtime/python` and the MinGW-w64 user-program toolchain under `toolchain/`. Launch the GUI with `RBLStudio.cmd`; `RBLStudio.vbs` starts it without showing a console, and `rbl.cmd` is the CLI wrapper.

The first-run wizard checks the application root, worker, Python runtime and compiler toolchain, stores per-user preferences and can run Install / Repair when a complete installer payload is present. It is also available later from Settings. The Linux native GUI and shell installer were verified on Ubuntu 24.04 with system wxWidgets 3.2.4; host GTK 3 and the display stack remain required. Flatpak payload and sandbox CLI checks passed on the 0.8.1 baseline, but interactive Flatpak GUI/portal acceptance and Flathub publication are not claimed. Compatibility with arbitrary Linux distributions is not established.

See the [wx frontend guide](docs/eng/how-to/ide.md), [engineering audit](docs/eng/explanation/ide-engineering-audit.md), [third-party inventory](rbl-ide/wx-ui/THIRD_PARTY_NOTICES.md) and [Rust worker license inventory](rbl-ide/wx-ui/RUST_DEPENDENCY_NOTICES.md).

### Build, install and launch

The current 0.8.2 working checkout contains the Windows GUI and worker payload: start
`RBLStudio.cmd` from the project root (it launches
`bin\win-x86_64\studio\rbl-studio-wx.exe`). The build and
installer steps below are optional, for developers and clean rebuilds.

Build from a developer checkout:

Both builds require CMake, a C++20 compiler and the Rust toolchain. Windows
development builds additionally require MSYS2 UCRT64 and the Rust GNU target.
See the [Windows toolchain guide](docs/eng/how-to/windows-toolchain.md) for
maintainer setup. The Linux native build was verified on Ubuntu 24.04 using
system wxWidgets 3.2.4 and GTK 3 development files:

```powershell
.\tools\build_wx_ide.ps1
```

```bash
RBL_USE_SYSTEM_WX=1 ./tools/build_wx_ide.sh
```

When a staged application payload is absent, developer launchers use the last
successful wx build recorded by the build script. They do not fall back to egui.

Linux:

```bash
bash RBLStudio.sh
```

Windows PowerShell:

```powershell
.\RBLStudio.cmd
```

User-scope installation (optional):

```powershell
.\installer\install_windows.ps1
```

```bash
./installer/install_linux.sh
```

Uninstall with the installed `Uninstall-RBLStudio.ps1` or
`Uninstall-RBLStudio.sh` script. Updates preserve the previous installation in
a timestamped backup; uninstall removes only manifest-owned program files and
leaves unrelated files/settings/workspaces untouched. See the IDE guide for
isolated `-NoRegister` / `--no-register` test modes and prerequisites.

### Main capabilities

- Multi-tab source editor.
- Line numbers, RBL syntax highlighting, scope guides and structural block folding.
- Undo/redo, configurable themes and editor settings.
- Syntax checking and diagnostics in the Problems panel.
- Build/run workflow, streamed program output and interactive stdin for `input()`.
- Generated assembly preview.
- Test and benchmark integration.
- Toolchain diagnostics and environment inspection.

### Keyboard shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+N` | New file |
| `Ctrl+O` | Open file |
| `Ctrl+S` | Save |
| `F5` | Run active `.rbl` file |
| `Ctrl+B` | Build |
| `F7` | Check source |
| `Ctrl+P` | Quick Open |
| `Ctrl+Shift+F` | Find in Files |
| `Ctrl+Shift+P` | Command Palette |
| `Ctrl+T` | Run tests |
| `Ctrl+Shift+T` | Run benchmarks |
| `Ctrl+W` | Close current tab |

The exact UI can evolve between Studio builds. For the current launch, shortcut and diagnostic workflow, see the [RBL Studio guide](docs/eng/how-to/ide.md).

---

## Command-line interface

The main project/toolchain entry point is `rbl.py`. It is a Python script in the repository, not a globally installed command.

### Commands

| Command | Purpose |
|---|---|
| `version` | Print the version from the root `VERSION` file |
| `doctor` | Check the active compiler and platform toolchain |
| `bootstrap` | Force a rebuild of compiler/runtime bootstrap artifacts |
| `env` | Print RBL root, project root and Python executable |
| `new NAME [--path DIR]` | Create a new project |
| `init` | Initialize the current directory |
| `check [FILE]` | Run frontend, analysis and assembly generation without linking |
| `build [FILE]` | Compile, assemble and link an executable |
| `run [FILE]` | Build and run a program |
| `asm [FILE]` | Generate and display assembly |
| `test` | Run regression, standard-library/input, build-cache isolation, Linux Runtime call-alignment, Runtime ABI, string ownership/OOM, I/O-under-GC and diagnostics tests |
| `bench` | Run the portable RBL-only benchmark suite |
| `bench5way [--reps N] [--warmups N] [--cpu N]` | Run the five-implementation Linux/WSL comparison (`bench3way` remains a legacy alias) |
| `diff [--a MODE] [--b MODE] [PATH ...]` | Compare two backend modes |
| `fmt [FILE] [--check]` | Format a file or check formatting |
| `doc [FILE] [-o FILE]` | Generate a simple function-declaration listing |
| `clean` | Remove only the RBL Studio compiler cache at `build/cache/sources/` |

Examples from the repository root:

Linux:

```bash
python3 rbl.py check examples/test.rbl
python3 rbl.py build examples/test.rbl
python3 rbl.py run examples/test.rbl
python3 rbl.py test
python3 rbl.py bench
```

Windows PowerShell:

```powershell
python rbl.py check examples\test.rbl
python rbl.py build examples\test.rbl
python rbl.py run examples\test.rbl
python rbl.py test
```

When a source file is omitted, the CLI uses `package.entry` from `rbl.toml`, defaulting to `src/main.rbl`. If the selected file does not exist but a root-level `main.rbl` exists, the driver can use that file.

### Important command boundaries

- `check` processes the source, performs analysis and generates assembly, but does not invoke the assembler/linker or produce an executable.
- `test` runs tests belonging to the RBL checkout. It is not a universal test runner for arbitrary projects.
- `clean` removes only `build/cache/sources/` under the RBL Studio checkout. It preserves `build/output/` (IDE, worker and bootstrap outputs), the current project's build directory and other build evidence. Use `make clean-cache` for the cache alone and `make clean-build` for build outputs; `make clean` is equivalent to `make clean-build` and never removes the cache.

For full argument details, see the [CLI reference](docs/eng/reference/cli.md).

---

## Project layout and manifest

A project uses an `rbl.toml` file:

```toml
[package]
name = "hello"
version = "0.1.0"
entry = "src/main.rbl"
```

| Field | Meaning |
|---|---|
| `package.name` | Project/package name |
| `package.version` | Version of the user project |
| `package.entry` | Entry source path, relative to the project directory |

The default entry is `src/main.rbl`. The default version for a newly generated project is `0.1.0`, independent of the installed RBL compiler version.

Build output is stored under:

```text
build/
```

A typical generated build contains assembly, object files and a native executable.

**Manifest limitation:** `rbl.toml` is not yet a dependency manifest. RBL 0.8.2 does not resolve packages, download dependencies or compile imported user modules. Its currently supported package fields are `name`, `version` and `entry`.

See the [manifest reference](docs/eng/reference/manifest.md) and [project workflow guide](docs/eng/how-to/project-workflow.md).

---

## Testing

The repository includes a direct compiler regression suite, separate standard-library/input checks and a differential runner.

### Run the main suites

From the repository root:

```bash
python3 rbl.py test
```

Equivalent individual checks:

```bash
python3 tests/run_tests.py
python3 tests/test_stdlib.py
python3 tests/test_build_cache.py
python3 tests/test_asm_call_alignment.py
python3 tests/test_runtime_abi.py
python3 tests/test_string_ownership.py
python3 tests/test_string_io_gc.py
python3 tests/test_diagnostics.py
```

`python rbl.py test` also runs build cleanup, GC safe-point code generation, streamed tool output, bundled-toolchain and manifest checks, the Linux launcher, POSIX metadata and wx filesystem-security/worker-lifecycle checks, DPI static checks, and (on Windows) registry/save-cleanup tests. Some checks are platform-gated and report explicit skips. `make test` is a smaller compiler/Runtime subset, not an alias for the complete CLI suite.

The [diagnostics reference](docs/eng/reference/diagnostics.md) documents compiler-stage labels, source-coordinate behavior, excerpt/caret rendering and the focused negative/edge-case suite.

In Windows PowerShell:

```powershell
python rbl.py test
```

Current RBL 0.8.2 verification snapshot (2026-12-29):

- Windows: 64/64 direct RBL regression cases, 63/63 compiler diagnostics,
  CTest 16/16, native worker tests 33/33, Clippy clean, wx visual checks 47/47,
  DPI static checks 12/12, theme smoke 6/6 and close probes 6/6.
- Corpus: 131 source files (60 examples and 71 compiler-test sources); 124
  positive sources assembled and 7 expected rejects. The uppercase `.RBL`
  fixture is plain-text IDE search data and is excluded.
- WSL Ubuntu 24.04: worker tests 35/35, Clippy clean and lifecycle checks
  22/22. Live keyboard-only Quick Open passed against the shipped Windows GUI.
- Documentation validation: 104 Markdown files, 517 relative links, no missing
  targets or bad fragments, and matching RU/EN heading hierarchies.

The user confirms PASS for the 0.8.2 live DPI acceptance, the 7,200-second
resource soak and Linux CTest after the December changes; their raw artifacts
were not independently re-audited here. The live ENOSPC retry test passed
byte-for-byte; only the pristine-VM check is excluded as infeasible and is not
marked as passed. The two worker P2 implementation
findings now have fixes: active snapshot tasks hold a cross-process lifecycle
lock using a snapshot prefix that legacy workers do not match, and dropped
output is reported to the GUI through a task-scoped output_truncated event.
A native Windows Release rebuild replaced both installed IDE executables.
Windows CTest passed 16/16; the native worker suite passed 33/33, including
real cross-process LockFileEx contention. Native NDJSON lifecycle,
backpressure/recovery, shutdown ordering and GUI-worker startup all passed.
Both RBLStudio.cmd and RBLStudio.vbs were tested with a Unicode filename
containing spaces; the VBS launcher was corrected to show the IDE window.
The installed binaries match the staged build hashes, and the original EXEs
are preserved under build/output/backup-win-native-20261229. GUI automation
verified the visible output-truncation warning, exact totals, request scoping,
and normal-task behavior with a synthetic worker; the real worker's loss
accounting is covered separately by its backpressure stress test. The pristine-VM
check remains excluded as infeasible and is not marked as passed. Version 0.8.2
is ready for the defined source-tree release scope with disclosed limitations;
clean-machine installation acceptance and legal sign-off are not claimed.
Worker startup now prefers the launcher's valid worker path over a stale saved
`WorkerPath`, repairs the preference automatically, and keeps GUI/worker builds
paired. The current launcher pointer targets `bin/win-x86_64/studio`, which
contains only the 2 runtime executables and 19 required DLLs. A live test through
`RBLStudio.cmd` confirmed stale-path recovery and worker startup.
See the [release manifest](RELEASE_MANIFEST.txt) for evidence and dispositions.

The regression cases cover arithmetic, floats, strings, function behavior, evaluation order, loops, ranges, containers, `null`, standard-library behavior and known compiler defects. The runner uses timeouts so a program that unexpectedly loops forever does not hang the complete suite.

### Differential testing

On Windows, with WSL and native MinGW-w64 available:

```powershell
python tests\differential.py --a wsl --b native
```

The differential runner compares deterministic programs and expected compiler/runtime failures across the selected backends. Random or platform-dependent cases are checked for successful build/exit without requiring identical output. It does not recursively execute all examples by default; pass a directory or explicit `.rbl` paths to change its input set.

Run the tracked source corpus checker on the active backend with `python tests/check_corpus.py`; use `RBL_TOOLCHAIN=wsl` on Windows to check Linux/WSL. Run `python tests/check_documentation.py` to validate relative links, heading fragments and RU/EN page structure.

For a complete testing workflow, see the [testing guide](docs/eng/how-to/testing.md).

---

## Benchmarks

The repository provides two different benchmark suites. Their measurements should not be mixed because their workloads and timing models differ.

### Portable RBL-only benchmarks

Run:

```bash
python3 rbl.py bench
```

This suite reports build time, complete process run time, startup-baseline-adjusted net time and executable size for RBL workloads.

### Five-implementation comparison

Run on Linux or WSL:

```bash
python3 benchmarks/compare_all.py --warmups 2 --reps 10
```

Or through the CLI:

```bash
python3 rbl.py bench5way --warmups 2 --reps 10
```

The five-way comparison runs RBL, optimized C and C++, CPython and handwritten
x86-64 assembly over synthetic integer workloads. `--cpu N` optionally pins
the run to a CPU where the platform supports affinity. Benchmark measurements
are machine- and workload-specific; consult the [recorded results](benchmarks/RESULTS.md),
[performance audit](benchmarks/PERFORMANCE_AUDIT.md) and
[benchmarking guide](docs/eng/how-to/benchmarking.md) for methodology,
historical results and limitations. Do not compare compiler-build latency
with generated-program runtime: they are different measurements.

---

## Documentation

The documentation is maintained in **English and Russian** and follows [Diátaxis](https://diataxis.fr/). Both editions describe the implemented RBL 0.8.2 language, compiler, runtime and tooling contracts. RBL Studio 0.8.2 was published on 2026-12-29 as [`v0.8.2`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.2).

Start at [`docs/README.md`](docs/README.md) to choose a language.

### English

| Section | Purpose | Main entry |
|---|---|---|
| Beginner course | 20 guided lessons with runnable examples | [Beginner course](examples/beginner/README_ENG.md) |
| How-to | Practical workflows | [Project workflow](docs/eng/how-to/project-workflow.md), [Windows/WSL](docs/eng/how-to/windows-toolchain.md), [IDE](docs/eng/how-to/ide.md), [Testing](docs/eng/how-to/testing.md), [Benchmarking](docs/eng/how-to/benchmarking.md) |
| Reference | Exact language and tool contracts | [Syntax](docs/eng/reference/syntax.md), [Standard library](docs/eng/reference/standard-library.md), [CLI](docs/eng/reference/cli.md), [Diagnostics](docs/eng/reference/diagnostics.md), [Runtime ABI](docs/eng/reference/runtime-abi.md), [Manifest](docs/eng/reference/manifest.md), [Limitations](docs/eng/reference/limitations.md) |
| Explanation | Internal architecture and design trade-offs | [Architecture](docs/eng/explanation/architecture.md), [Execution model](docs/eng/explanation/execution-model.md), [Optimization](docs/eng/explanation/optimization.md), [Performance](docs/eng/explanation/performance.md), [Benchmark results](docs/eng/explanation/performance-results.md), [Design](docs/eng/explanation/design.md), [Roadmap](docs/eng/explanation/roadmap.md) |

### Русский

| Раздел | Назначение | Основные материалы |
|---|---|---|
| Курс для начинающих | 20 уроков с запускаемыми примерами | [Курс для начинающих](examples/beginner/README_RUS.md) |
| How-to | Практические инструкции | [Работа с проектом](docs/ru/how-to/project-workflow.md), [Windows и WSL](docs/ru/how-to/windows-toolchain.md), [IDE](docs/ru/how-to/ide.md), [Тестирование](docs/ru/how-to/testing.md), [Benchmark](docs/ru/how-to/benchmarking.md) |
| Reference | Точный синтаксис и интерфейсы | [Синтаксис](docs/ru/reference/syntax.md), [Стандартная библиотека](docs/ru/reference/standard-library.md), [CLI](docs/ru/reference/cli.md), [Диагностика](docs/ru/reference/diagnostics.md), [Runtime ABI](docs/ru/reference/runtime-abi.md), [Манифест](docs/ru/reference/manifest.md), [Ограничения](docs/ru/reference/limitations.md) |
| Explanation | Архитектура и проектные решения | [Архитектура](docs/ru/explanation/architecture.md), [Модель выполнения](docs/ru/explanation/execution-model.md), [Оптимизации](docs/ru/explanation/optimization.md), [Производительность](docs/ru/explanation/performance.md), [Результаты benchmark](docs/ru/explanation/performance-results.md), [Принципы дизайна](docs/ru/explanation/design.md), [Дорожная карта](docs/ru/explanation/roadmap.md) |

The 0.8.2 development notes and previous 0.8.1 release notes use the **Added**, **Changed** and **Fixed** categories:

- [English release notes](docs/eng/release-notes.md)
- [Заметки о релизах на русском](docs/ru/release-notes.md)

---

## Development roadmap

RBL 0.8.2 is the current final release version. The next approved compiler
milestone is **v0.9.1 — IR specification and verifier**; AST lowering, CFG
construction and backend migration must wait until the IR contract is reviewed
and frozen. The later v1.0 goal is source modules and deterministic multi-file
projects. These are engineering milestones, not release-date promises.

See the [full roadmap](docs/eng/explanation/roadmap.md) or
[дорожную карту на русском](docs/ru/explanation/roadmap.md) for sequencing,
dependencies and completion criteria.

---

## Known limitations

RBL 0.8.2 is a single-source-file language for x86-64 Linux and Windows. It
does not yet provide source imports/modules, user-declared globals, a complete
static type system, exceptions, closures, async/await, a general-purpose FFI
or native plugin ABI. Logical `and` and `or` do not short-circuit. The collector
is conservative, and its reclamation timing is nondeterministic. The random
generator is not cryptographically secure. See the [limitations reference](docs/eng/reference/limitations.md)
for the complete language and runtime contract.

---

## Repository structure

The main directories are `compiler/`, `runtime/`, `rbl-ide/`, `toolchain/`,
`installer/`, `tools/`, `examples/`, `tests/`, `benchmarks/` and `docs/`.
The root `rbl.py` is the project CLI; `VERSION` identifies the source version,
and `RELEASE_MANIFEST.txt` records the release evidence, disclosed limitations
and publication status.

## License

RBL-authored source code and project documentation are licensed under the **Apache License 2.0**. That license does not automatically cover third-party binaries shipped beside the project.

See [`LICENSE`](LICENSE) for the complete license text.

The Windows toolchain is a separately licensed third-party component. Its package versions, observed license metadata and included license texts are listed in [`toolchain/windows-x86_64/THIRD_PARTY_NOTICES.md`](toolchain/windows-x86_64/THIRD_PARTY_NOTICES.md). The bundle includes GPL/LGPL/GCC-exception, ZPL, MIT/BSD, zlib and other applicable notices. This inventory is not a legal opinion: applicable third-party license obligations still matter when redistributing those binaries, but assembling or attaching a corresponding-source archive is not a GitHub source-release requirement. Do not treat the repository's Apache-2.0 license or the SHA-256 manifest as relicensing or legal clearance for third-party binaries.
