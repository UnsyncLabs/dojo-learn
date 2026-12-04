<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Coding outside Dojo

In unit 12 you wrote programs that read text and produce a result. Now you will compile and run a Rust program on your computer. You will use VS Code as your IDE, an editor that brings together your files, a terminal, and a debugger. The debugger lets you pause the program and check the values it holds at that moment.

## 1. Install VS Code and Rust

- **Windows.** Run the VS Code User Installer. On the Rust website, download and run `rustup-init.exe`. If Rustup asks for Microsoft tools, install **Build Tools for Visual Studio** with the **Desktop development with C++** workload and its Windows SDK. Rust uses these tools to link your executable.
- **macOS.** Install VS Code in **Applications**. Run `xcode-select --install` in Terminal to install the developer tools. Then follow the Rustup installation command on the Rust website.
- **Linux.** Install the VS Code package for your distribution. You need the system's build tools. On Ubuntu or Debian, run `sudo apt install build-essential`. Then follow the Rustup instructions on the Rust website.

Close and reopen VS Code after installing. Rustup installs Cargo, which sets up, builds, and runs Rust projects.

Open these addresses in your browser.

- **Download VS Code.** `https://code.visualstudio.com/download`
- **Install Rust.** `https://rust-lang.org/tools/install/`
- **Download Build Tools.** `https://visualstudio.microsoft.com/downloads/`

## 2. Open a folder and set up the file

Search for `rust-lang.rust-analyzer` in **Extensions** and install **rust-analyzer** from The Rust Programming Language. For debugging, also install Microsoft's **C/C++** on Windows, or **CodeLLDB** (`vadimcn.vscode-lldb`) on macOS or Linux.

Create a folder named `dojo-rust` in Documents and select it with **File > Open Folder**. Open **Terminal > New Terminal** and type `rustc --version` and `cargo --version`. Both commands should show a version. In that same terminal, create the project with `cargo init --bin --edition 2021 .`. The dot means the current folder, and Cargo creates `Cargo.toml` and `src/main.rs`. Open `src/main.rs` in the Explorer, replace its contents, and save.

```rust run
fn main() {
    let price = 5;
    let quantity = 3;
    let total = price * quantity;
    println!("{total}");
}
```

Predict before you run what value `total` will hold and when the result will appear.

## 3. Build and run in the integrated terminal

- **Windows, PowerShell.** Run `cargo run`.
- **macOS.** Run `cargo run`.
- **Linux.** Run `cargo run`.

Cargo reads `Cargo.toml`, compiles the program, and starts it. After Cargo's messages, you will see `15` on its own line. If Cargo cannot find `Cargo.toml`, reopen the terminal from the `dojo-rust` folder.

## 4. Debug one step at a time

In VS Code settings, turn on **Debug: Allow Breakpoints Everywhere** if the Rust editor margin will not accept breakpoints. Click the margin next to `let total = price * quantity;`. The red dot marks where the program will pause. Click **Debug** above `fn main()`. You can also search for **Rust Analyzer: Debug** in the Command Palette.

When the program pauses, look for `price` and `quantity` under **Variables**. Press **Step Over** (F10) to run that line and stop at the next one. Now check that `total` is `15`. Press **Continue** (F5) and look at the output.

## 5. Common errors

Change `println!("{total}");` to `println!("{totl}");` and save. Open **View > Problems** and select the error for `main.rs`. Rust's terminal message includes `error[E0425]` (cannot find value `totl` in this scope). The file and line lead you to the name the compiler cannot recognize. Compare `totl` with the declaration of `total`, fix the name, and run `cargo run` again.

## 6. Redo a challenge from this route

Open “How many lines arrived” (`rs-12-line-count`) from unit 12. Copy its starter code into `src/main.rs` and finish the challenge. Save an `input.txt` file in the project root containing exactly two lines, `apple` and `pear`. From PowerShell run `Get-Content input.txt | cargo run`. On macOS or Linux run `cargo run < input.txt`. Both commands send the file to the program's input and close the input at the end. You should see `2`. Try again with an empty file and check that you get `0`.

## 7. Check your work

Check these boxes in your notes as you complete each action.

- [ ] I built and ran my project from the terminal.
- [ ] I paused the program and checked a variable's value.
- [ ] I found an error through Problems and tried two challenge inputs.

## New words

- **Cargo**. The Rust tool for organizing and building projects.
- **Breakpoint**. A marker that tells the debugger where to pause.
