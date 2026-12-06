<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Security policy

## API key storage

Dojo uses the operating system's credential store when it is available. On Windows this is Credential Manager. On Linux it is a desktop keyring exposed through Secret Service, such as GNOME Keyring or a compatible KWallet installation. The service name is `dojo-learn`.

If the credential store cannot be used, Dojo saves keys in `claves.env` in its application data directory. The file has mode `600` on Unix. On Windows it inherits the user data directory's access controls. macOS uses the file by default until the packaged app has a stable signing identity that preserves Keychain access across updates. On first access, Dojo removes a legacy file entry only after writing it to the credential store and verifying the readback.

Each API provider card in Settings shows where its saved key lives. Deleting a saved key removes it from the available credential store and the fallback file. Valid provider environment variables take precedence over saved keys.

## Reporting a vulnerability

Report security issues privately through [GitHub Security Advisories](https://github.com/UnsyncLabs/dojo-learn/security/advisories/new). Include the Dojo version, operating system, affected feature and observed impact. Remove credentials and personal data from attachments. Keep vulnerability details out of public issues.

## Threat model

- **Local API.** In both desktop and browser modes, the server binds to `127.0.0.1` and checks the HTTP Host and Origin. Dojo is designed for a single user on their own computer.
- **Updates.** Dojo contacts GitHub when it opens to check for updates. You can turn off the check in the `?` help panel. The desktop app verifies the update signature before installing.
- **Imported text books.** Dojo reads EPUB, Markdown, HTML, and ZIP as untrusted data. ZIP validation bounds the entry count, sizes, compression ratio, and parsing time. It rejects unsafe paths and links and reads entries without extracting them to disk. The reader emits allowlisted HTML on a loopback origin separate from the API, inside a sandboxed iframe with a restrictive Content Security Policy. The iframe cannot run scripts or contact external hosts. Raster images are served locally with fixed media types. External links appear in a list in the app and open only when selected.
- **Student code and PDFs.** Python runs in a Web Worker under a separate browser origin. Rust runs in a separate local runner that compiles and executes in Bubblewrap on Linux. Linux also isolates generated-code validation. On Windows x64, `rustc` compiles in an AppContainer without network access. `rust-lld` links outside that AppContainer with an allowlist for arguments and inputs. A Windows Job Object limits memory and the runner enforces a deadline that covers compilation and linking. The browser worker runs the resulting WASI module. PDF.js extracts text and bookmarks in a worker on the separate runner origin with network requests blocked. The runner serves only asset files that match their pinned sizes and SHA-256 hashes.
- **AI.** The tutor is designed to return text without tools. API requests expose no tools. Claude Code is started with tools disabled, and Antigravity uses a dedicated agent with an empty tool list. Codex still declares a shell tool, so Dojo uses its read-only sandbox, disables integrations and web search, and runs it in an empty directory. On Linux, Dojo adds Bubblewrap to CLI invocations when available. The chosen provider receives task-specific content as described in [Privacy and security](README.md#privacy-and-security).
