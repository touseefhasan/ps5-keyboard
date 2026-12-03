# FC Keyboard Bridge

A small Windows/macOS desktop tool for preparing a keyboard layout for **EA SPORTS FC 27 on PS5**, using **chiaki-ng** as the Remote Play client.

**v0.1 is a profile editor and local input tester.** It prepares a separate chiaki-ng settings profile; chiaki-ng handles the real PS5 connection and input transmission. Console gameplay has not yet been verified with this tool. Mouse control is planned, not implemented.

![FC Keyboard Bridge profile editor](docs/preview.png)

## What works in this milestone

- Two editable starting layouts: arrow-key movement or WASD movement.
- All 26 controller inputs, including triggers, both sticks, tactics and menus.
- Duplicate-key rejection; JSON profile save/load.
- Local preview of simultaneous inputs and hold duration; Escape and app switching release all preview inputs.
- A separate, named `FC Keyboard Bridge` chiaki-ng profile made from your own settings export.
- The original exported INI remains unchanged. Existing output files are never overwritten.

## Run on Windows

Install **Python 3.12** from [python.org](https://www.python.org/downloads/). Download this repository using GitHub's **Code → Download ZIP**, extract it, and open PowerShell in the extracted folder containing `pyproject.toml`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m fc_bridge
```

For later launches, only the last command is needed. No PowerShell activation or execution-policy change is required.

## Run on Mac

Install Python 3.12 from [python.org](https://www.python.org/downloads/). In Terminal, change to the extracted repository folder, then:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m fc_bridge
```

The current Qt dependency requires macOS 14+. The complete PS5 workflow currently targets Apple Silicon Macs with macOS 15+, matching [chiaki-ng's published Mac packages](https://github.com/chiaki-ng/chiaki-ng/blob/main/docs/setup/installation.md). Intel Macs are not validated.

## Try it first

1. Pick a layout. The default uses **arrows** for movement and **S / D / A / W** for Cross / Circle / Square / Triangle.
2. Click **Start key test**. Hold **Up + E + D** together to preview movement, sprint and a shot button. Release D: the shot input should release while movement and sprint remain held.
3. Press **Esc** to stop testing. Change keys using the dropdowns, then **Save profile** to a JSON file.
4. Follow the [first-match guide](docs/QUICKSTART.md) to prepare and import the chiaki-ng profile.

No controller driver is installed. The app does not log in to PSN, store your PSN password, capture keys outside its own local test, or contact a server.

**Keep exported INI files private:** they contain console registration data and may include PSN tokens. Only key-binding JSON files are suitable for sharing. INI files are excluded from Git.

## Current limits

- Keyboard only. Mouse-to-stick mapping and a built-in connection are future milestones.
- You must keep the **chiaki-ng stream window focused** during actual gameplay. This editor does not forward background inputs.
- FC action hints assume the Classic controller preset. Configure the game's controller layout accordingly.
- Keyboard stick directions are digital. They do not reproduce the full precision of an analog stick.
- The preview is not a network-latency measurement or a full simulation of chiaki-ng's stick processing.
- The export adapter targets chiaki-ng's English-language, version-2 settings format. Other formats are rejected; localized keymap names are not supported.
- Importing replaces an existing chiaki-ng profile named `FC Keyboard Bridge`. Use another profile for your original setup.
- No online-mode compatibility, publisher approval or input-rule exemption is claimed. Begin in offline Practice Arena.

## Development

```sh
python -m unittest discover -s tests -v
```

Run using the virtual environment's Python. UI tests use Qt's offscreen platform. GitHub Actions is configured for Windows and macOS; a passing workflow does not establish PS5 gameplay compatibility.

See [architecture and milestones](docs/ARCHITECTURE.md). This project is independent of EA, Sony and chiaki-ng.
