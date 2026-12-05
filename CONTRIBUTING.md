<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Contributing to Dojo

1. Create a `pr/*` branch from `main`, and open one pull request per topic against `main`.
2. Install Node.js 22 or later for development. Set up a Python 3.11 or later environment and prepare the browser libraries using the [development reference](docs/desarrollo.md#modo-navegador-windows-macos-y-linux). Build the web with `npm ci && npm run build`, then install test dependencies with `python -m pip install ".[test]"`. Installed desktop apps already include the web build.
3. Run the Python and JavaScript suites. If you change the included lessons or challenges, run the content validator with Rust and Bubblewrap available on Linux. For a structure-only check, add `--solo-estructura` to the validator command.

   ```bash
   python -m pytest
   npm run check
   npm test
   python herramientas/validar.py
   ```

4. Keep English and Spanish versions of learner-facing text in sync. Use the project header where the file format supports it. Put `SPDX-License-Identifier: MIT` first, then the copyright line, then one `Escrito con` line naming the AI model used, such as `Escrito con Codex (gpt-6.2-sol)`. Preserve prior model attribution on that line.
5. Write commit messages in English. In the pull request, summarize the change and the checks you ran.
6. Before pushing, run `python herramientas/check_public.py` (add `--text` with your PR description file if you have one). It flags local home paths, private network addresses, AI session links, internal plan IDs and things that look like secrets in what your branch adds.

## Releases

Keep the versions in `pyproject.toml`, `escritorio/src-tauri/Cargo.toml` and `escritorio/src-tauri/tauri.conf.json` aligned with the release tag. The desktop workflow uploads installers, updater signatures and `latest.json` to a draft using the Actions secret `TAURI_SIGNING_PRIVATE_KEY` and an empty `TAURI_SIGNING_PRIVATE_KEY_PASSWORD`.

Verify the target platforms and signatures in the draft before publishing. Publish versions intended for automatic updates as regular GitHub Releases. The updater uses `releases/latest`, which skips pre-releases.
