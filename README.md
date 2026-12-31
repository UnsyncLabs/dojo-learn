<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
-->

<p align="center"><img src="docs/marca/banner-en.jpg" alt="Dojo: learn to code, one challenge at a time" width="100%"></p>

# Dojo

[Leer en español](README.es.md)

Dojo is an app for learning programming by reading short lessons and solving challenges. Run your code and see which test cases pass. You can work through the included courses without an AI account or connect a tutor when you want a hint.

![Solving a challenge in Dojo: write the code, press Run and see every case pass](docs/capturas/en-solve-challenge.gif)

![Welcome screen with the courses and the local environment](docs/capturas/en-01-welcome.png)

[More screenshots](docs/capturas/README.md)

## Download

Open [GitHub Releases](https://github.com/UnsyncLabs/dojo-learn/releases), expand **Assets** and choose the installer for your computer. You can start practicing Python as soon as Dojo opens.

| System | Download |
| --- | --- |
| Windows (64-bit) | `-setup.exe` or `.msi` |
| macOS | `.dmg` for Apple Silicon or Intel |
| Linux (x86-64) | `.AppImage` |

Follow the [installation guide](INSTALL.md) to open the app and handle any security prompts. Running native compiled-language exercises and generating challenges require additional tools on Linux.

## Connect AI

Select **Connect AI** on the welcome screen and choose an option. You can switch back to **AI off** at any time.

- **Gemini with a free Google account.** Open Google AI Studio from the first card, sign in, create an API key, paste it into Dojo, choose a model and select **Save and test**. The free tier has usage and regional limits. Google may use what you send, including your code, to improve its products. [Gemini API terms](https://ai.google.dev/gemini-api/terms)
- **Free and fast: Groq.** Create an API key from the Groq card, paste it into Dojo, choose GPT-OSS 120B or 20B and select **Save and test**. Groq applies free-tier usage limits. By default Groq does not retain your requests or responses or use them for training. [Groq API keys](https://console.groq.com/keys) · [Groq data controls](https://console.groq.com/docs/your-data)
- **Gemini with Antigravity.** Open **Settings**, find the **Antigravity** card, select **Sign in** and finish in your browser. Then select **Test**. The free plan has a weekly limit. [Antigravity FAQ](https://antigravity.google/docs/faq/)
- **Claude or ChatGPT.** Choose **Claude** for Claude Code (Claude Pro or Max) or **ChatGPT** for Codex (ChatGPT Plus or Pro). If prompted, select **Install** or open the official download and follow its instructions. Return to Dojo, select **Sign in**, finish in your browser and select **Test**. Requests count toward your subscription allowance. Anthropic recommends its API for applications. [Claude Code terms](https://code.claude.com/docs/en/legal-and-compliance)
- **Your own API key.** Under **I have an API key**, choose Anthropic, OpenAI, Gemini or OpenRouter. Paste your key, choose a model and test the connection. OpenAI requires a model ID. OpenRouter defaults to `openrouter/free` and has 50 free requests per day on accounts without purchased credits. You can enter a custom model ID. Charges depend on the model and account, and data retention depends on the model's provider. [OpenRouter API keys](https://openrouter.ai/keys) · [OpenRouter privacy](https://openrouter.ai/docs/features/privacy-and-logging)

If your provider is busy or hits its quota, Dojo can resend the request to a free-tier model from Groq, Gemini or OpenRouter using a key you saved. Dojo shows which provider answered. You can disable **Use another free provider if mine is busy** in the setup dialog.

Codex and Antigravity require working isolation: Bubblewrap on Linux or AppContainer on Windows. Dojo checks Windows isolation at startup. Both providers are coming soon on macOS.

Review what you plan to share before asking the tutor for help. See [Privacy and security](#privacy-and-security) for what Dojo sends.

## Included courses

**Python from Zero** has 15 units, and **C++ from Zero**, **Java from Zero** and **Rust from Zero** have 14 each, with lessons in English and Spanish. Unit 0 gets you ready, and unit 13 shows how to keep coding in an editor such as VS Code. Python from Zero also has a **Debug** challenge in every unit from 0 to 12, where you fix a program that comes with a bug, and a final unit on finding and fixing bugs. Choose a course, open **Map** and start where it says **Pick up where you left off**. You can change the language with **ES / EN** and keep your progress.

After Python from Zero you can go on with **Intermediate Python** (13 units: files, CSV and JSON, modules, classes), **Data Structures with Python** (12 units: from stacks and queues to trees, graphs and a shortest path project) and **SQL and Databases with Python** (12 units: from your first query to transactions and a store database project).

When you choose a path, Dojo offers to download its language and shows the size before you agree. Python takes about 15 MB from jsDelivr, including autocomplete. C++ takes up to 34 MB including exception support, and Java takes about 25 MB. On Linux with Bubblewrap, C++ and Java use your installed compilers when available. Dojo verifies each download and saves it for offline practice. Open **Settings → Languages** to see how much space the caches use and remove them. You can read the Rust lessons on all three systems and [run the Rust exercises on Windows x64 and Linux](INSTALL.md#rust-exercises).

The first time you open Dojo, a short walkthrough shows the main parts. You can open it again from **?**, and switch the falling petals and mist on or off there.

## Practice in your editor

Open **Settings → Connect terminal** in Dojo, then run `dojo bajar <challenge-id> [parent-folder]`. Open the downloaded folder in your editor and run `dojo probar` there, or pass that folder as an argument. On Linux with Bubblewrap and `prlimit`, the checks can run offline. On Windows and macOS, keep Dojo open to run the cases with its language runners. Dojo saves progress when all cases pass and the app is open. [Install the terminal command](INSTALL.md#terminal-command).

## Import your book

Choose **New path → From a book**. DRM-free EPUB, Markdown, HTML, and ZIP collections of Markdown or HTML import locally on Windows, macOS, and Linux without AI. An EPUB follows its table of contents and reading order. For Markdown use `#` for chapters and `##` for sections. In HTML use `h1` and `h2`. Use **Read** on the map to open the chapter and pick a section.

If you choose a programming language, **Create challenges from book exercises** on the map can adapt programming exercises from that chapter. Dojo sends exercise excerpts to your configured AI provider after you confirm. Validated exercises appear as **From the book**. Challenges created for extra practice appear as **Generated**. Creating either kind needs Linux with working Bubblewrap.

On Windows, macOS and Linux, the [on-demand PDF reader](INSTALL.md#pdf-import-and-generated-challenges) uses PDF.js to extract selectable text and bookmarks locally. Your configured AI provider builds the path from the book's index and excerpts. PDFs with bookmarks let you jump to chapters from the map. For DRM-free DOCX, MOBI, AZW3, or Kindle files, convert to EPUB with Calibre.

Books without a programming language get a study desk next to the book: an AI tutor, highlights, guided reading and short exercises with formulas, chemistry and charts. **Review** on the map brings back exercises you missed, questions the AI writes from your highlights and cards you write yourself, each one just before you would forget it (the FSRS spaced repetition model).

## Privacy and security

Your progress, code drafts, profile and imported books are stored on your computer. With AI off, lessons and practice run locally. Python executes in a browser sandbox, and Rust, C++, Java and generated-code validation use Bubblewrap on Linux. Dojo's API listens only on your computer.

Dojo contacts GitHub when it opens to check for updates. You can turn off the check in the `?` help panel. Desktop updates are signed, and browser mode links to Releases when a newer version is available.

When you use AI, Dojo sends the selected provider the context for the feature you requested. Hints and reviews can include your code, test inputs and outputs, errors, recent chat and the challenge's reference solution. Generating a course or exercise can include your topic, profile interests, weak points and excerpts from your book, depending on the request. Your provider's terms govern how it handles these requests. See the [security policy](SECURITY.md) for details.

## Code signing policy

Windows releases are not signed yet. Dojo plans to apply to [SignPath Foundation](https://signpath.org) for free code signing for open source projects. Once accepted, signed releases will say: Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org).

- Committers and reviewers: [Joshua Garcia Nieves](https://github.com/Y0shm4st3r)
- Approvers: [Joshua Garcia Nieves](https://github.com/Y0shm4st3r)

Every signed file is built by GitHub Actions from this repository, and each release is approved by hand before signing. Pull requests from outside the team are reviewed before they are merged. Dojo only contacts other systems as described in [Privacy and security](#privacy-and-security).

## Support Dojo

Dojo is free and open source. If it helps you learn, you can support its development on [Ko-fi](https://ko-fi.com/y0shm4st3r).

## For developers

- **Browser mode.** With Python 3.11 or later and Node 22 or later, run `bash herramientas/descargar_vendor.sh`, build the web app with `npm ci && npm run build`, install the project in a virtual environment with `python -m pip install ".[test]"` and run `dojo`. Use Git Bash on Windows. The [development reference](docs/desarrollo.md#modo-navegador-windows-macos-y-linux) includes setup commands.
- **Build the desktop app.** Follow the [Tauri build steps](docs/desarrollo.md#compilar-la-app-de-escritorio).
- **Test.** Run `python -m pytest` and `node --test tests/js/*.test.mjs`. See [Contributing](CONTRIBUTING.md) for content validation and the pull request workflow.

Dojo is released under the [MIT license](LICENSE). See the [third-party inventory](THIRD_PARTY.md) for dependency licenses.
