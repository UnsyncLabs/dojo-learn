<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Python outside Dojo

## Why it matters

In Dojo, you write a program and run it at the desk. On your computer, you can keep the logic in several files, install tools for that project, and run the same tests whenever you change something. Here you will set up a small project folder for calculating an average.

## Create and activate the environment

With Python 3 installed, create a folder named `reading-report` and open a terminal in it. `venv` creates a virtual environment in `.venv` with an interpreter and a place to install the project's packages. Use the commands for your system.

**Windows, PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS and Linux, Bash or Zsh**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Activation makes `python` point to the environment's interpreter in that terminal. Check the path with `python -c "import sys; print(sys.executable)"`. Before you run it, predict which folder will appear in the path. When you open a new terminal, activate the environment again. If PowerShell blocks the activation script, you can use `.\.venv\Scripts\python.exe` in place of `python` in the following commands.

## Install the test tool

Create `requirements.txt` in the project folder with this line.

```text
pytest
```

Install the packages in that file with the active interpreter's `pip`. Installation needs access to the package index or a local copy of the packages. Keep `requirements.txt` with the code so you can reinstall the dependencies in another environment.

```shell
python -m pip install -r requirements.txt
python -m pip show pytest
```

Predict before you run. If you activated `.venv`, which folder should appear in the path printed by `pip show`? The `Location` line shows where the package was installed.

## Split the calculation and the startup code

Save the function in `readings.py`. It returns zero for an empty list. The block also shows two trial calls. Copy only the function definition into the file.

```python run
def average(values):
    if not values:
        return 0
    return sum(values) / len(values)


print(average([2, 4, 6]))
print(average([]))
```

Predict before you run. What prints for the three readings? What value prints for the empty list?

Create `main.py` in the same folder. The `import` finds the function in your `readings.py` module. The startup guard lets you import `main` without printing the report.

```python
from readings import average


def main():
    print(average([2, 4, 6]))


if __name__ == "__main__":
    main()
```

Run these from the project folder. Predict which of the two lines prints the average and which stays quiet.

```shell
python main.py
python -c "import main"
```

## Run your first test

Before creating the file, try an assertion by itself. Predict before you run whether you will see any text at the desk when the equality holds.

```python run
result = sum([2, 4, 6]) / 3
assert result == 4
```

Create `test_readings.py` alongside the other files. `pytest` finds files whose names start with `test_` and runs functions whose names begin the same way. The test function uses `assert` to compare your function's return value with the expected value.

```python
from readings import average


def test_average():
    assert average([2, 4, 6]) == 4
```

Run the test with the same interpreter you used to install the tool.

```shell
python -m pytest -q
```

Predict before you run. If you change the expected value from `4` to `5`, what will the report show? Try that change, then restore `4` to see the test pass again.

## Common mistakes

- `No module named pytest`. Check which interpreter is active and install the dependencies with that same `python`.
- In PowerShell, `Activate.ps1` can fail with "running scripts is disabled on this system". Allow your own scripts once with `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` and activate the environment again.
- `ModuleNotFoundError: No module named 'readings'`. Save the module as `readings.py` alongside `main.py` and the test.
- If the terminal says it cannot find `main.py`, check that you are in the project folder with `Get-Location` in PowerShell or `pwd` in Bash or Zsh.

## Try it

- Add a test that checks what the function returns when there are no readings.
- Split the parsing and startup code of one of the project challenges into two files. Use bad input to see how the exception travels.
