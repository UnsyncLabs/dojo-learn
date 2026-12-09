<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Third-party software

Dojo's [MIT license](LICENSE) covers the project's own work. Dependencies retain their upstream licenses.

## Browser assets

The installer includes CodeMirror and KaTeX (script, stylesheet, the mhchem chemistry extension and its woff2 fonts). After the learner consents, Dojo downloads Pyodide, its Python standard library, and the Jedi and Parso wheels from the official jsDelivr distribution. Each runtime file is pinned by size and SHA-256. The [vendor downloader](herramientas/descargar_vendor.sh) can also prepare an offline Pyodide copy for development.

| Component | Version | License | Upstream |
| --- | --- | --- | --- |
| PDF.js (pdfjs-dist legacy build, on demand) | 6.5.438 | [Apache-2.0](https://github.com/mozilla/pdf.js/blob/v6.5.438/LICENSE) | [PDF.js release](https://github.com/mozilla/pdf.js/releases/tag/v6.5.438) |
| Pyodide | 314.0.8 | MPL-2.0 | [Pyodide](https://github.com/pyodide/pyodide) |
| CPython (in Pyodide) | 3.14.2 | PSF-2.0 and historical notices | [CPython 3.14.2 and its license notices](https://github.com/python/cpython/blob/v3.14.2/LICENSE) |
| CodeMirror 5 (core, Python and Rust modes, three addons and Material Darker theme) | 5.65.21 | MIT | [CodeMirror 5](https://github.com/codemirror/codemirror5) |
| KaTeX | 0.19.1 | MIT | [KaTeX](https://github.com/KaTeX/KaTeX) |
| Jedi | 0.19.2 | MIT | [Jedi](https://github.com/davidhalter/jedi) |
| Parso | 0.8.6 | MIT | [Parso](https://github.com/davidhalter/parso) |
| FSRS-5 model and default weights (reimplemented in `servidor/repaso.py`, no code copied) | 5 | MIT | [open-spaced-repetition](https://github.com/open-spaced-repetition/fsrs4anki/wiki/The-Algorithm) |

After the learner consents, Dojo downloads the unmodified PDF.js legacy modules for the PDF reader from [jsDelivr](https://cdn.jsdelivr.net/npm/pdfjs-dist@6.5.438/legacy/build/). Their sizes and SHA-256 hashes are pinned in the server. Both modules retain the Mozilla Foundation copyright and Apache-2.0 notice at the top of the files in `pdf-reader/6.5.438/` inside the Dojo data directory. The full license text is linked in the table above.

## C++ WebAssembly pilot

The on-demand [LiveCodes clang-wasm 0.3.0 package](https://www.npmjs.com/package/@live-codes/clang-wasm/v/0.3.0)
provides the compiler binaries, in-memory filesystem, and WASI sysroot. Dojo saves the package's license
and notices alongside the verified downloads. The bundled workers carry the upstream license files
and notices supplied with their dependencies. Compiled programs use WASI preview 1.

On engines with standard WebAssembly exception handling (exnref), Dojo also downloads, with
consent, a small archive hosted in the
[cpp-eh-runtime-1 release](https://github.com/UnsyncLabs/dojo-learn/releases/tag/cpp-eh-runtime-1).
It holds the WASI Preview 1 exception variants of the C++ headers, libc++, libc++abi and
libunwind, extracted unmodified from the
[WASI SDK 33 sysroot release](https://github.com/WebAssembly/wasi-sdk/releases/tag/wasi-sdk-33)
and only renamed, with the LLVM and WASI SDK license texts and a README giving their origin.
Dojo saves those notices next to the local exception profile, which replaces the C++ headers
and libraries of the LiveCodes sysroot and adds libunwind. Both profiles share the LiveCodes
compiler binaries and notice files.

| Component | Version | License | Upstream |
| --- | --- | --- | --- |
| LiveCodes clang-wasm glue | 0.3.0 | MIT | [License and third-party notices](https://github.com/live-codes/clang-wasm/tree/main/packages/clang-wasm) |
| LLVM Clang, LLD and compiler runtime | 22.1.8 | Apache-2.0 with LLVM exception | [LLVM license](https://github.com/llvm/llvm-project/blob/llvmorg-22.1.8/LICENSE.TXT) |
| WASI sysroot, including libc++ and wasi-libc | libc++ 22.1.0, WASI SDK 33.0 | Apache-2.0 with LLVM exception, Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, CC0-1.0 | [Sysroot provenance and license notices](https://github.com/live-codes/clang-wasm/blob/main/packages/clang-wasm/THIRD-PARTY-NOTICES.md) |
| libc++, libc++abi and libunwind with WebAssembly exceptions | WASI SDK 33.0+m | Apache-2.0 with LLVM exception | [WASI SDK exception support](https://github.com/WebAssembly/wasi-sdk/blob/wasi-sdk-33/CppExceptions.md), [LLVM license](https://github.com/llvm/llvm-project/blob/llvmorg-22.1.8/LICENSE.TXT) |
| LiveCodes' rebuilt memfs | 0.3.0 package build | Apache-2.0 with LLVM exception, Unlicense or MIT for stb | [Source changes and notices](https://github.com/live-codes/clang-wasm/blob/main/packages/clang-wasm/THIRD-PARTY-NOTICES.md#memfs-modification-notice-apache-20-section-4b) |
| wasm-idle LLVM Core and Core (worker glue) | 1.4.0 | MIT and Apache-2.0 with LLVM exception for LLVM Core, MIT for Core | [LLVM Core package](https://www.npmjs.com/package/@wasm-idle/llvm-core/v/1.4.0), [Core package](https://www.npmjs.com/package/@wasm-idle/core/v/1.4.0) |
| browser_wasi_shim | 0.4.2 | MIT or Apache-2.0 | [WASI shim](https://github.com/bjorn3/browser_wasi_shim) |
| fflate | 0.8.3 | MIT | [fflate](https://github.com/101arrowz/fflate) |

## Java WebAssembly pilot

Dojo downloads the engine files from [Java Arena commit d3fbe3cc](https://github.com/AntonyPerez0/Java-Arena/tree/d3fbe3cc1dee8909456d31de492236755725015e/engine)
and verifies their SHA-256 hashes. The cache includes the engine's license and the compiler and
runner license directories. The JDK image contains the `java.base` module.

| Component | Version | License | Corresponding source |
| --- | --- | --- | --- |
| Java Arena engine host and integration | `d3fbe3cc` | MIT, with Apache-2.0 files in the compiler wrapper | [Build scripts, patches and source manifest for this engine](https://github.com/AntonyPerez0/Java-Arena/blob/d3fbe3cc1dee8909456d31de492236755725015e/engine/SOURCES.md) |
| OpenJDK javac | 21.0.10+7 | GPL-2.0-only with Classpath Exception 2.0 | [OpenJDK javac source](https://github.com/openjdk/jdk21u/tree/97a3d2372d457c5a72413df14bf08cf99545c695), [compiler patches and build scripts](https://github.com/AntonyPerez0/Java-Arena/tree/d3fbe3cc1dee8909456d31de492236755725015e/engine/compiler) |
| OpenJDK `java.base` compiler SDK and runtime image | Eclipse Temurin 21.0.10+7 | GPL-2.0-only with Classpath Exception 2.0 | [Temurin JDK source](https://github.com/adoptium/jdk21u/tree/jdk-21.0.10%2B7), [SDK packaging tool](https://github.com/AntonyPerez0/Java-Arena/tree/d3fbe3cc1dee8909456d31de492236755725015e/engine/compiler/sdk-tool), [runtime image build](https://github.com/AntonyPerez0/Java-Arena/tree/d3fbe3cc1dee8909456d31de492236755725015e/engine/runner) |
| TeaVM and teavm-javac | 0.13.1 and `2ddcf02e` | Apache-2.0 | [TeaVM](https://github.com/konsoletyper/teavm/tree/b3a245b7d9034ff35cdfab2def057a3d4f256efb), [teavm-javac](https://github.com/konsoletyper/teavm-javac/tree/2ddcf02e4983e5c74d45b945c2fd41a829358828) |
| jzlib | 1.1.3 | BSD-3-Clause-style | [jzlib](https://github.com/ymnk/jzlib/tree/1.1.3) |
| Ristretto JVM and dependencies | `8448588e` plus Java Arena patches | MIT or Apache-2.0 for Ristretto, dependency licenses in the engine notices | [Ristretto](https://github.com/theseus-rs/ristretto/tree/8448588ecfcedf79a59d697939493f289c1c6ad7), [runner patches and notices](https://github.com/AntonyPerez0/Java-Arena/tree/d3fbe3cc1dee8909456d31de492236755725015e/engine/runner) |

## Windows Rust toolchain

Dojo downloads the official Rust 1.100.1 x86-64 Windows MSVC compiler and the
`wasm32-wasip1` standard library on demand from the [Rust distribution server](https://static.rust-lang.org/dist/2026-11-27/channel-rust-stable.toml).
Rust is licensed under MIT or Apache-2.0. The compiler includes LLVM and LLD
under Apache-2.0 with the LLVM exception. The cache retains the components'
copyright and license files, including the LLVM notices, under `licenses/`.

The pinned compiler and WASI linker have no direct `vcruntime140.dll` import.
Windows compiler startup and linking are tested in CI. If Windows cannot load
a required system DLL, Dojo reports that the isolated compiler could not start.

## Python packages

These are the direct requirements in [pyproject.toml](pyproject.toml) and the
keyring dependency versions used by the desktop build. The desktop build uses
PyInstaller to package the server and a native Python interpreter. See the
[sidecar constraints](escritorio/sidecar-constraints.txt) for runtime pins.

| Component | Version | License | Upstream |
| --- | --- | --- | --- |
| FastAPI | 0.165.0 | MIT | [FastAPI](https://github.com/fastapi/fastapi) |
| Uvicorn | 0.54.0 | BSD-3-Clause | [Uvicorn](https://github.com/Kludex/uvicorn) |
| PyYAML | 6.0.4 | MIT | [PyYAML](https://github.com/yaml/pyyaml) |
| HTTPX | 0.28.1 | BSD-3-Clause | [HTTPX](https://github.com/encode/httpx) |
| keyring | 25.6.0 | MIT | [Upstream](https://github.com/jaraco/keyring) |
| SecretStorage (Linux) | 3.4.0 | BSD-3-Clause | [Upstream](https://github.com/mitya57/secretstorage) |
| Jeepney (Linux) | 0.9.0 | MIT | [Upstream](https://gitlab.com/takluyver/jeepney) |
| cryptography (Linux) | 51.0.1 | Apache-2.0 OR BSD-3-Clause | [Upstream](https://github.com/pyca/cryptography) |
| cffi (Linux) | 2.1.1 | MIT-0 | [Upstream](https://github.com/python-cffi/cffi) |
| pycparser (Linux) | 3.12 | BSD-3-Clause | [Upstream](https://github.com/eliben/pycparser) |
| pywin32-ctypes (Windows) | 0.2.3 | BSD-3-Clause | [Upstream](https://github.com/enthought/pywin32-ctypes) |
| jaraco.classes | 3.4.0 | MIT | [Upstream](https://github.com/jaraco/jaraco.classes) |
| jaraco.context | 6.1.2 | MIT | [Upstream](https://github.com/jaraco/jaraco.context) |
| jaraco.functools | 4.6.0 | MIT | [Upstream](https://github.com/jaraco/jaraco.functools) |
| more-itertools | 11.2.1 | MIT | [Upstream](https://github.com/more-itertools/more-itertools) |
| backports.tarfile (Python 3.11) | 1.2.0 | MIT | [Upstream](https://github.com/jaraco/backports.tarfile) |
| importlib-metadata (Python 3.11) | 10.2.0 | Apache-2.0 | [Upstream](https://github.com/python/importlib_metadata) |
| zipp (Python 3.11) | 4.1.2 | MIT | [Upstream](https://github.com/jaraco/zipp) |
| Colorama (Windows) | 0.4.6 | BSD-3-Clause | [Upstream](https://github.com/tartley/colorama) |
| pytest (tests) | 9.2.0 | MIT | [pytest](https://github.com/pytest-dev/pytest) |
| setuptools (build only, not shipped) | 77 or later, resolved at build time | MIT | [setuptools](https://github.com/pypa/setuptools) |
| PyInstaller (desktop build) | 6.22.3 | GPL-2.0-or-later with the PyInstaller bootloader exception, which allows distributing the packaged program under its own license | [PyInstaller](https://github.com/pyinstaller/pyinstaller) |
| CPython (desktop sidecar) | latest 3.11.x from `actions/setup-python` at release time | PSF-2.0 and historical notices | [CPython](https://github.com/python/cpython) |

## Desktop Rust packages

Direct dependency versions come from [Cargo.lock](escritorio/src-tauri/Cargo.lock).

| Component | Version | License | Upstream |
| --- | --- | --- | --- |
| Tauri | 2.13.0 | MIT OR Apache-2.0 | [Tauri](https://github.com/tauri-apps/tauri) |
| tauri-build | 2.8.0 | MIT OR Apache-2.0 | [Tauri build crate](https://github.com/tauri-apps/tauri/tree/dev/crates/tauri-build) |
| tauri-plugin-opener | 2.7.3 | MIT OR Apache-2.0 | [Tauri opener plugin](https://github.com/tauri-apps/plugins-workspace/tree/v2/plugins/opener) |
| tauri-plugin-single-instance | 2.5.5 | MIT OR Apache-2.0 | [Tauri single-instance plugin](https://github.com/tauri-apps/plugins-workspace/tree/v2/plugins/single-instance) |
| libc (Unix) | 0.2.191 | MIT OR Apache-2.0 | [Rust libc](https://github.com/rust-lang/libc) |

## Distribution

- The desktop sidecar also bundles these transitive Python packages (versions pinned for the build): annotated-doc 0.0.7 (MIT), annotated-types 0.8.0 (MIT), anyio 4.16.0 (MIT), certifi 2026.11.20 (MPL-2.0), click 8.5.1 (BSD-3-Clause), h11 0.16.0 (MIT), httpcore 1.0.9 (BSD-3-Clause), idna 3.20 (BSD-3-Clause), opentelemetry-api 1.45.2 (Apache-2.0), pydantic 2.14.4 (MIT), pydantic-core 2.50.5 (MIT), starlette 1.10.0 (BSD-3-Clause), typing-inspection 0.4.5 (MIT), typing-extensions 4.16.0 (PSF-2.0).
- Pyodide is downloaded unmodified under MPL-2.0; its source code is available from the upstream link in the table above.
- The vendor downloader copies selected runtime files. Check that distributed archives include the upstream copyright and license notices and satisfy any applicable source availability requirements.
- AI command-line clients and the optional Linux practice tools are installed separately.

## Shippori Mincho

The welcome and map headings use Shippori Mincho SemiBold (600) and ExtraBold
(800), copyright 2021 The Shippori Mincho Project Authors. The locally bundled
WOFF2 subsets include Latin characters and 道場.

- Upstream: <https://github.com/fontdasu/ShipporiMincho>
- License: SIL Open Font License 1.1 ([full text](web/assets/fonts/OFL.txt)).
