# SC Balance Recorder

Records your aUEC balance while you play Star Citizen: one line per change in `kontostand.jsonl` (time, balance, ship class). The **Sessions** tab of the Trade Planner and of the SC Cockpit uses it to show how your balance really changed in each session, including sales, fuel, repairs, fines and rewards. Windows only.

The full guide with tutorial, all settings, troubleshooting and how to turn it off is in `TELEMETRY.md` next to this file.

## Set up once

1. Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/) and tick "Add python.exe to PATH", or type `winget install Python.Python.3.12` in PowerShell.
2. Unzip this folder to a fixed place, for example under Documents.
3. Double-click `Set_up_telemetry.bat`. It creates a separate Python environment in `%USERPROFILE%\.venvs\sc-telemetrie`, installs `grpcio` there and turns on the telemetry of the game (`GRPC_CLIENT_SERVER_ENABLED=true`, valid up to 4.10). Running it again does no harm.
4. Quit the RSI Launcher **from its icon in the notification area** of the taskbar and start it again. Closing its window or restarting only the game is not enough.

5. **From Star Citizen 5.0:** in the game open **Options → Comms, FOIP, VR & Head Tracking**, set **Game Telemetry** to **Yes** and copy the **Game Telemetry Passphrase**. The recorder asks for it at its first start.

Instead of the menu, according to CIG, `server.game.telemetry.enabled = 1` and `server.game.telemetry.passphrase = …` in `user.cfg` (folder `LIVE`) work as well. A passphrase set there is taken by the recorder by itself.

## Every time you play

Double-click `Record_balance.bat`, keep the window open and play. The recorder waits for the game by itself and survives restarts of the game. Stop it with Ctrl+C.

**Passphrase:** At the first start, and whenever the game refuses it (for example after **New Passphrase** in the game), the window asks for the passphrase. Paste it with right-click or Ctrl+V and press Enter; the input stays hidden. The recorder remembers it in `%APPDATA%\SC-Cockpit\rekorder.json` on this computer only.

At the first start the window asks once whether to start with Windows. Answer **y** and you no longer have to think of it.

| File | What it does |
|---|---|
| `Set_up_telemetry.bat` | Sets everything up, once. |
| `Record_balance.bat` | Records while you play. |
| `Choose_folder.bat` | Picks and remembers another folder for the files. |
| `Autostart.bat` | Turns starting with Windows on or off. |
| `Capture_positions.bat` | Turns capturing `/showlocation` positions for the Nyx I resource map on or off. |
| `StreamDeck/` | Stream Deck key FUND: profiles per device, icon, guide `GUIDE_FIND_key.en.md`. |
| `Update.bat` | Replaces an installed recorder with the version in this folder. |
| `kontostand_aufzeichnen.py`, `positionen.py`, `rekorder_aktualisieren.py` | The programs behind the start files. |

**Positions for the Nyx I resource map (recorder 3.1.0 and later, optional):** at the first start the window asks once whether the recorder should capture positions from `/showlocation`. The game command `/showlocation` puts your position into the clipboard. The recorder reads the clipboard only when it changes and keeps only that text; it drops everything else. It converts it to latitude, longitude and height above Nyx I and writes `positionen_nyx1.json` next to `kontostand.jsonl`. The [Nyx I resource map](https://jaegerfeld.github.io/sc-guides/SC_Nyx_I_Rohstoffkarte_Guide.html?lang=en) shows the positions once you connect the file there (Chrome or Edge). No telemetry needed.

- **k (find key):** a position counts as a find if you press **Ctrl+Alt+Shift+F** at most 10 seconds before, otherwise as a waypoint. That keeps `/showlocation` for other tools (such as VerseGuide) off the map as finds. Handy as a Stream Deck or VoiceAttack key: first the combination, then `/showlocation`. **Ready-made Stream Deck key FUND** in the package's `StreamDeck` folder: one profile per device to import, the icon and the guide `GUIDE_FIND_key.en.md` (also for building it by hand). `Update.bat` does not bring this folder; if you already have the recorder, take it from the zip. From 3.1.1 the recorder keeps the combination's F to itself, so the game opens no radial menu. Put another combination into `rekorder.json` as `"fund_taste": "Ctrl+Alt+F9"`.
- **a (all):** every `/showlocation` on Nyx I counts as a find.

If the recorder starts minimised with Windows, it does not ask (nobody would see the window); `Update.bat` asks instead when you move to 3.1.0. Change it any time with `Capture_positions.bat`. The file keeps the last 24 hours. Nyx I only: the recorder does not save other places. The conversion comes from our own measurements (24 December 2026, less than 0.05° from VerseGuide); whether it holds across patches is still open.

## Good to know

- **Where is the file?** The window shows it at the start. By default it is next to the LIVE folder, for example `C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\kontostand.jsonl`. If the program does not find Star Citizen or may not write there, it uses `%LOCALAPPDATA%\SC-Cockpit\`.
- **New version?** Unzip the new package anywhere and double-click `Update.bat` in it. It finds your installed recorder, asks before closing it and keeps your balance history and settings.
- **Moved the game?** At its next start the recorder carries your history into the new file and says so. The old file stays.
- **Two files with German names:** `kontostand.jsonl` is the balance history. `zustand.json` is the latest state of your ship and your vitals for the live board of the SC Cockpit, replaced about every 2 seconds. Please keep the names, the planner and the cockpit look for them.
- **Used the German package before?** Keep going with this one. It writes to the same files and remembers the same settings. If the recorder starts with Windows, start `Record_balance.bat` once by hand; from then on the autostart uses the new folder.
- **Privacy:** the files hold no player name and no IDs (`positionen_nyx1.json` only time, latitude, longitude, height and find or waypoint), and the program sends nothing to the internet. Only the setup downloads the `grpcio` package. The passphrase is never shown and is kept only in `rekorder.json`; do not pass that file on.
- **After a patch** the balance may sit elsewhere in the data stream. The recorder then says "Balance not found" instead of writing wrong numbers. The field numbers come from our own test with 4.10.3 and match the description CIG published with 5.0.
- **Independent fan tool:** not endorsed by Cloud Imperium Games or Roberts Space Industries. It only reads the telemetry on your computer and never triggers an action in the game.
- **Questions, bugs and privacy:** [issues in the repo](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/issues).
