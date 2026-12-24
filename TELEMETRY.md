# Telemetry and Game.log – what we read, how to use it

As of: Star Citizen LIVE 5.0.0, balance recorder 3.0.0, 19 Dec 2026 (field measurements from 4.10.3).
[Deutsche Fassung](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRIE.md)

This guide explains which data the Trade Planner and the [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/) read from your game. It shows step by step how to set everything up and what each setting does. It keeps apart what we measured, what others document and what is only assumed.

## At a glance

We read from **two sources**. Both stay on your computer.

1. **The telemetry** is a live data stream that Star Citizen itself provides. A browser cannot read it directly. A small helper program, the **balance recorder**, writes values from it into a file.
2. **The Game.log** is a text file that the game creates anew on every start (plus older logs in the `logbackups` folder). The web page reads it directly when you load the log folder in the **Sessions** tab. You do not need to install anything for this.

| What you see | Source | Do you need the recorder? |
|---|---|---|
| Last shard, server, last place, last ship, last crash | Game.log | no |
| Own ships lost per session | Game.log | no |
| Buys and sales at commodity terminals (commodity, amount, price, place) | Game.log | no |
| **Recognised in the log** in the cargo ledger | Game.log | no |
| Reputation: completed missions per organisation | Game.log | no |
| Balance per session (column **Balance**, card **Last time**) | Telemetry | **yes** |
| **⏱ Measurement**: what a run earned | Telemetry + Game.log | **yes** |
| Labels on balance changes as buy or sale | Telemetry + Game.log | **yes** |
| Ship board in the SC Cockpit: ship, fuel, weapons, countermeasures, vitals | Telemetry | **yes** |

So the Game.log alone already gets you a lot. You only need the recorder if you want to know how your balance actually changed, or if you want to see the live ship board in the SC Cockpit.

## What the telemetry is

- Star Citizen offers a data stream on `127.0.0.1:2942`. Only your own computer can reach this address, not the network. Technically it is gRPC, service `sc.game.telemetry.v1.GameTelemetryService`, method `TelemetryStream`.
- It comes from CIG. With 5.0, CIG described it officially, with all fields: [Star Citizen SDK, Telemetry](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/telemetry/). It covers vitals, location, ship status, weapons, game state, the tracked contract and events.
- The stream runs only while the game runs, and it is off until you turn it on (see the tutorial).
- **Since 5.0 it needs a passphrase.** The game makes it; you copy it in the game and enter it once in the recorder. Without it the game hands out no data.
- In the stream, fields only have numbers. Our mapping comes from our own test run with 4.10.3. It matches the description CIG published with 5.0 (for example 6.2.4 = `uec_balance`, 3.2.2 = `class_name`).
- The recorder is an independent fan tool, not endorsed by Cloud Imperium Games or Roberts Space Industries. It only reads and never triggers an action in the game.

### What arrives in LIVE 4.10.3 (measured on 29 and 30 Nov 2026)

- About 17 messages per second, each a full snapshot of all values.
- **aUEC balance**: field 6.2.4. The value matched the in-game display exactly, down to the aUEC on buys and sales.
- **Ship**: class name in field 3.2.2, for example `ARGO_MOLE_Teach`.
- Vitals, stance and seat, fuel, weapons and countermeasures arrive as well. We inferred these meanings from the values; there is no documentation of the field numbers. The board in the SC Cockpit shows them (see below). So far we have checked pulse and gravity against the in-game display (1 Dec 2026: 60 bpm and 1.00 G in the mobiGlas). That showed our first mapping of these two fields was off by one place; this is fixed since cockpit 0.28.1. The other board values have not been checked one by one.

### New in 5.0 (according to CIG, not used by us yet)

- **Location** as a chain from the system down to the local place, plus the jurisdiction and whether you are in an armistice zone.
- **Tracked contract** with title, giver, current objective and end time, also **CrimeStat**, **quantum travel** with destination and time left, shields and ship health.
- **Game state** (menu, loading screen, in game) and a counter per snapshot. From 3.0.0 the recorder writes both to `zustand.json`.
- Cargo and inventory are not in the stream in 5.0 either. They stay in the Game.log.

### What did not arrive in 4.10.3

- **The location.** The documentation does not list it as a PTU field, yet it was missing in our test, on foot and in the ship. So the location still comes from the Game.log.
- **Cargo.** Neither with an empty nor with a loaded ship did any field appear that looks like cargo. Cargo is only in the Game.log.
- All fields the documentation lists as PTU fields: tracked mission, shard, universe time, shields, hull, CrimeStat.

### What we use from it

- **For the balance history**, two fields: **balance** and **ship class**. Only these go into `kontostand.jsonl`.
- **For the board** in the SC Cockpit (from Trade Planner 1.46.0) the recorder also writes `zustand.json`: ship class, flight values such as fuel, power groups, weapons, countermeasures, vitals (health, oxygen, hunger, thirst, body temperature, pulse), stance, balance and environment. What exactly is in it and what is not is under [The file `zustand.json`](#the-file-zustandjson-from-1460).

## What we read from the Game.log

The Game.log is detailed. We only use certain lines:

- **Session**: joining a shard, region, server, end of game and crash.
- **Place and ship**: where you were and which ship you flew last. Shard names as the game shows them when joining come from a table of our own screenshots. They only hold for the game build they were recorded in.
- **Losses**: own ships destroyed.
- **Commodity trading**:
  - Buy (`SendCommodityBuyRequest`): price, amount, shop and an **id of the commodity** (`resourceGUID`). The line holds no commodity name.
  - Sale (`SendCommoditySellRequest`): sum and amount.
  - After each buy the game lists your own containers at the place (`AddPlayerCommodityItem`). The difference before/after gives the containers bought. We only use this when exactly one commodity matches the amount bought.
  - **Which commodity it was** comes from four sources, in this order:
    1. the table [`waren_kennnummern.json`](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/waren_kennnummern.json) that every build brings along (since 1.44.0 all 201 commodities of the game, read from the game data of patch 4.10.3; Taranite, Gold and Ranta dung also checked by hand);
    2. ids your ledger remembered from earlier takeovers (in the browser);
    3. the commodity list the game writes into the log when you open the terminal, if it leaves only one commodity, also across several shops;
    4. a **suggestion from the price**: if the price per SCU at this place matches exactly one commodity in our price data (first exactly to ±1 aUEC, otherwise ±0.5 %), the ledger preselects it. This is an assumption, because community prices can be days old; you confirm it row by row.
- **Reputation**: completed missions with their contractor.

The Game.log also contains your player name, your account and server addresses. The page reads the files only in your browser and sends nothing anywhere. Chrome still asks "Upload files?" when loading; that is its dialog for any folder choice.

## Tutorial

### Part 1: Set up once (about 10 minutes)

You need Windows and Python 3.10 or newer.

1. **Check Python.** Open PowerShell and type `py --version`. If it shows 3.10 or higher, go on with step 2. Otherwise install Python from [python.org](https://www.python.org/downloads/) and tick "Add python.exe to PATH", or type `winget install Python.Python.3.12` in PowerShell.
2. **Get the package.** Open the [Trade Planner](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/) or the [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/) (area **Pilot**), then the **Sessions** tab, and click **⬇ Balance recorder (Windows)**. Or download [SC_Balance_Recorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Balance_Recorder.zip) directly.
3. **Unzip.** Unzip the folder `SC-Balance-Recorder` to a fixed place, for example under Documents. It holds five start files, the program, this guide and the licence. The package `SC-Kontostand-Rekorder` is the same program with German start files and a German window; both write to the same files.
4. **Set up.** Double-click `Set_up_telemetry.bat`. The window works through three steps and reports each:
   - `[1/3]` creates a separate Python environment in `%USERPROFILE%\.venvs\sc-telemetrie`. The rest of your Python stays untouched.
   - `[2/3]` installs the package `grpcio` there, which can read the data stream. This needs internet.
   - `[3/3]` sets the variable `GRPC_CLIENT_SERVER_ENABLED=true` for your Windows account. Up to 4.10 it turned the telemetry on. Whether 5.0 still needs it we have not checked; it does no harm.
5. **Restart the launcher.** This is the step where it most often goes wrong. Only programs started afterwards see a new Windows variable. But the RSI Launcher keeps running in the background even when you close its window, and it is what starts the game. So: right-click the RSI icon in the notification area of the taskbar (bottom right, maybe behind the arrow), **Quit**, then start the launcher again. Restarting only the game is not enough.
6. **Turn it on in the game (from 5.0).** In the game open **Options → Comms, FOIP, VR & Head Tracking**. Set **Game Telemetry** to **Yes**. **Local Services Access** stays on *Local Only*, **Game Telemetry Actions** stays off, the recorder does not need them. Below it is the **Game Telemetry Passphrase**: copy it. **New Passphrase** makes a new one; the recorder then asks for it again the next time it connects.

Instead of the menu you can use the file `user.cfg` in the `LIVE` folder (according to CIG): `server.game.telemetry.enabled = 1` turns it on, `server.game.telemetry.passphrase = …` sets the passphrase. If a passphrase is set there, the recorder takes it by itself.

Running `Set_up_telemetry.bat` a second time does no harm. It reports the environment as "already there" and only updates `grpcio`.

### Part 2: Record every time you play

1. Double-click `Record_balance.bat` **before or while** you play. The window first shows where it writes, for example:
   ```
   Balance recorder → C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\kontostand.jsonl
     (next to the LIVE folder of Star Citizen; change it with Choose_folder.bat)
   Stop with Ctrl+C. Keep this window open while you play.
   Waiting for the game … (Telemetry turned on? See README.md next to this program)
   ```
   If the brackets say "fallback folder", the program did not find Star Citizen or was not allowed to write there.
   At the first start the window asks for the **passphrase** (tutorial part 1, step 6). Paste it (right-click or Ctrl+V) and press Enter. The input stays hidden, so it does not show on a stream. The recorder remembers it on this computer. If the game refuses it later, for example after **New Passphrase**, it asks again.
2. As soon as the game runs, "Connected – waiting for the balance …" appears. In the universe a line follows for every change, for example:
   ```
   19:42:10  1,250,000 aUEC
   19:48:31  1,170,000 aUEC  (-80,000 aUEC)
   ```
3. Keep the window open. If you quit the game or it crashes, the program simply waits for the next start and retries every 10 seconds. To stop it, press Ctrl+C or close the window.

### Part 3: See your balance history

1. Open the **Sessions** tab and click **📁 Load log folder …**. Pick `…\Roberts Space Industries\StarCitizen\LIVE` (or `PTU`).
2. Click **💰 Load balance file …** and pick `kontostand.jsonl`. The recorder window showed its location at start. Chrome and Edge remember the file for your next visit.
3. The card **Last time** now shows the balance at the start and the end of the session and the difference. Expanded, it lists the larger changes with time and ship. Changes under 1,000 aUEC are summed up in one line. In the table, the amount per session is in the column **Balance**.

Everything that moves your balance counts: commodity trading, mission rewards, refuelling, repairs, insurance, fines, ship and component purchases.

### Part 4: Measure a run

1. Load the log folder and the balance file as in part 3.
2. Before the run, click **Measure from now** in the **⏱ Measurement** box. If you missed the start, expand the changes under **Last time** and click **measure from here** at the right one.
3. Do your route: buy, fly, sell.
4. Afterwards load the log folder again (**⟳ Read again** or **📁 Load log folder …**) so the new buys and sales come in. Then click **Stop measuring**.
5. The measurement lists every balance change with the new balance and the delta at the end. Changes that match a buy or sale in the log are labelled, for example "🛒 Buy 24 SCU Taranite · Samson & Son's Salvage Center". Anything left without a label was no commodity trade at a terminal, for example insurance, fuel or a reward.

**How a label is assigned:** a balance change gets a trade from the log if the direction matches (buy = money out), the amount is equal to within 1 aUEC and the two are at most 90 seconds apart. If several match, the closest in time wins. In our measurements the balance change and the log line were 0 to 3 seconds apart.

### Part 5: Take buys and sales into the cargo ledger

This part only needs the Game.log, no recorder.

1. Load the log folder in the **Sessions** tab.
2. Open the **Cargo ledger** (in the cockpit: **Cargo → Ledger**). At the top there is a line with **Turn on**. Click it. From this moment your buys and sales count; older ones stay out.
3. After trading, read the log folder again in the **Sessions** tab.
4. The ledger shows **📒 Recognised in the log** with every buy and sale: commodity, amount, place, containers and price. Click **Take over all** or **Take over** per row. Anything that does not fit you remove with **Drop**.
5. If something is missing, the row says "⚠ Please choose" with the matching field next to it. This can be the commodity, the place, the containers ("3 × 8, 1 × 4", only with "ask for container sizes"; otherwise the ledger estimates them from the amount) or, for trades made straight at the ship, whether the goods went onto a ship or came from one.
   - If it says "💡 Commodity recognised from the price: …", the commodity is preselected. Check it and click **Take over** in that row. **Take over all** and the automatic mode leave such rows alone.
   - With every takeover the ledger remembers which commodity belongs to this id. The next time you buy the same commodity the row says "✓ Commodity remembered from an earlier takeover.", and the **Sessions** tab labels the balance change with the name.
   - **copy remembered commodity ids** at the bottom of the box copies your remembered entries in the format of [`waren_kennnummern.json`](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/waren_kennnummern.json). Pasted right below the line `"kennnummern": {`, the next build knows these commodities for everyone from the start. That is how the table fills up step by step.
6. One rule applies: **bought goods then sit in the station inventory, and sold goods come from there.** If you load goods into a ship, you move them in the ledger yourself, by drag or click.

## Settings and what they do

### In the game and in Windows

| Setting | Effect | Undo |
|---|---|---|
| `GRPC_CLIENT_SERVER_ENABLED=true` (set by `Set_up_telemetry.bat`, valid up to 4.10) | The game opens the data stream on `127.0.0.1:2942`, for your own computer only. Programs on your computer can read it while the game runs. We have not measured whether the stream costs noticeable game performance; we noticed nothing in our test. | See [Turning it off and removing it](#turning-it-off-and-removing-it). |
| **Game Telemetry** = Yes (in the game: Options → Comms, FOIP, VR & Head Tracking; from 5.0) | The game opens the data stream on `127.0.0.1:2942`, for your computer only, and hands out data only with the passphrase. | Set it to No. |
| **Game Telemetry Passphrase** / **New Passphrase** (from 5.0) | The passphrase every program has to send. A new one makes the old one invalid; open connections end. | – |
| `server.game.telemetry.enabled = 1`, `server.game.telemetry.passphrase = …` in `user.cfg` (from 5.0, according to CIG) | The same as the two settings in the menu. The recorder takes a passphrase from there before the remembered one. We have not tried `user.cfg` ourselves. | Delete the lines. |

### Recorder

| Setting | Effect |
|---|---|
| Default location | A folder `SC-Cockpit` next to the LIVE folder, for example `C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\`. The program looks for Star Citizen in the usual places on all drives. If it finds nothing or may not write there, it uses `%LOCALAPPDATA%\SC-Cockpit\`. |
| `Choose_folder.bat` | Opens a folder picker. The choice is remembered (in `%APPDATA%\SC-Cockpit\rekorder.json`) and beats the default. If a file already exists at the old place, it is copied along. |
| Moving the game | The tool remembers the file it wrote last. If the target is elsewhere at the next start (new LIVE folder, other chosen folder), it carries the history into the new file once, sorted by time, and says so in its window. The old file stays. If the chosen folder is gone, it writes next to the LIVE folder it finds and tells you why. In the **Sessions** tab, then use “Other balance file …” and pick the new file; if the loaded file ends long before the newest session, the page points this out. |
| `Record_balance.bat --file D:\path\kontostand.jsonl` | Another location for this one run only, without changing the remembered choice. |
| Passphrase (from 3.0.0) | The window asks for it at the first start and whenever the game refuses it. It is kept in `%APPDATA%\SC-Cockpit\rekorder.json`, in plain text as in the game profile. If one is set in `user.cfg`, that one counts. If the recorder runs minimised from the autostart, it waits until you open its window; it does not send a refused passphrase again. |
| Autostart (from 1.46.0) | At the first start the window asks once whether the recording should start with Windows (minimised) [y/N]. On **y** it puts an entry into the Windows startup folder (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\SC-Kontostand-Rekorder.bat`). It starts `Record_balance.bat` minimised after you sign in; the window then waits for the game. On every start the entry points to the current folder again, also after you moved the recorder. The answer is kept in `rekorder.json`. |
| `Autostart.bat` | Asks again and turns the autostart on or off. Without a question: `Record_balance.bat --autostart on` or `--autostart off`. |
| Positions (from 3.1.0) | At the first start the window asks once whether to capture positions from `/showlocation` for the Nyx I resource map (**k** = finds only with the find key Ctrl+Alt+Shift+F, **a** = all as finds, otherwise off). A background thread reads the clipboard only when Windows reports a change and keeps only text of the form `Coordinates: x:… y:… z:…`. It writes `positionen_nyx1.json` next to `kontostand.jsonl` (time, latitude, longitude, height, `fund` or `weg`, last 24 hours). No telemetry needed. The answer and an own find key (`fund_taste`) are kept in `rekorder.json`. |
| `Capture_positions.bat` | Asks again. Without a question: `Record_balance.bat --positions off`, `key` or `all`. |
| Old file in `%USERPROFILE%\SC-Cockpit\` (up to version 1.35.0) | Copied once to the new place on first start. The old one stays. |

The order is: `--file`, then the chosen folder, then next to LIVE, then `%LOCALAPPDATA%`.

### The file `kontostand.jsonl`

Each line is a JSON object, times in UTC (example values):

```
{"t": "2026-11-30T18:41:55Z", "verbunden": true}
{"t": "2026-11-30T18:42:10Z", "auec": 1250000, "schiff": "DRAK_Cutlass_Black"}
{"t": "2026-11-30T18:48:31Z", "auec": 1170000, "schiff": "DRAK_Cutlass_Black"}
```

- `verbunden` (connected) marks the start of a stream, usually a game start.
- A new line appears when the balance **or** the ship class changes. If you only switch ships, the same number appears with another ship.
- The file grows slowly, by one line per change. You can delete it at any time. The history then starts anew, and older sessions show "No balance recording for this session.".

### The file `zustand.json` (from 1.46.0)

Next to `kontostand.jsonl` the recorder writes `zustand.json` about every 2 seconds: the latest state from the stream for the board of the SC Cockpit. The file is replaced each time; it does not grow.

- It holds only these parts of the stream, as a tree by field number: ship class, flight values (fuel, heading, warning lights), power groups, weapons, decoys, vitals, posture, balance and environment. From 3.0.0 also the header of every snapshot (counter, game time) and the game state (menu, loading screen, in game, pause).
- It does **not** hold the ship's display name, the seat name, the player name, the passphrase or anything else.
- The mapping of the field numbers lives in the cockpit. It comes from a probe on 29 Nov and matches CIG's description for 5.0. If a patch moves a field, the board shows nothing or nonsense there until we adjust it.
- `"verbunden": false` means the game was closed or the stream broke. With `"grund": "passphrase"` the passphrase is missing or the game refuses it. `"grund": "spiel_ohne_passphrase"` means the game runs but its telemetry is not turned on yet. If `t` is older than a few seconds, the recorder is not running.

### In the Sessions tab

| Button | Effect |
|---|---|
| **📁 Load log folder …** | Reads Game.log and the newest logs from `logbackups`, at most 25 files in all. |
| **📌 Remember folder …** | Remembers the folder for good (Chrome and Edge). If Star Citizen is under `C:\Program Files`, Chrome does not allow this; then you load again on every visit. From 1.47.0 the `StarCitizen` folder above works too: logs then come from `LIVE` and the balance file from `SC-Cockpit` by themselves, and both are read again every 15 to 30 seconds when something changed. In the SC Cockpit the **📡 Data sources** box on the overview manages the same connections. |
| **💰 Load balance file …** | Reads `kontostand.jsonl`. Chrome and Edge remember the file. |
| **Measure from now**, **measure from here**, **Stop measuring**, **Discard measurement** | Set start and end of a measurement. The measurement stays saved in the browser until you discard it or start a new one. |

### In the cargo ledger

| Button | Effect |
|---|---|
| **Turn on** / **Turn off** | Starts or ends taking trades over from the log. Counting starts when you turn it on. |
| **take over automatically** | Books everything without an open question right when the log is read. Trades with an open question stay. Default: off. |
| **Take over**, **Take over all** | Books one or all trades that are ready. |
| **Drop** | Removes a trade without booking it. |
| **Undo** (or Ctrl+Z) | Takes back any booking, including automatic ones. |

The ledger remembers what was taken over or dropped. Reading the same log again books nothing twice.

## Updating the recorder

The recorder has its own version, independent of the number of the trade planner. From 2.0.0 on its window shows it at the start. If there is a newer one, the overview of the SC Cockpit tells you, provided the live state or the `StarCitizen` folder is connected there.

1. Download the new package and unzip it, anywhere you like.
2. Double-click `Update.bat` in it. It looks for your installed recorder. If it does not find it, you pick its folder yourself.
3. If the recorder is running, the window asks whether it may close it. Then it replaces the program files and starts it again.
4. You can delete the unzipped folder.

Balance history, remembered folder, Python environment and your answer about the autostart stay. `Update.bat` downloads nothing from the internet.

## If something does not work

| Message or sign | Meaning | Fix |
|---|---|---|
| "The game runs but has no passphrase yet" | The telemetry is not turned on in the game yet. | In the game set **Game Telemetry** to **Yes** (tutorial part 1, step 6). The recorder then connects by itself. |
| "The game refuses the passphrase" | Copied wrongly, or a new one was made in the game. | Copy the passphrase in the game again and paste it into the recorder window. If it runs minimised, open its window from the taskbar. |
| "The game refuses the passphrase from user.cfg" | `user.cfg` holds a different one than the game. | Correct or delete the line `server.game.telemetry.passphrase` in `user.cfg`. |
| "Too many tries with a wrong passphrase" | After several wrong tries the game blocks for a moment. | Wait, the recorder tries again after 10 seconds. |
| The recorder keeps showing "Waiting for the game …" although the game runs | The data stream is not on. | Check **Game Telemetry** in the game (from 5.0). Up to 4.10: quit the launcher from the notification area icon and start it again (tutorial part 1, step 5), and check that the variable is set: in PowerShell `[Environment]::GetEnvironmentVariable('GRPC_CLIENT_SERVER_ENABLED','User')` must show `true`. |
| "Balance not found (for 60 s)" | Normal in the menu or a loading screen. In the universe it means: a patch moved the field. | Wait in the menu. If it stays in the universe, the program deliberately writes nothing. Then the field number in the program has to be updated. |
| "The recorder is not set up yet" | The program runs without the environment set up: Python or the package `grpcio` is missing. | If the window names Python, install Python first (part 1, step 1). Then run `Set_up_telemetry.bat`. |
| "Python is missing" during setup | Neither `py` nor `python` was found. | Install Python (part 1, step 1), then run `Set_up_telemetry.bat` again. We have not walked through this path ourselves. |
| "This Python is too old" during setup | The Python found is older than 3.10. | Install a newer Python, the old one can stay. Then run `Set_up_telemetry.bat` again. |
| "Setup stopped" | A step failed. The message above it gives the reason. | Usually there is no internet for `grpcio`. |
| Balance change without a label | No matching buy or sale in the loaded log. | Load the log folder again after the run. Insurance, fuel and rewards always stay unlabelled. |
| "No balance recording for this session." | The recorder did not run in this session, or the loaded file is another one. | Let the recorder run next time and load the right file. |

## Privacy

- The data stream only goes over `127.0.0.1`, that is, within your computer.
- The recorder only writes **time, balance and ship class** to `kontostand.jsonl`, and only the parts listed above to `zustand.json`. It does not write the player name and IDs that the stream also contains. It sends nothing to the internet. Only during setup does `pip` download the `grpcio` package.
- The recorder never shows the **passphrase** and writes it to no data file. It only keeps it in `%APPDATA%\SC-Cockpit\rekorder.json` on your computer. Do not pass this file on. Anyone with the passphrase can read the telemetry on your computer; **New Passphrase** in the game makes it invalid.
- The web page reads Game.log and `kontostand.jsonl` only in your browser. Data is stored in the browser (ledger, measurement, session cache), not on a server.
- If you share screenshots or files, keep in mind: the Game.log contains player name, account and server addresses.

## Turning it off and removing it

We have not walked through these steps ourselves. They undo exactly what the setup did.

1. **Telemetry off:** from 5.0 set **Game Telemetry** to **No** in the game. Up to 4.10 in PowerShell
   ```
   reg delete "HKCU\Environment" /v GRPC_CLIENT_SERVER_ENABLED /f
   ```
   Then quit the launcher from the notification area icon again and restart it. We have not checked whether setting the variable to `false` is enough.
2. **Remove the Python environment:** delete the folder `%USERPROFILE%\.venvs\sc-telemetrie`.
3. **Autostart off:** run `Autostart.bat` and answer **n**, or delete `SC-Kontostand-Rekorder.bat` from the startup folder (Windows key + R, `shell:startup`).
4. **Remove the remembered location, passphrase, autostart and positions answers:** delete `%APPDATA%\SC-Cockpit\rekorder.json`.
5. **Remove the recording:** delete `kontostand.jsonl`, `zustand.json` and `positionen_nyx1.json` (location as above).
6. **In the browser:** in the cargo ledger, **Turn off**. Discard a measurement with **Discard measurement**.

## Limits and outlook

- **The balance does not say why.** We only know why money came or went for commodity trades at a terminal, because those are in the log.
- **Field numbers can change.** CIG reserves the right to change or retire fields. After a patch the balance may sit elsewhere. The recorder reports that instead of writing wrong numbers.
- **Trading straight at the ship:** buy and sale lines carry a flag `autoLoading`. That `1` means "straight into or out of the ship" rests on a single sale so far. That is why the ledger always asks for such trades.
- **Commodity ids:** we do not know whether CIG changes the ids with a patch. The table therefore gives a date and game version for every entry. After a major patch we should spot-check it.
- **Containers on sale:** the container list in the sale line is not the amount sold. We do not use it. Sales book out large containers first in the ledger.
- **Combined charges:** repair, ammunition, quantum and hydrogen fuel came as one single charge in our test. We assume it is a sum; it is not confirmed.
- **From 5.0** the stream carries the location, the tracked contract and CrimeStat, according to CIG. We want to use them in later versions, for example to record where your ship is parked by itself. Shard name and universe time come only while the telemetry debug display is on in the game.
- Tested on Windows 11 with an installation under `C:\Program Files`.

## More

- [Quick guide “Telemetry & cargo ledger”](https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html?lang=en) on the guides site, with a diagram and the key steps
- [Trade Planner manual](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/MANUAL.md) with the tutorials on the cargo ledger and reputation
- [README of the tools](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/werkzeuge/README.md) (short version, also in the package)
- [Star Citizen SDK: Telemetry](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/telemetry/), CIG's official description (from 5.0)
- [GameGlass: Star Citizen data](https://gameglass.gg/games/star-citizen/data), the earlier documentation of the data stream
- [Source code of the recorder](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/werkzeuge/kontostand_aufzeichnen.py)
