<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Contributing to Dojo

1. Create a `pr/*` branch from `main`, and open one pull request per topic against `main`.
2. Set up a Python 3.11 or later environment and prepare the browser libraries using the [development reference](docs/desarrollo.md#modo-navegador-windows-macos-y-linux). Install test dependencies with `python -m pip install ".[test]"`.
3. Run the Python and JavaScript suites. If you change the included lessons or challenges, run the content validator with Rust and Bubblewrap available on Linux. For a structure-only check, add `--solo-estructura` to the validator command.

   ```bash
   python -m pytest
   node --test tests/js/*.test.mjs
   python herramientas/validar.py
   ```

4. Keep English and Spanish versions of learner-facing text in sync. Use the project header where the file format supports it. Put `SPDX-License-Identifier: MIT` first, then the copyright line, then one `Escrito con` line naming the AI model used, such as `Escrito con Codex (gpt-6.2-sol)`. Preserve prior model attribution on that line.
5. Write commit messages in English. In the pull request, summarize the change and the checks you ran.
