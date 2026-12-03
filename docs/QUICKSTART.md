# From keyboard test to first PS5 match

This is the v0.1 workflow. The app prepares your controls; chiaki-ng sends them to the PS5. You need the PS5 copy of FC 27, a Windows PC or supported Mac, and a keyboard. The PC does not need to run the PC edition of FC.

## 1. Establish a working Remote Play connection

1. Download chiaki-ng from its [official GitHub releases](https://github.com/chiaki-ng/chiaki-ng/releases). Follow its [setup guide](https://chiaki-ng.github.io/chiaki-ng/setup/).
2. On PS5, enable **Settings → System → Remote Play → Enable Remote Play**.
3. Put the PS5 and computer on the same local network. Ethernet is preferable for the first latency test.
4. Register the PS5 using chiaki-ng's registration instructions. Complete any account authorization within chiaki-ng; never paste passwords or exported INI files into GitHub issues or this project's logs.
5. Start a normal stream and confirm that you see and can control the PS5 before continuing.

If this connection does not work, fix it in chiaki-ng first. The profile editor does not repair console registration or networking.

## 2. Choose and test a layout

Launch FC Keyboard Bridge using the README commands. Pick a preset and click **Start key test**.

| Default arrow preset | Key |
| --- | --- |
| Move | Arrow keys |
| Pass / Cross button | S |
| Shoot / Circle button | D |
| Lob / Square button | A |
| Through ball / Triangle button | W |
| Sprint / R2 | E |
| Shield or jockey / L2 | C |
| L1 / R1 | Q / F |
| Right stick | I / K / J / L |
| D-pad up / down / left / right | T / G / H / B |
| Pause / Options | Return |
| Touchpad click | Backspace |
| Left / right stick click | X / Z |
| Create / PS | F11 / F12 |

These are proposed mappings, not FC 27's native PC keyboard defaults. The game determines contextual actions. Mac function keys may require Fn or a keyboard setting to send F11/F12; rebind them if the OS intercepts them. Use the main keyboard digits for the WASD preset's right-stick bindings; keypad behavior is not validated.

Hold movement, sprint and an action simultaneously. Release one at a time. If your keyboard misses a combination, try different keys: keyboard ghosting can prevent some combinations from reaching any software.

Press Escape to stop. Edit keys as needed. A conflict is rejected instead of silently changing another control; temporarily assign an unused key if you want to swap two bindings. Save your layout as JSON.

## 3. Export a separate chiaki-ng profile

1. Stop the chiaki-ng stream. Set chiaki-ng's interface language to **English** and restart it if requested.
2. In chiaki-ng, use **Export Settings**. Save a fresh file such as `chiaki-original.ini` outside this repository. Keep it as a private backup.
3. In FC Keyboard Bridge, click **Prepare chiaki-ng profile…**.
4. Select that original exported INI, then save to a **new** file such as `fc-keyboard-bridge.ini`. Choose a location on your computer's normal local disk.
5. In chiaki-ng, use **Import Settings** to import the new file. Select the profile **FC Keyboard Bridge** if it is not already active.
6. Check chiaki-ng's keyboard mappings. Cross should be S, Circle should be D, and Left Stick Up should be Up for the arrow preset. If these differ, stop and use the backup; do not assume the import worked.
7. Restart the stream for the new mapping to take effect.

The generated profile retains your console registration and other exported settings. It enables keyboard-controller input and disables mouse-to-touchpad input. It does not enable mouse aiming. Your original named chiaki-ng profile remains intact. Importing again replaces only the target `FC Keyboard Bridge` profile; the app never overwrites an existing output INI.

The source and output INI files can contain registration keys and PSN tokens. Keep them private and delete them through your normal file manager when you no longer need them. Sharing the JSON keyboard layout is sufficient for support.

## 4. Test FC on your PS5

1. Launch FC 27 on the PS5 and choose the **Classic controller preset**.
2. Open the **offline Practice Arena**.
3. Keep chiaki-ng's stream window focused on the computer. You may watch the PS5's TV/HDMI screen while the computer sends inputs.
4. Test movement in all eight directions, then stop completely.
5. Test a short pass and a longer held pass. Repeat for shooting; confirm that releasing the key releases the button.
6. Test sprint + movement + pass/shot together.
7. Check right-stick directions, pause, menus and player switching.
8. Play one offline match. Record the chiaki-ng version, operating system, keyboard model, connection type and which combinations failed or felt delayed. Do not include INI files or account details.

## Restore your previous setup

Stop the stream and switch back to your original chiaki-ng profile, or import `chiaki-original.ini` to restore its exported state. Restart the stream. Your JSON profile and the original INI were never modified during export.

## Troubleshooting

- **The editor preview works but the game ignores keys:** focus chiaki-ng, select the FC Keyboard Bridge profile, enable keyboard input if needed and restart the stream. This editor is not a background bridge.
- **Settings version rejected:** keep the original file and report your chiaki-ng version. Do not hand-edit the format version to bypass validation.
- **Mapping labels are wrong:** set chiaki-ng to English before exporting and importing. Localized keymap names are outside this milestone.
- **Missed combinations:** check the local preview, keyboard rollover and OS function-key shortcuts.
- **Delay:** compare watching the HDMI screen with the stream, and compare Ethernet with Wi-Fi. The local hold timer is not a latency benchmark.
- **Mouse does nothing:** expected in v0.1. Use the mapped right-stick keys for now.

Windows/macOS application tests and on-console testing are separate checks. Until a real PS5 test has passed, treat the export as an experimental integration.
