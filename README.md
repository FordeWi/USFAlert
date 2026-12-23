# USFAlert Bot


## Overview

The USFAlert Bot is a system to automatically search for and register the user for classes at the University of South Florida. It automatically polls the system on a three-minute loop searching for open seats in the selected classes, entering a "panic mode" if an open seat is found, registering then quitting.

Disclaimer: USF IT policies are vague regarding these sorts of programs. From speaking with the USF IT department previously, I, FordeWi, have been told that such programs are acceptable for personal registration use, but must not be used to sell seats in classes. Users are responsible for ensuring their usage of this program is within USF guidelines. For personal/educational use only.


## Process

Three primary files are used, alongside one params file. `main.py` runs the core loop, `gui.py` is an optional but recommended GUI, and `input.py` is a secondary file designed to take input of SMS codes without a permanent GUI.

1. `main.py` is the brain of the project. It reads from `params.txt`, then runs a number of functions, first configuring the webdriver and correct, logged-in browser state, then running a loop to check for seat openings in the selected classes every 3 minutes.
2. `gui.py` is an optional file that streamlines the running process. It allows the monitoring of the `main.py` program even when run as headless, and provides simple stop/start functionality. Outputs from the `main.py` script are piped into the GUI window. `gui.py` is built using the FreeSimpleGUI package.
3. `input.py` is a file built to solve one problem: how to take input of the SMS code while allowing the program to run entirely headless. When `main.py` detects the SMS verification method, it will open `input.py` in a separate terminal window and allow the user to input the code. It then closes and the bot continues running in the background.


## Requirements

Windows is required, as the subprocess functionality used to open `input.py` relies on Windows libraries.

Google Chrome must be installed.


## Setup

Use `python -m venv .venv` to create the initial virtual environment, then `pip install -r requirements.txt` inside the venv to download required packages.

Ensure `params.txt` is configured correctly and in the current directory, with information placed on the following lines:
1. USF email
2. USF password
3. Blank Line
4. Course ID (Subject and Number separated by a space, as in COP 1000)
5. Course Registration Number (typically abbreviated as CRN)
* Repeat lines 3-5 for each class the bot should search for. Ensure there are no blank lines at the end of the file.

In the `search_class` function, there is a line that selects a dropdown, `dropdown.select_by_index(4)`. The correct item to select will occasionally change. If the bot has errors at that line, go to the previous web address in the code while logged into a USF account, find the desired semester in the dropdown, and count what number it is from the top, starting at 0. Replace the number on the `select_by_index` line with the counted number.


## Usage

The bot can be run either entirely headless or with a lightweight GUI. Commands must be run inside the virtual environment.

* Headless: Run `python main.py`. Program requires constant user attention for the first 1-2 minutes to complete 2-factor authentication.
* GUI: Run `python gui.py`, then press Start Bot. Program requires user attention once 2-factor authentication information/action is requested in the GUI.

Two forms of 2FA are accepted: SMS code or Microsoft Authenticator. The selected form is automatically detected. If SMS code is chosen, a terminal window will appear and accept the code. If Microsoft Authenticator is chosen, the two-digit code appears in the program output. Enter the code if prompted, then select "Approve" or "Yes" in the Microsoft Authenticator app.


## Attribution

AI-generated code or AI tools were not used during development. All code is human-written.