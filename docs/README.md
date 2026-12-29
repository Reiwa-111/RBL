# last verified: v0.8.2 | 2026.12.29 | DOCUMENTATION LANDING PAGE

## RBL documentation

Choose your documentation language:

- **[English](eng/README.md)**
- **[Русский](ru/README.md)**

Both language editions describe the **RBL 0.8.2 language, compiler and runtime contract** and follow the Diataxis structure: tutorial, how-to guides, reference and explanation. Their core page trees use matching names and organization. Internal planning material is not part of the published documentation index.

The repository root [`README.md`](../README.md) provides the project overview and a short CLI quick start. The Linux packaging guide documents the app-local LLVM/wxWidgets toolchain and the Flatpak route for a sandboxed GTK runtime. The published [`RBL Studio 0.8.1 GitHub Release`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.1), release notes and [`RELEASE_MANIFEST.txt`](../RELEASE_MANIFEST.txt) distinguish the final 0.8.2 release version (ready for tagged source-tree publication) from the currently published 0.8.1 release and record verification scope. The 0.8.2 publication date and link are added only after the GitHub release exists.

The bundled Windows MinGW-w64 toolchain, Linux LLVM toolchain, wxWidgets/Scintilla desktop frontend, CPython runtime and Rust worker have separate third-party license/source inventories. See [`toolchain/windows-x86_64/THIRD_PARTY_NOTICES.md`](../toolchain/windows-x86_64/THIRD_PARTY_NOTICES.md), [`rbl-ide/wx-ui/THIRD_PARTY_NOTICES.md`](../rbl-ide/wx-ui/THIRD_PARTY_NOTICES.md), the [Linux packaging/legal inventory](eng/how-to/linux-packaging.md) and the [Rust worker dependency inventory](../rbl-ide/wx-ui/RUST_DEPENDENCY_NOTICES.md); the repository Apache-2.0 license does not relicense these components or third-party crates. Component-specific legal sign-off is still required before public redistribution.
