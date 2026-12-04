<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Changelog

This changelog follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and Dojo uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.3.0]

### Added

- C++ from Zero and Java from Zero routes, 13 units each with lessons in Spanish and English.
- Unit 0 "Before you code" in every route.
- Challenge statements with goal, input, output and an example, and guided starter code for every challenge.
- Run C++17 and Java 17+ exercises and runnable lesson examples on Linux with Bubblewrap.
- Connect Groq from its free-tier setup card or add OpenRouter with the free model router or a custom model ID.
- Retry an overloaded or rate-limited request once with another configured free-tier provider, and show which provider answered.
- Run Codex and Antigravity on Windows inside a per-request AppContainer with a Job Object.

### Fixed

- The back button moves between views in the desktop app.
- The app icon uses the app's green.
- The Google cards no longer show age labels.

## [0.2.0]

### Added

- Import DRM-free EPUB 2 and 3, Markdown, HTML, and ZIP collections of Markdown or HTML on Windows, macOS, and Linux.
- Read sanitized book chapters, choose a section, and open external references in the system browser from the desktop app.
- Turn a book chapter's programming exercises into sandbox-validated challenges on demand and see their source in the map.
- Choose the AI model for each API provider, including a custom model ID; Test reports which model answered.
- When the chosen Gemini model is overloaded, retry once with Gemini 3.8 Flash and say so.
- Antigravity on Linux, isolated with Bubblewrap so it only sees its sign-in file.

### Fixed

- A click on «Read and practice» right after switching courses no longer gets lost.
- «Save and test» clicked before the model list loaded is no longer ignored.

### Changed

- GitHub Actions moved to their Node 24 releases.

## [0.1.2]

### Changed

- Migrated the web app to strict TypeScript. Source builds use esbuild, and packaged apps include the compiled JavaScript.

## [0.1.0]

### Added

- Desktop app with installers for Windows, macOS and Linux, plus the `dojo` command for browser mode.
- Original beginner courses for Python and Rust, each with 12 units, 48 challenges, and lessons in English and Spanish.
- Course map, lesson and PDF reader, practice editor, test-case results, saved progress and weak spots.
- Optional AI for hints, reviews, custom courses and generated challenges. Connect with a Gemini, Anthropic or OpenAI API key, Claude Code, Codex or Antigravity.
- Installation guides in English and Spanish, a security policy and a third-party inventory.

### Changed

- Moved personal learning data out of the distributed examples and added stable unit IDs for saved progress.
- Isolated Python execution on a separate browser origin and added a dedicated Bubblewrap runner for Rust edition 2024 on Linux.
- Added the language switcher, sidebar navigation and welcome-screen checks for optional tools.
- Licensed Dojo under MIT.
