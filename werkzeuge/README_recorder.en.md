# SC Balance Recorder

Records your aUEC balance while you play Star Citizen: one line per change in `kontostand.jsonl` (time, balance, ship class). The **Sessions** tab of the Trade Planner and of the SC Cockpit uses it to show how your balance really changed in each session, including sales, fuel, repairs, fines and rewards. Windows only.

The full guide with tutorial, all settings, troubleshooting and how to turn it off is in `TELEMETRY.md` next to this file.

## Set up once

1. Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/) and tick "Add python.exe to PATH", or type `winget install Python.Python.3.12` in PowerShell.
2. Unzip this folder to a fixed place, for example under Documents.
3. Double-click `Set_up_telemetry.bat`. It creates a separate Python environment in `%USERPROFILE%\.venvs\sc-telemetrie`, installs `grpcio` there and turns on the telemetry of the game (`GRPC_CLIENT_SERVER_ENABLED=true`, valid up to 4.10). Running it again does no harm.
4. Quit the RSI Launcher **from its icon in the notification area** of the taskbar and start it again. Closing its window or restarting only the game is not enough.

From 5.0 on, according to the GameGlass documentation, `server.game.telemetry.enabled = 1` in `user.cfg` replaces the variable. We have not checked this yet.

## Every time you play

Double-click `Record_balance.bat`, keep the window open and play. The recorder waits for the game by itself and survives restarts of the game. Stop it with Ctrl+C.

At the first start the window asks once whether to start with Windows. Answer **y** and you no longer have to think of it.

| File | What it does |
|---|---|
| `Set_up_telemetry.bat` | Sets everything up, once. |
| `Record_balance.bat` | Records while you play. |
| `Choose_folder.bat` | Picks and remembers another folder for the files. |
| `Autostart.bat` | Turns starting with Windows on or off. |
| `Update.bat` | Replaces an installed recorder with the version in this folder. |
| `kontostand_aufzeichnen.py`, `rekorder_aktualisieren.py` | The programs behind the start files. |

## Good to know

- **Where is the file?** The window shows it at the start. By default it is next to the LIVE folder, for example `C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\kontostand.jsonl`. If the program does not find Star Citizen or may not write there, it uses `%LOCALAPPDATA%\SC-Cockpit\`.
- **New version?** Unzip the new package anywhere and double-click `Update.bat` in it. It finds your installed recorder, asks before closing it and keeps your balance history and settings.
- **Moved the game?** At its next start the recorder carries your history into the new file and says so. The old file stays.
- **Two files with German names:** `kontostand.jsonl` is the balance history. `zustand.json` is the latest state of your ship and your vitals for the live board of the SC Cockpit, replaced about every 2 seconds. Please keep the names, the planner and the cockpit look for them.
- **Used the German package before?** Keep going with this one. It writes to the same files and remembers the same settings. If the recorder starts with Windows, start `Record_balance.bat` once by hand; from then on the autostart uses the new folder.
- **Privacy:** the files hold no player name and no IDs, and the program sends nothing to the internet. Only the setup downloads the `grpcio` package.
- **After a patch** the balance may sit elsewhere in the data stream. The recorder then says "Balance not found" instead of writing wrong numbers. The field numbers come from our own test with 4.10.3, because CIG publishes no description.
