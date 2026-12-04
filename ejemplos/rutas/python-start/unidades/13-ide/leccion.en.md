<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Coding outside Dojo

You already know how to write Python programs. Now you will save one on your computer, run it from a terminal, and pause it just before it prints a result. You will use Visual Studio Code (VS Code) as your IDE, an editor that brings your files, terminal, and debugger into one window. Python runs your code through its interpreter, which you install separately.

## 1. Install the editor and Python

- **Windows.** Download and run the VS Code User Installer. From Python.org, install stable Python 3 using the recommended Windows method. If you use the classic installer and see **Add Python to PATH**, check that box. Close and reopen VS Code after installing Python so it picks up the new commands.
- **macOS.** Download VS Code for your Mac and move the app to **Applications**. Download and open the Python 3 installer for macOS. If you have several installations, check which version `python3` starts.
- **Linux.** Download the VS Code package for your distribution. On Ubuntu or Debian, you can open the `.deb` file with your software installer. Python 3 is usually already available. If it is missing on Ubuntu or Debian, install it with `sudo apt install python3`.

Open these addresses in your browser.

- **Download VS Code.** `https://code.visualstudio.com/download`
- **Download Python.** `https://www.python.org/downloads/`

## 2. Open a folder and create the file

Open **Extensions** from the sidebar. Search for `ms-python.python` and install Microsoft's **Python** extension. For debugging, you also need Microsoft's **Python Debugger** (`ms-python.debugpy`). Install it if it did not appear alongside the Python extension.

Create a folder named `dojo-python` in Documents. Choose **File > Open Folder** and select that folder. In the VS Code Explorer, click **New File**, name it `total.py`, and save this code.

```python run
price = 5
quantity = 3
total = price * quantity
print(total)
```

Predict before you run which number you will see and which line calculates it. Saving the file lets the terminal run the changes you just typed.

## 3. Run the program in the integrated terminal

Open **Terminal > New Terminal**. A terminal accepts typed commands and opens in your project folder. If you just installed Python, open a fresh terminal before checking the version.

- **Windows, PowerShell.** Check the version with `py --version` and run the file with `py total.py`.
- **macOS.** Check the version with `python3 --version` and run the file with `python3 total.py`.
- **Linux.** Check the version with `python3 --version` and run the file with `python3 total.py`.

You should see `15`. If the command reports a missing file, run `Get-Location` in PowerShell or `pwd` on macOS and Linux to check your current folder.

## 4. Pause the program and inspect the variables

Open the Command Palette from **View** and run **Python: Select Interpreter**. Pick the Python 3 installation you just checked. Click in the left margin of `total = price * quantity`. The red dot is a *breakpoint*. It tells the debugger where to pause before running a line.

With `total.py` open, press **F5**. If prompted, choose **Python Debugger**, then **Python File**. Under **Variables**, you will see `price` set to `5` and `quantity` set to `3`. Press **Step Over** (F10) to run the multiplication and stop at `print(total)`. Check that `total` is `15`. Press **Continue** (F5) to print it.

## 5. Common errors

Delete the closing parenthesis in `print(total)` and save. Open **View > Problems** and click the diagnostic for `total.py`. The editor jumps to the reported line. If you run the file in the terminal, Python shows `SyntaxError: '(' was never closed`. Read the filename, line, and message. Restore the parenthesis, save, and verify that the error goes away and `15` prints again.

## 6. Redo a challenge from this route

Open “Validate a batch” (`py-12-inventory-row`) from unit 12. Copy the starter code into `inventory.py`, solve the challenge, and run `py inventory.py` on Windows or `python3 inventory.py` on macOS and Linux. Type `A:3` and press Enter. Compare the result with the instructions. Run the program again with a blank line and check that it prints `0`. If a case fails, set a breakpoint after reading the input and inspect what the variable holds.

## 7. Check your work

Check these boxes in your notes as you complete each action.

- [ ] I ran a file from my folder and saw the result in the terminal.
- [ ] I paused the program, stepped one line, and watched a variable change.
- [ ] I opened an error from Problems and tried two challenge inputs.

## New words

- **Interpreter**. A program that reads and executes Python code.
- **Debugger**. A tool for pausing a program and inspecting its state.
