<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Security policy

## API key storage

Dojo uses Credential Manager on Windows and the desktop's Secret Service on
Linux. GNOME Keyring and KWallet installations that expose Secret Service are
supported. The service name is `dojo-learn:<id>`. Each data directory retains
its own random ID in `keyring-id`. Preserve that file when moving the data
directory so Dojo can still find its keyring entries.

Dojo checks whether the Linux collection or item is locked without requesting
an unlock. A blocked or unresponsive store stays unavailable until you select
**Detect again** in Settings. To use a locked store, unlock it in your desktop
keyring application first. Settings also shows where each provider key is saved.
Valid provider environment variables take precedence over saved keys.

When the credential store is unavailable, Dojo can save keys in `claves.env`.
The file has mode `600` on Unix. Dojo writes new Windows copies with a protected
access list for the current user. Legacy Windows files can also grant access
to the local administrators group and SYSTEM. Dojo reports unreadable files or
unsafe permissions before changing the file. Windows credential entries use
local-machine persistence. Keys above Credential Manager's 2560-byte UTF-16
limit stay in the local file. macOS uses the file until the packaged app has
a stable signing identity that preserves access after updates.

On first access, Dojo removes a legacy file entry after verifying that the
same key is in the credential store. If both stores contain different keys,
Dojo keeps both, uses the keyring value, and asks you to save your chosen key
again. If it cannot verify a requested deletion from the system keyring, it
leaves the file intact and reports the error in Settings.

If you downgrade to Dojo 0.4.1, re-enter any keys that moved to the keyring.
That version reads the local file and cannot see the migrated credentials.

## Reporting a vulnerability

Report security issues privately through [GitHub Security Advisories](https://github.com/UnsyncLabs/dojo-learn/security/advisories/new). Include the Dojo version, operating system, affected feature and observed impact. Remove credentials and personal data from attachments. Keep vulnerability details out of public issues.

## Threat model

- **Local API.** In both desktop and browser modes, the server binds to `127.0.0.1` and checks the HTTP Host and Origin. Dojo is designed for a single user on their own computer.
- **Updates.** Dojo contacts GitHub when it opens to check for updates. You can turn off the check in the `?` help panel. The desktop app verifies the update signature before installing.
- **Imported text books.** Dojo reads EPUB, Markdown, HTML, and ZIP as untrusted data. ZIP validation bounds the entry count, sizes, compression ratio, and parsing time. It rejects unsafe paths and links and reads entries without extracting them to disk. The reader emits allowlisted HTML on a loopback origin separate from the API, inside a sandboxed iframe with a restrictive Content Security Policy. The iframe cannot run scripts or contact external hosts. Raster images are served locally with fixed media types. External links appear in a list in the app and open only when selected.
- **Student code and PDFs.** Python runs in a Web Worker under a separate browser origin. Rust runs in a separate local runner that compiles and executes in Bubblewrap on Linux. Linux also isolates generated-code validation. On Windows x64, `rustc` compiles in an AppContainer without network access. `rust-lld` links outside that AppContainer with an allowlist for arguments and inputs. A Windows Job Object limits memory and the runner enforces a deadline that covers compilation and linking. The browser worker runs the resulting WASI module. PDF.js extracts text and bookmarks in a worker on the separate runner origin with network requests blocked. The runner serves only asset files that match their pinned sizes and SHA-256 hashes.
- **AI.** The tutor is designed to return text without tools. API requests expose no tools. Claude Code is started with tools disabled, and Antigravity uses a dedicated agent with an empty tool list. Codex still declares a shell tool, so Dojo uses its read-only sandbox, disables integrations and web search, and runs it in an empty directory. On Linux, Dojo adds Bubblewrap to CLI invocations when available. The chosen provider receives task-specific content as described in [Privacy and security](README.md#privacy-and-security).
