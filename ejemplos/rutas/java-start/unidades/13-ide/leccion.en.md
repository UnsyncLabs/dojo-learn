<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Coding outside Dojo

Now you will run Java 21 on your computer. You will use VS Code as your IDE, an editor that puts the file explorer, terminal, and debugger in one window. The JDK is the Java Development Kit. It includes `javac` to compile your code and `java` to run the result.

## 1. Install VS Code and the JDK

- **Windows.** Download and run the VS Code User Installer. On the Eclipse Adoptium website, select **JDK 21**, Windows, and your computer's architecture. Open the `.msi` installer and enable the option to add Java to PATH, the list of folders your terminal searches for commands.
- **macOS.** Move VS Code to **Applications**. Download the Temurin JDK 21 `.pkg` for Apple Silicon or Intel, depending on your Mac, and run it.
- **Linux.** Install the VS Code package for your distribution. Install a **JDK 21** from your package manager if available. On Ubuntu 24.04, for example, run `sudo apt install openjdk-21-jdk`. Adoptium also provides Linux packages and installation instructions.

Close and reopen VS Code after installing the JDK. If you have several JDKs, check that your terminal and editor use Java 21.

Open these addresses in your browser.

- **Download VS Code.** `https://code.visualstudio.com/download`
- **Download Temurin JDK 21.** `https://adoptium.net/temurin/releases?version=21`

## 2. Open a folder and create the file

Open **Extensions**, search for `vscjava.vscode-java-pack`, and install Microsoft's **Extension Pack for Java**. It includes Red Hat's language extension and Microsoft's Java debugger. If VS Code asks you to choose a JDK for the folder, run **Java: Configure Java Runtime** from the Command Palette and select Java 21 for files outside a project.

Create a folder named `dojo-java` in Documents and select it through **File > Open Folder**. Click **New File** in the Explorer. Type `Main.java` with a capital M so the filename matches the public class. Save this code.

```java run
public class Main {
    public static void main(String[] args) {
        int price = 5;
        int quantity = 3;
        int total = price * quantity;
        System.out.println(total);
    }
}
```

Predict before you run which number will appear and which line calculates it.

## 3. Compile and run from the integrated terminal

Open **Terminal > New Terminal**. Type `javac -version` and `java -version`. Look for `21` in both results. If `javac` is missing, check that you installed a JDK and the terminal can find its `bin` folder.

- **Windows, PowerShell.** Compile with `javac Main.java` and run with `java -cp . Main`.
- **macOS.** Compile with `javac Main.java` and run with `java -cp . Main`.
- **Linux.** Compile with `javac Main.java` and run with `java -cp . Main`.

The compiler creates `Main.class`. The `-cp .` option tells Java to look for the compiled class in the current folder. You should see `15`.

## 4. Debug one line at a time

Click the margin beside `int total = price * quantity;` to set a breakpoint. When **Run | Debug** appears above `main`, click **Debug**. The program pauses before the multiplication. Look for `price` and `quantity` under **Variables**. Press **Step Over** (F10) to run that line and look for `total` with a value of `15` when you reach the next line. Press **Continue** (F5) to print it.

## 5. Common errors

Remove the semicolon from `System.out.println(total);` and save. Open **View > Problems** and click the message for `Main.java`. Compile in the terminal too. The `javac` output says `error: ';' expected` and places a `^` where it detected the problem. Put the semicolon back, save, and compile again. Check the result once `javac` finishes without errors.

## 6. Redo a challenge from this route

Open “Step 1: letter grades” (`java-12-letters`) from unit 12. Copy its starter code into `Main.java` and finish the program. Compile and run from the terminal. Type `90` and press Enter. You should see `A`. Repeat with `89` and verify that it prints `B`. If both inputs give the same letter, set a breakpoint on the condition that chooses between them.

## 7. Check your work

Check these boxes in your notes as you complete each action.

- [ ] I compiled and ran my class from the terminal.
- [ ] I paused the program and saw the result of an assignment.
- [ ] I opened an error through Problems and checked two neighboring scores.

## New words

- **JDK**. The toolkit for developing and running Java programs.
- **Breakpoint**. A marker where the debugger pauses the program.
