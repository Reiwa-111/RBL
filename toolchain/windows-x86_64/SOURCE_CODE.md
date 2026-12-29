# last verified: v0.8.2 | 2026.12.29 | SOURCE URL / HASH INVENTORY AND SOURCE-ONLY RELEASE POLICY

# Windows toolchain corresponding-source inventory

The portable runtime bundle contains 43 redistributable toolchain files and
their applicable license texts. It does **not** contain the corresponding source
archives. The exact package IDs, versions and source-only archive URLs are also
recorded in `msys64/ucrt64/rbl-toolchain-manifest.json`.

The bundled executables were directly queried on Windows: GCC reports
`16.2.0`, GNU assembler reports `2.47.20260726`, and GNU ld reports
`2.47.20260726` when the bundle's `ucrt64/bin` directory is on `PATH`. The
manifest maps these to MSYS2 package versions GCC 16.2.0-4 and Binutils
2.47-4; it also records CRT 14.0.0.r426.g4564ee4b5-1 and the other runtime
packages. The package database itself is not part of this pruned bundle, so most
package-version mappings remain the retained build inventory rather than a fresh
pacman -Q query from this runtime image. zlib was independently updated from
1.3.2-2 to signed MSYS2 package 1.4-2 on 2026-11-10; its .PKGINFO, package
signature and installed DLL hash were checked.

| MSYS2 package | Version | Source-only archive |
|---|---|---|
| `mingw-w64-ucrt-x86_64-gcc`, `...-libgcc` and `...-libstdc++` | `16.2.0-4` | [`mingw-w64-gcc-16.2.0-4.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-gcc-16.2.0-4.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-binutils` | `2.47-4` | [`mingw-w64-binutils-2.47-4.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-binutils-2.47-4.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-crt` | `14.0.0.r426.g4564ee4b5-1` | [`mingw-w64-crt-14.0.0.r426.g4564ee4b5-1.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-crt-14.0.0.r426.g4564ee4b5-1.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-gettext-runtime` | `1.0-1` | [`mingw-w64-gettext-1.0-1.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-gettext-1.0-1.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-libiconv` | `1.19-1` | [`mingw-w64-libiconv-1.19-1.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-libiconv-1.19-1.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-libwinpthread` and `...-winpthreads` | `14.0.0.r426.g4564ee4b5-1` | [`mingw-w64-winpthreads-14.0.0.r426.g4564ee4b5-1.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-winpthreads-14.0.0.r426.g4564ee4b5-1.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-zlib` | `1.4-2` | [`mingw-w64-zlib-1.4-2.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-zlib-1.4-2.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-zstd` | `1.5.7-2` | [`mingw-w64-zstd-1.5.7-2.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-zstd-1.5.7-2.src.tar.zst) |
| `mingw-w64-ucrt-x86_64-windows-default-manifest` | `20260815-1` | [`mingw-w64-windows-default-manifest-20260815-1.src.tar.zst`](https://mirror.msys2.org/mingw/sources/mingw-w64-windows-default-manifest-20260815-1.src.tar.zst) |

## Distribution status

- The 2026-11-11 source audit recorded that exact-version source-only archives
  for the 9 compiler/toolchain package sources and 11 wx/runtime dependency
  sources were downloaded to `build/toolchain-source-audit-20261111/`. The
  audit recorded successful MSYS2 signature verification for all 20 archives,
  the 1.4-2 zlib binary package and the keyring package. Binutils 2.47-4 source
  and binary package signatures were independently verified. The signer
  fingerprint is `5F944B027F7FE2091985AA2EFA11531AA0AA7F57`; it matches the
  lazka developer key published by MSYS2. The archive and log directory is not
  present in the current 0.8.2 checkout; the results below are historical audit
  records, not a claim that those artifacts are available in this working tree.
- The historical audit recorded that upstream source archive hashes matched
  the corresponding PKGBUILD SHA-256 entries for all 17 tarball-based packages.
  It also recorded that the CRT and winpthreads source archives contain the same
  git repository at commit `4564ee4b5063097bf747af3a3f8270a28adff820`, and that
  the public-domain default-manifest archive's genrc.py hash matched its PKGBUILD.
- Exact archive sizes, SHA-256 values, signer fingerprint, package metadata and
  verification evidence are recorded in
  [SOURCE_ARCHIVE_AUDIT.md](SOURCE_ARCHIVE_AUDIT.md).
- The downloaded archives were not embedded in the 43-file runtime toolchain
  subtree or in the Git repository snapshot. The original 2026-11-10 archive
  was lost and superseded by a new verified archive assembled on 2026-11-11 at
  `build/source-material/RBL-0.8.0-Windows-Source-Materials-20261111-final-reviewed.tar.zst`.
  That bundle and the external Gate F records are not present in the current
  checkout. The historical audit reported 55 SHA256SUMS records covering the
  other files: 20 source archives and detached signatures, five signed binary
  packages and audit/manifest material.
- The assembled archive described above is historical audit material and is
  not present in the current checkout. It is not tracked in the repository, not
  copied by the current Windows build/installer, and not included in the 0.8.1
  or 0.8.2 GitHub source-tree release or installed payload.
  The current release policy does not create separate corresponding-source
  archives. Upstream source URLs, package versions and verification evidence
  remain indexed here and in `SOURCE_ARCHIVE_AUDIT.md`.
- The preceding written-offer statement is conditional only: it describes a
  hypothetical distribution that actually includes the complete corresponding-
  source archive as a sibling download/installed source item. It does not describe
  the current 0.8.2 source tree, which does not include such an archive. Any alternative
  source-offer route requires legal review.

These results establish the integrity and correspondence of the historical local
source-material audit set, not a legal certification. No corresponding-source
archive is included in the current Windows payload or GitHub source-tree release.
Third-party obligations that apply to redistributed bundled binaries remain a
separate compliance matter; this inventory is not legal advice.
The links above are source-location references and do not guarantee that
third-party mirrors will retain every historical archive.
