<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
-->

# Changelog

This changelog follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and Dojo uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- New example route, Data Structures with Python, that follows Intermediate Python: Big O, stacks, queues, linked lists, recursion, searching, sorting, hash tables, binary search trees, heaps, graphs and a shortest path project. 12 units, 48 challenges, in Spanish and English.
- New example route, SQL and Databases with Python: queries, filters, sorting, grouping, joins, subqueries, changing data, table design, indexes, transactions, SQLite from Python and a store database project. The first ten units provide the Python, so you only write SQL. 12 units, 48 challenges, in Spanish and English.
- Python from Zero: Debug challenges. Units 1 to 12 each have a new one where you fix a program that comes with a bug, and the new unit 14, Find and fix bugs, teaches a method and has 4 more. 16 new challenges, in Spanish and English.

### Fixed

- The welcome screen lists every route that comes with Dojo. Intermediate Python was missing and could only be opened from the route menu.
- A new install starts on Python from Zero instead of C++ from Zero.

### Changed

- Welcome screen: larger text in wide windows, and the route list lines up with the panel on the left.
- Windows: the local server is now installed as a folder instead of a single file that unpacked itself into the temporary folder on every start, and its PyInstaller bootloader is built from source. Both made antivirus tools, including Windows Security, flag Dojo as a threat by mistake. The `dojo` terminal command follows the new location after the update.

## [0.5.1]

### Added

- New example route, Intermediate Python, that follows Python from Zero: tuples, more powerful functions, better loops, comprehensions, formatted text, files, CSV and JSON, standard library modules, exceptions, classes, inheritance, a log analyzer project and a lesson on working outside Dojo (venv, pip, pytest). 13 units, 48 challenges, in Spanish and English.
- Practice panels can be resized: drag the line between the statement and the editor, or the line under the editor buttons, to give the statement, the editor or the results more room. The arrow keys move a focused divider, a double-click or Home goes back to the normal size, and Dojo remembers the sizes.
- Practice with no challenge open offers the next one you have not passed, from the unit in progress onwards, instead of an empty page.

### Changed

- Challenges in a unit go from easy to hard, on the map and in Practice, and Practice's challenge list shows the level of each one. Before, they came in file-name order, so a hard challenge could come first.

### Fixed

- Settings > AI on Linux: the provider priority numbers were drawn inside the checkboxes. They now sit in their own column.
- Desktop app: when the local server cannot start, the error page now says why (blocked, closed while starting, no answer, stopped) and, on Windows, explains how to allow Dojo if Windows Security flagged it as a threat. The start timeout went from 30 to 90 seconds for slow antivirus scans.
- The end of a unit now leads somewhere. Reading a lesson to the bottom, or pressing ▶ on its last section, shows Go to this unit's challenges (the first one you have not passed) and Next unit, or Back to map after the last unit. Before, ▶ did nothing on the last section.
- 35 built-in challenges used the empty case (input 0, output 0) as their example, which shows nothing about the task. Each now shows an ordinary input with its output; the edge cases stay in the tests.

## [0.5.0]

### Added

- Dojo now says when it keeps less than you wrote: a long conversation notes that only its last messages are kept, and a notice appears when old saved items (old chats) were removed to make room.
- Make review cards from a book's notebook: in the reader's memory panel, Make review cards asks the AI for up to five question-and-answer cards about what you asked, noted and highlighted most. Cards already in your review are not added twice.
- Practice exam and My mistakes in Review. A practice exam asks 5, 10 or 20 cards from the whole route, mixed and weighted towards the ones you miss, and ends with a score per chapter; it does not change when cards come back, but what you miss joins today's review. My mistakes lists the cards you miss most (in Practice, practice exams and review), to review today or remove.
- Spaced review for any book: **Review** on the map asks the cards that are due, mixed across chapters, and you say how it went (again, hard, good, easy; keys 1 to 4). Each card comes back just before you would forget it, using the FSRS-5 model. Cards come from exercises in Practice (a wrong answer is added on its own, or choose Add to review), from a highlight (the AI writes a question and its answer) or from a question you write yourself. Exercises are checked as in Practice; formulas and chemistry are drawn.
- PDF books open in Dojo's own viewer when the PDF reader is installed. A chapter opens at its first page in every app, including Windows, where the built-in viewer always started at page 1. Each chapter reopens at the page where you left it, and the section list follows the page you are reading. The viewer only draws the pages near the screen, so long books use less memory, and the text can still be selected and copied. It has zoom, fit to width and a page box. Without the PDF reader, or if a PDF cannot be drawn, the browser's viewer is used as before.
- Highlight text in a PDF book: select it and choose Highlight. Highlights are saved with your progress, stay in place at any zoom, and are listed above the book; choose one to jump to it, or × to delete it.
- Select text in a PDF book and choose "Ask AI about this": the passage and its page are quoted in the chat box, ready for your question. Nothing is sent until you press Send.
- Books without a programming language, such as a physics or history textbook, now have the AI chat next to the book. Its tutor explains step by step with its own examples, guides exercises without giving the final result first, and writes formulas as plain text with units.
- Formulas and charts for study: on books without code, the AI chat and the exercises draw LaTeX formulas with KaTeX ($v = \frac{d}{t}$, or $$...$$ on its own line) and chemical formulas and reactions with \ce{} (mhchem). An exercise can include a line chart of up to three series, with a legend and a table of its values. KaTeX ships with Dojo, so it works offline.
- Practice for books without code: Practice in the reader chat asks the AI for three exercises about the open section: a numeric problem with its unit, a multiple-choice question and a short answer. Numbers (with a decimal point, within a small margin) and choices are checked at once without the AI; short answers are checked by the AI. Each exercise has a hint and, after a try, the solution. The last set stays until you close it.
- Each book remembers what you studied: your latest questions in the reader chat, your highlights and short notes the AI writes every few questions go with each new question, so the AI knows where you are. The reader chat shows what Dojo remembers, and Delete notes and questions forgets it. Everything is stored on your computer.
- Guided reading: Guide me in the reader's AI chat explains the open section one step at a time, with a short check question after each step. Answer it or choose Next step to go on. Works for books with and without code.
- Study goal on the route map: choose "Up to chapter N" when you will not study the whole book, for example a physics book whose last chapters your course skips. Progress, "Continue" and the route list count only the chapters inside the goal; the rest move to a collapsed "outside your goal" group, where they stay readable. Choose "The whole route" to bring them back.
- Local AI: Settings → AI → I have an API key → Local AI works with any OpenAI-compatible server on your network, such as Ollama, LM Studio or llama.cpp. Enter its address, find its models, pick one and test it. No key is needed.
- `input()` in the practice desk answers interactively. When the program needs more input than the data box holds, a line appears under the output: type the value and press Enter, as in a terminal. Values from the box are used first. Challenge tests still use their fixed inputs.
- The Python console is also on the challenge screen, as a Console tab next to Result and AI, so you can try how an expression prints before you run the tests. It is the same console as in the practice desk: the lines, history and variables follow you between Read and Practice.

### Changed

- On a modest computer (two cores or 4 GB of memory or less) Dojo starts with animations off and says so, until you choose in Settings. With animations off, the blur behind panels is also dropped, which is costly on weak graphics.
- Comments in the editor are easier to read. The theme's dark grey had about 2.3:1 contrast on the editor background; the new grey has about 5.6:1 and still reads quieter than code.
- The AI settings remember a successful connection test after Dojo restarts, so a working provider no longer shows "Tested: No" when you open them again. The mark is tied to the key that passed: a different key, or any change to the provider, clears it.
- Clearer labels on the challenge screen: the button next to the challenge list says "New AI challenge", the fixed hints are "Challenge hints", and the AI tab's button says "Ask AI for a hint".
- The console's Restart button is now called Restart console, so it is not confused with the editor's Reset.

### Fixed

- Counts of one now read in the singular ("1 card", "1 answer", "1 pending challenge") in English and Spanish.
- AI chats, the AI notice you already accepted and preferences such as autocompletion and the challenge level are now kept by Dojo with your progress instead of in the browser. The desktop app lost them on every start, because its page address changes each time. What an older Dojo kept in the browser is moved over once.
- The desktop app now packs the PDF viewer page and its stylesheet and lets the window load it; both were missing, so the viewer works there too.
- In the desktop app, the last page read in each chapter and the last exercise set are kept with your progress, so they survive restarts (the window's address changes on every start).
- Request bodies sent without a stated size are now held to the same size limit as the rest.
- The pip package now ships KaTeX and the PDF viewer stylesheet.
- The Test button of the API key card in the AI settings did nothing. It runs the connection test again.
- The animated background no longer rebuilds on every step of a window resize, only once the resize stops, which helps slower computers.
- In the Linux app, Shift+Tab in the welcome tour left the keyboard focus on the tour window instead of its last button. WebKitGTK reports Shift+Tab with an unidentified key name, so the tour did not see it; it now reads the physical key.
- Removing a downloaded language could make the next status check fail with a server error if it ran while the files were being deleted. The size count now skips folders that disappear.

## [0.4.3]

### Added

- Python console in the practice desk. A new Console tab next to Program works like the `>>>` interpreter in a terminal: type an expression to see its value without `print()`, variables stay between lines, blocks such as `def` and `for` continue with `...`, and the arrow keys recall earlier lines. Clear empties the screen and Restart also forgets the variables. Each line has the same 5 second limit as Run. `input()` is not available in the console yet.

### Changed

- The input box under the editor now says it holds data for `input()`, one value per line, and is not a place for code.

### Fixed

- C++ in Safari and in the macOS app no longer stops responding after a compile. The cause was a WebKit bug (326046): releasing a stream reader could deadlock with the garbage collector, which froze the compiler worker right after clang was unpacked. Dojo's workers no longer release readers they have finished with. The Java workers use the same workaround.

## [0.4.2]

### Changed

- API keys for AI providers are stored in the system keyring (Windows Credential Manager, Secret Service on Linux) instead of `claves.env`. Existing keys move there on first use, only after Dojo reads them back correctly. Settings shows where each key is kept. On macOS keys stay in `claves.env` (private file) until the app is signed. Environment variables still take priority.
- The free provider fallback is now off by default and can be switched on in Settings. Profiles that had it active in 0.4.1 keep it on.
- Units marked Done that still have unpassed challenges show them in gold, so you can see what is left.

### Fixed

- Keyring access has time limits and never opens an unlock prompt. If the keyring is locked, slow or unavailable, Dojo says so, and Settings has a "Detect again" button.
- A key saved while the keyring is locked no longer brings back the old key once the keyring unlocks: Dojo asks you to unlock it first.
- Key changes are verified: conflicting keys are kept rather than overwritten, a failed save rolls back, and a delete that cannot be confirmed reports an error. Keys too large for the Windows Credential Manager stay in the file.
- C++ compiler downloads go one at a time and are retried if they stop sending data, with a clear message if they still fail.
- "Run" is translated in Spanish.

### Known issues

- C++ in Safari and in the macOS app can stop responding after a few compiles. On macOS, Chrome or Edge run C++ reliably.

### Upgrade notes

- Going back to 0.4.1 after keys moved to the keyring means entering them again (not on macOS, where they stay in the file). If you switched off the free fallback in 0.4.2, check it again in 0.4.1.

## [0.4.1]

### Fixed

- Sakura petals are drawn at the screen's full resolution, so they are no longer pixelated on scaled displays (for example 125 % or 150 % on Windows).
- The sakura branch no longer has a dark halo around it.

## [0.4.0]

### Added

- Rust runs on Windows: with your consent Dojo downloads the official Rust compiler and the WebAssembly standard library (about 100 MB, checked by SHA-256), compiles inside an AppContainer without network and runs the program in WebAssembly.
- C++ and Java run on Windows and macOS: when no local compiler is found, Dojo offers a one-time download (about 30 MB for C++, 25 MB for Java), checks every file by SHA-256 and then works offline.
- C++ exceptions (`try`/`catch`) in the WebAssembly runner on engines that support them (current Edge and Chromium).
- Each language downloads when you pick it, and Settings shows every language with its size, Download and Remove. Python is no longer inside the installer.
- Learning paths from PDF books work on Windows and macOS: Dojo reads the PDF with PDF.js in an isolated page, downloaded once (about 1.9 MB) and checked by SHA-256.
- `dojo bajar` and `dojo probar`: solve challenges in any editor or IDE and keep your progress in the app. On Linux the checks also run with the app closed; on Windows and macOS they run through the open app, and Settings can install the `dojo` command.
- Unit 13 "Coding outside Dojo" in every route: install an editor, run from the terminal, use the debugger.
- Locked starter lines in challenges, and an "Explain challenge" button that explains the statement without giving the answer.
- Several AI providers can be switched on and ordered in Settings: when one fails (no session, quota, overload or network), Dojo tries the next and says which one answered.
- Sign in to Antigravity (Gemini) from Dojo with the browser, without leaving the app.
- New look: cherry blossom branch, falling petals and settling mist on the welcome screen and map, serif titles, and a simpler map focused on what to do next.
- A short first-run walkthrough, which you can open again from the help menu.
- Click the Dojo logo to go back to the welcome screen.
- The walkthrough starts by choosing Spanish or English.

### Changed

- Starter code comments are in the learner's language (Spanish or English) in all 208 challenges.
- Animations lower their detail or stop on slow graphics so the app stays smooth. They can be switched off or forced to full quality in Settings, and start off when the system asks for reduced motion.
- Language names (C++, Java) appear on the map and editor, and units without challenges say "Lesson only".
- qpdf and pdftotext are no longer needed on Linux.
- Contributors can run `python herramientas/check_public.py` before pushing to catch private data.
- Settings has a sidebar with General, Components, AI and Terminal, in a larger dialog. Downloadable components and the update check moved there; Help keeps shortcuts, version and the walkthrough.
- Rust exercises use edition 2024 on every system.
- `dojo probar` also works from inside the challenge folder, and says when Dojo is closed.

### Fixed

- The Codex installer on Windows no longer fails because of a missing environment variable, and errors say which step failed.
- The welcome screen lists every bundled route, including C++ and Java.
- Codex installed with npm is found on Linux.
- A browser test that sometimes timed out now waits for the page to be ready.
- Pinned opentelemetry-api 1.45.2: version 1.46.0 broke every request in FastAPI 0.165.
- Learning paths from PDF books without bookmarks open each unit at the right page.
- PDFs without a text layer (scanned) are rejected with a clear message before any AI request.
- A slow AI provider no longer uses up the next provider's time.
- Sign in to Antigravity again when the session expires, with clearer sign-in errors.
- Settings checks that the `dojo` command is on the PATH and shows its full path if not.
- An interrupted Rust download can be retried.
- C++ uses Clang on Linux when g++ is missing.
- Animations measure again after a window or display change.
- The Rust download notice shows both the download size and the disk space.
- Antigravity sign-in works with Antigravity CLI 1.5, which keeps the session in the system keyring (Windows Credential Manager); before, Dojo did not see the session.
- C++ and Java compiles have more time (90 seconds the first time, while the compiler loads, then 60).

### Known issues

- The Windows installer is not code-signed yet. Windows Smart App Control, when turned on, blocks it.
- In Safari, C++ programs that use exceptions can run out of time while compiling. Use Edge or Chromium for those for now.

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
