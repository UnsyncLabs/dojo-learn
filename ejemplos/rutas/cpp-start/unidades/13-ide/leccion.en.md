<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Coding outside Dojo

You will write a C++ file on your computer, compile it, and inspect its variables while it runs. VS Code will be your IDE, an editor with a file explorer, terminal, and debugger in the same window. The compiler translates your text file into an executable program. Each system needs its own compiler.

## 1. Install the editor and C++ tools

- **Windows.** Run the VS Code User Installer. Also install **Build Tools for Visual Studio**. In the Microsoft installer, select **Desktop development with C++** and keep the MSVC compiler and Windows SDK that come with that workload.
- **macOS.** Move VS Code to **Applications**. Open Terminal and run `xcode-select --install`. The installer sets up the Apple developer tools, including Clang for compiling and LLDB for debugging.
- **Linux.** Use the VS Code package for your distribution. On Ubuntu or Debian, run `sudo apt install build-essential gdb` to install GCC, which includes `g++`, and the GDB debugger. On other distributions, install the equivalent packages.

Open these addresses in your browser.

- **Download VS Code.** `https://code.visualstudio.com/download`
- **Download Build Tools.** `https://visualstudio.microsoft.com/downloads/`
- **MSVC guide for VS Code.** `https://code.visualstudio.com/docs/cpp/config-msvc`

## 2. Open a folder and create the file

Create a folder named `dojo-cpp` in Documents. On Windows, close your VS Code windows. Find **Developer PowerShell for VS** in Start and open it. Switch to your folder with `Set-Location "YOUR_FOLDER_PATH"`, using the full path, and run `code .`. That lets VS Code inherit the compiler commands. If `code` is missing, check that the VS Code installer added the editor to PATH and reopen Developer PowerShell. On macOS or Linux, open the folder with **File > Open Folder**.

In **Extensions**, install Microsoft's **C/C++** (`ms-vscode.cpptools`). In the Explorer, click **New File**, name it `main.cpp`, and save this program.

```cpp run
#include <iostream>

int main() {
    int price = 5;
    int quantity = 3;
    int total = price * quantity;
    std::cout << total << '\n';
}
```

Predict before you run which number will appear and which operation produces it.

## 3. Compile and run in the integrated terminal

Open **Terminal > New Terminal**. On Windows, use the PowerShell profile inside the VS Code window you launched from Developer PowerShell. Run the two commands for your system in order.

- **Windows, PowerShell.** Build with `cl /std:c++17 /EHsc /Zi main.cpp /Fe:main.exe` and run with `.\main.exe`.
- **macOS.** Build with `clang++ -std=c++17 -g main.cpp -o main` and run with `./main`.
- **Linux.** Build with `g++ -std=c++17 -g main.cpp -o main` and run with `./main`.

The first command creates the executable. The `/Zi` and `-g` options add debug information that connects the executable to lines in your code. The second command starts the program. You should see `15`.

## 4. Pause on a line and inspect variables

With `main.cpp` open, click in the margin beside `int total = price * quantity;`. The red dot is a *breakpoint*. Open the arrow menu at the top of the editor and choose **Debug C/C++ File**. If a list appears, select the compiler for your system (**cl.exe**, **clang++**, or **g++**) with the option to build and debug the active file.

When it pauses, look for `price` and `quantity` under **Variables**. Press **Step Over** (F10) to run one line and watch `total` appear. Press **Continue** (F5) to let the program finish.

## 5. Common errors

On the output line, change `total` to `totl` and save. Open **View > Problems** and select the diagnostic to jump to that name. With GCC, compiling again in the terminal shows `error: ‘totl’ was not declared in this scope`. The wording varies by compiler. Find the first error, read its line, and compare the name with the declaration. Fix it and rebuild before running again.

## 6. Redo a challenge from this route

Open “Step 1: the letter” (`cpp-12-letters`) from unit 12 and copy its starter code into `main.cpp`. Finish the function and compile again. After starting the program, type `2`, `90`, and `49`, each on its own line. You should see `90 A` and `49 F`. If one fails, pause inside `letterFor` and check which value the function receives and which condition is true.

## 7. Check your work

Check these boxes in your notes as you complete each action.

- [ ] I compiled and ran my program from the integrated terminal.
- [ ] I stepped one line in the debugger and inspected `total`.
- [ ] I opened an error through Problems and tested the challenge boundaries.

## New words

- **Executable**. A compiled file that the operating system can start.
- **Breakpoint**. A marker where the debugger pauses your program.
