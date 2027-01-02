# Changelog

All notable changes to this project. Format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), versions follow [SemVer](https://semver.org/). German version: [CHANGELOG.md](CHANGELOG.md).

## [1.96.0] – 2027-01-02

### Changed
- **Book cargo in: the count starts at 0 instead of 1.** So **+5** gives exactly 5 and **+10** exactly 10. "Count at least 1." only shows when you try to book in with 0.

### Added
- **Book cargo in: subtract with the Alt key.** While you hold **Alt**, the buttons read **−1**, **−5**, **−10** and **−50** and subtract from the field, never below 0. A note under the buttons says so.

## [1.95.0] – 2027-01-02

### Added
- **Cargo ledger: empty the cargo of a ship or place with one button.** On the selected ship, **🗑 Empty the hold …**, on the selected place **🗑 Empty the storage …** books out all cargo there; a dialog first names amount, posts and commodities. The bin **🗑** on the right of a commodity books out only that commodity, without asking. Both can be undone while the page stays open (↶ Undo or Ctrl+Z) and appear in the journal. Meant for quick tidying when the log missed a sale or a change of ship. Ship, place, notes and inventory stay.
- **Book cargo in: raise the count by click.** Beside the **Count** field there are the buttons **+1**, **+5**, **+10** and **+50**. Each click raises the number in the field by that step; value and warnings in the dialog follow at once. Typing still works.

## [1.94.0] – 2026-12-30

### Added
- **Shop prices for the stock value straight from UEX.** The build now fetches the purchase prices of items directly from UEX (`items_prices_all`) instead of the copy in the Star Citizen Wiki API; the cheapest offer per item still counts. The Wiki API now only tells which class name belongs to which UEX entry; if it does not answer, that comes from its archive [scunpacked-data](https://github.com/StarCitizenWiki/scunpacked-data). If UEX does not answer, the offers from the Wiki API apply as before; if neither works, the saved state. As of 30 Dec: 2,755 items with a price; 3 prices are now lower (newer reports), 35 items without a current report at UEX lose their price, 16 gain one. The build log names the source.

## [1.93.2] – 2026-12-30

### Fixed
- **Screenshot alignment on the “Reputation” tab recognises translated faction names.** With a German translation the mobiGlas shows “VEREINTEN RESSOURCENARBEITER” instead of “United Resource Workers”; such images stayed “not recognised”. The alignment now also compares with the name from the language file you picked under “Show mission texts” or that sits in the loaded log folder. The text keys of the names are new in `ruf_tabelle.json` (`okeys`, built by `ruf_bauen.py`). Without a language file the “not recognised” row points to this. Pick a previously chosen language file once more.

## [1.93.1] – 2026-12-29

### Fixed
- **Inventory entries with game class names find their catalogue entry.** An entry like “Carryable 1H SQ Pyro Serverblade 7” now shows as “DCHS-07 Engineering Maintenance Comp-Board” under Other, as do entries whose class from the Game.log carries an appended entity number (`…_Serverblade_7_981730389886`). The page matches such entries once on load; own names without a catalogue entry stay as they are.

## [1.93.0] – 2026-12-29

### New
- **The inventory shows what a part is.** Ship components and weapons now show type, size, class and grade, for example “Bolide – Power Plant · S2 · Military · grade B”, “GVSR Repeater – Laser Repeater · S2” or for personal weapons “Sniper Rifle · Energy (Laser)”. The details come from the item descriptions in the game data (new catalogue part `merkmale`, built by `katalog_bauen.py`); a detail the game does not give is left out. The grade is a letter as in the game instead of the raw number. The inventory search finds these details too (e.g. “Military”).

## [1.92.0] – 2026-12-28

### Added
- **Stream Deck key FUND to download.** The recorder package now has a `StreamDeck` folder: an importable profile "SC Nyx I – FUND" each for Stream Deck MK.2, XL, +, + XL, Mini, Neo, Mobile and the virtual Stream Deck, the icon and a guide (DE/EN) for importing or building the key by hand. The key sends the find key and `/showlocation`; the recorder (3.1.1 and later) saves the position as a find. Built by `werkzeuge/streamdeck_fund.py`.

## [1.91.1] – 2026-12-28

### Fixed
- **Recorder 3.1.1: the find key did not arrive in the game.** Ctrl+Alt+Shift+F (e.g. as the first step of a Stream Deck key before /showlocation) was registered with `RegisterHotKey`. While Star Citizen was in front, Windows did not fire it, and every position became a waypoint. The recorder now notices the combination through a keyboard hook that only looks for it. The game no longer gets the combination's F, which opened the radial menu instead of the chat; every other key passes on unchanged. Update with `Aktualisieren.bat`.

## [1.91.0] – 2026-12-28

### Added
- **Server events for the SC Cockpit's automatic backup.** The **Sessions** tab now also finds in the Game.log when you leave a server (back to the main menu) and when you close the game, next to the join. Nothing visible changes here; the SC Cockpit uses the events to load the latest backup when you join and to back up when a session ends.

## [1.90.1] – 2026-12-28

### Changed
- **Six more shard names under 5.0** from Robert's login screenshots (23–28 Dec), the table now knows 62 shards. `pub_apse2a_13459838_020` is `organized_geocentric` (seen so three times, once otherwise).

## [1.90.0] – 2026-12-24

### Added
- **Recorder 3.1.0: positions for the Nyx I resource map.** Optional, the recorder asks once. It reads the `/showlocation` text from the clipboard (nothing else), converts it to latitude, longitude and height above Nyx I and writes `positionen_nyx1.json` next to `kontostand.jsonl`. The resource map shows the positions live. With the find key (Ctrl+Alt+Shift+F at most 10 s before `/showlocation`) a position becomes a find, otherwise a waypoint, so `/showlocation` for other tools does not count as a find. No telemetry needed. New in the package: `positionen.py`, `Capture_positions.bat` (German `Positionen_erfassen.bat`). The conversion comes from our own measurements (less than 0.05° from VerseGuide); whether it holds across patches is open.

## [1.89.1] – 2026-12-23

### Changed
- **Shard names for 5.0.** The **Sessions** tab now also shows the name the game displays when joining for shards of the new build (5.0), such as “gracious_transport”. These are 6 shards from screenshots taken from 19 to 23 December, plus 2 shards from the old build (15 and 16 December). One shard (`pub_apse2a_13459838_020`) showed two different names within two hours on 21 December. It stays without a name until the cause is clear.

## [1.89.0] – 2026-12-21

### Added
- **All 36 bases with a freight elevator on Nyx I from the start.** Their names are fixed in the game data (`nyx1.socpak`), with the same raw name as in the Game.log. The cargo ledger now knows them without a visit, with the planet Nyx I and the note “from the game data”. They include 8 Covalex logistics sites and 3 hostile places (Bloodthirst Storage, Shortspear Depot, Moraine Depot of Strength-IX). The largest container per elevator is not in the data; 32 SCU applies for now. The new build script `werkzeuge/spieldaten/orte_bauen.py` writes `orte_spiel.json` and covers future Starchitect planets without code changes. Bases added by a later patch are still learned from the Game.log.

## [1.88.0] – 2026-12-21

### Added
- **Places on Nyx I from the Game.log.** Nyx I builds its bases while you play (“Starchitect”) and gives them names such as “Shubin Center FTK-723”. No data source knows them in advance. When you open a freight elevator there, the game writes the name into the log. The **Sessions** tab then adds the place to the **cargo ledger**, with the planet from the log (e.g. Nyx I), shows a note and adds a journal line. The place then appears in every place list like a station, marked “from the Game.log”, and travels with the storage file and the phone sync. Storing, cargo and inventory at this place are assigned to it. Future planets are built the same way; they reach the ledger by the same route.

## [1.87.3] – 2026-12-20

### Fixed
- **Empty SCU boxes in the inventory.** The boxes of 1 to 8 SCU were missing from the catalogue and could not be added. They are now under **Other › Container**: “Stor*All 1/2/4/8 SCU Self-Storage Container” and the pirate “Salvaged Skull 1/2/4/8 SCU Container”.

## [1.87.2] – 2026-12-20

### Changed
- **Sessions: measurement from the cockpit too.** The SC Cockpit's overview can now start and stop the measurement. The “⏱ Measurement” box under Sessions shows the same state at once, in another tab as well.

## [1.87.1] – 2026-12-19

### Fixed
- **Reputation: bars when the mobiGlas sits slightly apart.** When the bar began a few pixels further right than usual, it was read as empty (0 %) although it was filled, for example for Adagio (≈ 80 %), Eckhart Security and Northrock. It is found now.
- **Reputation: tiles higher than usual.** When the ladder heading sits closer under the title (Red Wind), the tiles are higher and the screenshot was rejected (“no highlighted rank tile”). Now the alignment also looks further up and down in that case and points out the difference.

## [1.87.0] – 2026-12-19

### Added
- **Reputation: the guilds of Star Citizen 5.0.** Mercenary Guild, Interstellar Transport Guild, United Resource Workers and Academy of Science now have a card with their “Standing” ladder: six ranks from Applicant to Head Contractor (650, 1,550, 2,600, 3,750, 5,050 XP), without Elite. Their contracts count (Mercenary Guild 109, United Resource Workers 113, Interstellar Transport Guild 76, Academy of Science 6), and the screenshot alignment recognises them. The Mercenary Guild is confirmed by a mobiGlas screenshot; according to the game data the other three pay into the same ladder, but they have not been seen in the mobiGlas yet.

## [1.86.1] – 2026-12-19

### Fixed
- **Reputation: screenshot of the wrong ladder.** For organisations with two ladders (such as Foxwell: “Standing” and “Security”), “Read screenshot …” in the alignment now reads the heading above the tiles. If the image shows the other ladder, it fills in nothing and says where it belongs. Until now the Security screenshot in the “Standing” form gave a far too low rank (Sr. Contractor instead of Head Contractor). If the heading cannot be read, it points that out.

## [1.86.0] – 2026-12-19

### Added
- **Reputation: Security ladder for Foxwell Enforcement.** In the mobiGlas, Foxwell shows a second ladder “Security” below “Standing” (ranks as for Eckhart, from Applicant to Elite Security Contractor). The card now shows it as a section of its own, also without logs. No contract of the game data pays into it, so the logs count nothing there; an alignment gives its standing, by hand or from a screenshot (“SECURITY” above the tiles is recognised).

## [1.85.0] – 2026-12-19

### Changed
- **Game data of Star Citizen 5.0.** The game version is now 5.0.0 (build 5.0.205.33738).
  - **Inventory and cargo ledger:** the item catalog knows 8,828 items, up from 8,400.
  - **Reputation:** contracts, ladders and ranks come from 5.0, now 899 contracts with reputation instead of 771. The **Courier** ladder is new; Ling Family Hauling's contract “Ling Shipment Delivery” pays into it.
  - **Hydrogen Fuel:** since 5.0 the game lists the resource under a new key (`HydrogenFuel` instead of `PlasmaFuel`). Existing inventory entries move over by themselves on loading.
  - **Cargo:** the correction for the Starlifter A2 and the MULE still applies; their cargo grids are unchanged in 5.0.
  - **Crafting quality:** base values from 5.0. The shield strength of 62 shields and the aim-assist range of 11 radars have changed.

## [1.84.0] – 2026-12-19

### Changed
- **Balance recorder 3.0.0 for Star Citizen 5.0 (required update).** Since 5.0 the telemetry only hands out data with a passphrase, so recorder 2.0.0 gets nothing any more. The new one asks for the passphrase once at its first start (hidden input) and remembers it on your computer. It takes a passphrase from `user.cfg` by itself. If the game refuses it, for example after **New Passphrase**, it asks again; it does not send a refused one again.
- **Clear messages instead of "Waiting for the game":** the recorder says when the telemetry is not turned on in the game yet, when the passphrase is wrong, or when the game blocks for a moment after wrong tries. `zustand.json` holds the reason, so the SC Cockpit can show it. It also records the game state (menu, loading screen, in game) and the counter per snapshot.
- **Setup and guides** name the new step in the game: **Options → Comms, FOIP, VR & Head Tracking → Game Telemetry** to **Yes**, copy the passphrase. TELEMETRY.md links CIG's official description of the telemetry; our field numbers match it.

## [1.83.0] – 2026-12-16

### Changed
- **Inventory: filters as fine as the selection for taking over.** Instead of eight groups you filter by the same kinds as in the watch selection, for example personal weapons, armour or ship components. A chosen kind shows its sub-kinds (cooler, shield, helmet …), and there is “Wikelo”. Several filters apply at once. Only what is in the stock is offered.

### Fixed
- **Jumping to an item** resets the filters, so it does not stay hidden.
- **Phone:** the line with the stock value wraps and no longer widens the page.

## [1.82.0] – 2026-12-16

### Added
- **Inventory: crafted ship parts with their values.** The game only shows green final values at a finished part. Click “🛠 Crafted” at the part and type them in; the inventory works out the material quality per slot. This takes a single piece off a stack. You can also enter the quality yourself.
- **Not in storage, but not gone:** when the log shows you taking a crafted piece out, it stays in the inventory as “fitted or carried”. If different pieces lie there, the page asks which one it was, and when storing, which one comes back.
- **Fitted in:** assign a piece to a ship in the component planner, and the inventory shows the ship and slot.

### Fixed
- **Names used more than once:** if you type a part that also exists built into other ships (for example Revenant Gatling), the inventory now picks the normal part.

## [1.81.0] – 2026-12-16

### Added
- **Balance recorder 2.0.0 with its own version.** The recorder shows its number at the start and writes it into `zustand.json`. That lets the SC Cockpit point out a new version.
- **Updating the recorder.** Unzip the new package and start `Update.bat`: it finds the installed recorder, asks before closing it and replaces only the program files. Balance history, settings and autostart stay.

## [1.80.2] – 2026-12-16

### Fixed
- **Balance recorder without Python.** If Python is missing or older than 3.10, all start files now say what to do. Until now recording only showed a Windows message that was hard to understand.
- **Setup checks the Python version.** A Python that is too old is named. The setup creates a broken or outdated environment of the recorder anew.

## [1.80.1] – 2026-12-15

### Changed
- **Starts in your browser's language.** On the first visit the page now appears in the language of your browser: German for a German browser, otherwise English. A choice with **DE | EN** still applies and stays saved.

## [1.80.0] – 2026-12-15

### Added
- **“What's new?” in English.** In the English view the changelog now reads in English, all versions back to 1.0.0. The link at the bottom leads to the English file on GitHub.

## [1.79.0] – 2026-12-15

### Added
- **Streamer mode.** The button **🎥 Streamer mode** in **Sessions** and **Game.log** hides the server address, the shard, player names and IDs. In the Game.log this also applies to the search and to “Copy line”. Region, place and ship stay visible. The choice is remembered.

## [1.78.0] – 2026-12-15

### Added
- **Balance recorder in English.** In the English view the button now loads a package of its own, `SC_Balance_Recorder.zip`: English start files (`Set_up_telemetry.bat`, `Record_balance.bat` …), English messages in the window and an English manual. It writes to the same files as the German package. If you are already recording, you don't have to change anything.

### Changed
- The English manual `TELEMETRY.md` names the English file names and messages.

## [1.77.1] – 2026-12-15

### Changed
- **Reputation in English:** the guild “Local / personal boards”, the source line and some hints on buttons were still German in the English view.

### Fixed
- **Reputation: guilds count correctly.** An organisation already counted as aligned if you had only opened its card.
- **Reputation: “Missions by rank” without duplicates.** 20 old or translated titles, such as „Mining und MOLE“, stood next to the current English one. The planner still recognises them in your logs.

## [1.77.0] – 2026-12-15

### Added
- **Mission texts in English, without a file of your own.** In the **Reputation** tab the descriptions of all missions in the table are now available in the English original. Switch on **Show mission texts** and click a title. An installed translation is no longer needed for this.

### Changed
- The German page still shows the texts of your translation if you have chosen the language file. If it or a single text is missing, you see the English original.

## [1.76.0] – 2026-12-15

### Added
- **Fleet: six more Teach's Specials** can be chosen as a ship: Aegis Reclaimer, C.O. Nomad, Drake Golem, Drake Vulture, MISC Fortune and MISC Starfarer. The cargo hold is that of the base ship.

## [1.75.0] – 2026-12-15

### Added
- **Fleet: Argo MOLE Teach's Special** can be chosen as a ship, with 32 SCU like the MOLE. UEX does not list it as a ship of its own, which is why it was missing.

### Fixed
- **Sessions:** if a MOLE Teach's Special is lost, the message now finds its cargo in the ledger.
- **Manual:** VariPuck S3 are too big even for an 8 SCU container and are entered by hand. Until now VariPucks were the example there for the detour through the container.

## [1.74.0] – 2026-12-15

### Added
- **Catalogue: ore containers, fuel tanks, refuelling nozzles and missile racks for ground vehicles** (49 entries).
  - **Ore containers** (9), for example for Prospector, MOLE, Golem and ROC.
  - **Fuel tanks** (26) for refuelling other ships, for example CR-60, Gargant and GSX-HP, including the pre-filled ones.
  - **Refuelling nozzles** (8), for example RN-7s, Marlin and Lindstrom.
  - **Missile racks** (6) for Ballista, Cyclone and Nova.
- Tanks that are only called “Fuel Tank” in the game are left out.

## [1.73.0] – 2026-12-15

### Added
- **Catalogue: jump drives and life support** (12 entries, “Ship components”). Jump drives: Explorer, Excelsior, Exodus, Exfiltrate and the 890 Jump Module. Life support: ComfortAir (Lite, normal, Plus, Max) and Safehab.

## [1.72.0] – 2026-12-15

### Added
- **Catalogue: Flight Blades, bombs and ship modules** (163 entries). You can pick them by hand, and the log matching knows their names.
  - **Flight Blades** (113): PHB, TSB and standard per ship, under “Ship components”.
  - **Bombs** (3: Thunderball, Stormburst, Colossus) and **bomb racks** (11), under “Ship weapons & missiles”.
  - **Ship modules** (36), for example for Retaliator, Apollo, Aurora Mk II and Hornet (Stor*All), plus the body kits of the Shiv.
- Flight Blades without a name of their own (only “Flight Blade” in the game) are left out: you cannot tell from that which ship they belong to.
- The modules of the Galaxy are already in the game data and therefore included.

## [1.71.0] – 2026-12-15

### Added
- **Catalogue: weapon mounts and swappable turrets** (93 entries, “Ship weapons & missiles”, sub-kind “Weapon mount / turret”), for example VariPuck S1 to S7, fixed mounts, PC2 dual mounts and the nose and ball turrets of the Hornet. The game lists them as turrets, which is why they were missing. You can now pick them by hand, and the log matching recognises purchases in a shop. The game does not log their names when you store them through the freight elevator; the detour through a container is described in the manual.
- Turrets without a name of their own (“Remote Turret”, “Manned Turret”) are left out: they are a fixed part of the ship.
- The suggestions while typing count every name only once; before, many entries of the same name could push others out.
- The mounts of sizes 8 and 9 are called “VariPuck S6” in the game itself; the catalogue keeps that.

## [1.70.0] – 2026-12-15

### Added
- **“Game.log” tab**: shows the content of the game logs, the current Game.log and all backups from `logbackups`. It uses the folder you chose under “Sessions”.
- Search, the filter “Errors only” and filters by category with the number of lines. A click shows the line in full length, **Show in context** the lines before and after it.
- **Follow live** fetches new lines every 3 seconds (with a remembered folder, Chrome and Edge).
- The logs stay on your computer; the page sends nothing.

## [1.69.0] – 2026-12-13

### Added
- **Catalogue: barrels of ship weapons** (73 entries, “Ship weapons & missiles”, sub-kind “Barrel”). The game gives them no name; here they are named after the weapon they belong to according to the class name, for example “SW16BR3 “Shredder” Repeater Barrel”.
- **Catalogue: decoration for ship and hangar** (90 entries, “Collectibles & decoration”), for example ship models, bobbleheads, plants and the coin “One Empire 200th Anniversary Coin”.
- “Important only” keeps both; you can deselect them in your own choice.

## [1.68.0] – 2026-12-13

### Added
- **Catalogue: GEO Resource Pod and Stor*All 1/8 SCU Storage Box.** Both are under “Other”, sub-kind “Container”, so you can exclude them in the choice of what is watched. “Important only” keeps them.

## [1.67.0] – 2026-12-13

### Added
- **Catalogue: MedGel canister, glasses and energy weapons without a name in the game** (34 entries). So you can now exclude these too in the choice of what is watched; until now they counted as unknown and were always taken over. The MedGel canister belongs to “Medicine & survival”, the glasses, goggles and the monocle to “Clothing”, the weapons and their magazines to personal weapons and magazines. “Important only” leaves out the MedGel canister and the magazines.
- For some weapons the game (4.10.3) has no name. “Verdict LMG” is derived from the named variant “Verdict "Derivation" LMG”; the energy pistol by Kastak and the energy rifle by ASAD carry a description with the addition “unnamed” until the game names them.

## [1.66.0] – 2026-12-13

### Added
- **Catalogue: access cards, comp-boards, data drives and scrip** (43 entries from the game data, for example PYAM Security Keycard, DCHS-07 Engineering Maintenance Comp-Board, ASD Secure Drive, Council Scrip, MG Scrip). They appear in the inventory with their game name instead of the raw name from the log and can be switched on and off one by one under “Other”. “Important only” keeps them. If you have switched off “Other” in your own choice, they are no longer offered to you (except Wikelo items, if these are always watched).

## [1.65.3] – 2026-12-13

### Fixed
- **Inventory: the choice of what is watched now also works reliably when items are taken over automatically.** If an event arrived from the log before the item catalogue was loaded (for example while the inventory had not been opened yet), the page took over everything, even excluded things such as magazines. Now it loads the catalogue first. If that fails, nothing is taken over automatically (except with “Everything”), and the inventory says so.
- **Fuses are now in the catalogue** (Tools & gadgets, sub-kind “Fuse”) and can be excluded; “Important only” leaves them out. Until now the catalogue did not know them, and unknown items count as watched.

### Changed
- **Ace Interceptor Helmet is now among the harvestables & finds** (sub-kind “Trophy”) like the artifact fragments, no longer among the armour: it is something you trade with Wikelo. Existing entries show the new place by themselves.

## [1.65.2] – 2026-12-13

### Changed
- **Shard names: 17 more shards recognised**, for example `euw1b_450` capable_ions, `ape1a_100` delightful_force_field, `use1b_320` magical_wavelength. They come from login screenshots taken from 3 to 13 Dec 2026. The table now knows 48 shards for build 13165946. No pair contradicts another; `euw1b_500` (admiring_rendezvous) and `euw1b_520` (elated_comet) still had the same name after six and seven days.

## [1.65.1] – 2026-12-10

### Fixed
- **Sessions: commodity names in English.** The labels of purchases and sales in the measurement still showed German names of our own for eleven commodities (for example „Taranit“, „Ranta-Dung“, „Quantentreibstoff“). Now they have the game's English name in both languages (Taranite, Ranta Dung, Quantum Fuel, Organics …), as in the rest of the planner since 1.65.0.

## [1.65.0] – 2026-12-10

### Changed
- **Proper names always in the English original.** Ranks, rank ladders and items are now in English in the German view too, as in the game and on star-head/UEX – no more mix of German and English names. Reputation: the rank names come from the English game data (for example “Jr. Contractor” instead of „Auftragnehmer Junior“, “Standing” instead of „Ansehen“); the reputation table has been rebuilt, nothing changed in thresholds and missions. Inventory: the English name is shown; if you type the German one, you still find the item. “Align from screenshots …” also recognises the ladder by the German heading („ANSEHEN“).

## [1.64.0] – 2026-12-10

### Added
- **Inventory: search, sort, filter – also in a single storage.** A click on the column headings Item (or Place), Quality and Count sorts the list, a second click reverses the order (▲/▼); the page remembers the choice. Entries without a quality are always at the end when you sort by quality. New is the filter **“Quality from …”** (steps follow the quality bands of the catalogue); it only appears where entries have a quality. The view of a place or ship now has the same tools as the full list: search by name, quality and note, group filter with the number per group, and the quality filter (from two entries on, or while a filter is active). Search and filters apply to both views together.

## [1.63.0] – 2026-12-07

### Added
- **Inventory: zero point for matching with the log.** Instead of ticking off every line of the last 24 hours at the first matching, you set a point in time (default: now) in the box “Recognised in the log” with “⏱ Set zero point …”. The inventory no longer offers older events; they are neither taken over nor marked as done. The line names the zero point and how many events are skipped; “Move …” changes it, “Take back zero point” removes it, even after reloading, and the skipped events appear again. If matching is off, there is the button “Turn on from now (skip older)” next to “Turn on”. Cargo is not affected; its matching starts when you turn it on anyway.

## [1.62.0] – 2026-12-07

### Added
- **Cargo ledger: “delete all”.** New button in the bar at the top. In cargo mode it is called “Cargo: delete all …” and deletes all cargo at stations and on ships; in inventory mode it is called “Inventory: delete all …” and empties the whole inventory. First a dialog asks and says how many entries at how many places will go and what stays (ships, notes, home base, favourites, for the inventory also the choice of what is watched). “Cancel” has the focus. You can undo it as long as the page stays open. If there is nothing to delete, the button is locked.

## [1.61.0] – 2026-12-07

### Added
- **Inventory: what should be watched?** In the box “Recognised in the log” you choose which items from the Game.log go into the inventory. Presets “Everything”, “Important only” (like the previous switch) or your own choice from 19 kinds and their sub-kinds (for example only ship components, without magazines). In addition “Always watch Wikelo items”: whatever occurs in a Wikelo recipe is offered even if its kind is off. The box hides what is not watched and counts it; a purchase with watched and unwatched items only takes over the watched part. Taking out of storage is offered as long as the item is in the inventory there, so that the stock is right. Every change can be undone.
- **Catalogue with kind, sub-kind and Wikelo mark.** `katalog_bauen.py` assigns every entry to a kind (new module `werkzeuge/spieldaten/arten.py`) and marks the ingredients of the Wikelo recipes from the clone of the Wikelo planner; `--nur-arten` re-sorts an existing catalogue without game data.

### Removed
- Switch “Important only (without ammunition, food, medicine)”: merged into the preset “Important only”. If you had it on, you get this preset, if you had it off, “Everything”. Difference: bottles, spices, rations and cups from the group “Other” now count as food & drink and are off with “Important only”; the Vent Slug belongs to the harvestables & finds and is on.

## [1.60.0] – 2026-12-06

### Added
- **Cargo ledger: cargo hold corrected from the game data.** Where the game data (cargo grid of the standard loadout in `Game2.dcb`) and FleetYards.net name the same cargo hold and UEX differs, the ledger calculates with the game's value; the ship list and the line below the fill level show the UEX value as a hint. This currently concerns Crusader A2 Hercules Starlifter (216 instead of 234 SCU) and Drake MULE (1 instead of 2 SCU). Same table `laderaum_spiel.json` as in ship purchase planner 1.17.0; it only applies to patch 4.10.3.

## [1.59.2] – 2026-12-06

### Changed
- The fan notice now uses the wording CIG requires for fan works (Fankit Agreement, section 2.7: “This site is not endorsed by or affiliated with …”) instead of a sentence of our own; it names the rights holders Cloud Imperium Rights LLC and Ltd.

## [1.59.1] – 2026-12-06

### Changed
- **Sources brought up to date:** new file `QUELLEN.md` with all third-party sources and terms; the README now also names the wiki API (storage value), game data, community translation, sc-market.space, tesseract.js, qrcode-generator and Google Fonts. The page footer names star-head, UEX, the wiki API and the game data and links to the list.
- Fan notice in the wording of the RSI terms of service (“Unofficial fan site … game content © CIG”).

### Fixed
- The tooltip on the storage value named “UEX” as the source of prices; the prices come as UEX offers through the Star Citizen Wiki API.

## [1.59.0] – 2026-12-06

### New
- **Reputation tab: “Fastest way to …” (V2 from the concept Reputation v2).** The opened card of an aligned organisation names up to three unlocked missions with the most reputation on its ladder and roughly how many completions you need for the next rank (“≈ 5×”). It calculates with the lowest value of the range (values differ per system) and the factor of the card; shared missions count in full here. Missions from the loaded logs say “flown n× already”, losses with other organisations carry the known ⚠ warning. Missions without a minimum rank in the game data are marked with ✱; among them are event missions that only run for a while (for example XenoThreat with the Headhunters). Without an alignment there is a hint, at the highest rank nothing.

### Known
- The tool does not know how long a mission takes; “fast” here means: few completions.
- Whether a mission is currently offered in the game is not in the data. Checked with copies of Robert's last 25 logs and test alignments in the browser (DE, EN, phone width), not in the game.

## [1.58.0] – 2026-12-05

### Changed
- **Reputation tab: an organisation's second rank ladder now has a bar of its own with its own alignment.** Robert's test in the game on 5 Dec 2026 shows: the mobiGlas shows this ladder further down on the organisation's reputation page, under the heading “Standing”. A Covalex mission with 100 XP on this ladder only moved this bar, by about 108 XP (measured from the screenshot). So the hint from 1.57.0 “cannot be aligned in the mobiGlas” was wrong. The card now shows the second ladder as a section of its own with rank strip, bar, “⇄ Align “Standing” …” and its own screenshot alignment. The section appears as soon as there is an alignment or a completed mission on this ladder. That matches the game: for Eckhart and Red Wind without such reputation the mobiGlas shows no second section.
- **“Align from screenshots …” recognises the ladder by the heading above the tiles**, for example „FRACHTTRANSPORT“ or „ANSEHEN“. If it cannot be read, the row has a choice “Ladder”, and the row is not taken over by itself. With Robert's six screenshots of 5 Dec 2026 all six were assigned correctly.
- **Ladder names as in the game:** Standing, Hauling, Bounty Hunting, Security. The names come from the game's language file. The card names the upper ladder if there is a second one. “Missions by rank” compares ranks of the second ladder with its own alignment (“✓ unlocked”), without an alignment with the logs, as before.
- **Northrock Service Group: the upper ladder is now Bounty Hunting** (Applicant to Master Tracker), as in the mobiGlas. “Standing” is the second ladder. Previous Northrock alignments were read against “Standing” and therefore move there once; the status line says so.
- “To the phone …” transfers aligned second ladders as a card of their own (“Covalex · Standing”).

### Known
- For older missions the logs give more reputation than the mobiGlas shows: for Covalex Standing about 250 instead of 208 XP, for Northrock Bounty Hunting 16,000 instead of about 12,100 XP. Possible causes are different amounts in older patches or decay; neither has been checked. An alignment replaces the sum from the logs.
- The English name “Standing” was read from the language file, not seen in the game.
- “Ship combat” (Headhunters) and “Bounty Hunters Guild” are names of our own: there is no key for the guild, and the German name of the space combat ladder is also „Ansehen“, so it could not be told apart from the upper ladder of the Headhunters.

## [1.57.0] – 2026-12-05

### Changed
- **Reputation tab: reputation counts separately per rank ladder.** According to the game data many missions pay into another ladder than the one the mobiGlas shows for the organisation, for example 226 Covalex missions into the contractor ladder. An organisation's bar now only counts reputation on its own ladder. Reputation on another ladder is a line of its own on the card, for example “Also on the ladder “Contractor”: ≈ 250 XP from 1 mission in the loaded logs – cannot be aligned in the mobiGlas, not in the bar”. In Robert's logs since May this concerns 3 completed missions (2 × Northrock, 1 × Covalex), counted by the contract ID.
- **Rank ladders from the game data.** The thresholds of all 23 organisations match the game data; this was checked against `Data.p4k` 4.10.3. The values from sc-market.space are no longer needed for the ladders. Rank names and the exceptions from Robert's mobiGlas screenshots stay, among them Shubin without the Elite rank.
- **“Missions by rank” separated by ladder.** If a minimum rank is checked on another ladder, the name of the ladder is at the group, for example “Rookie (50) · ladder Hauling” for Ling or “Jr. Contractor (800) · ladder Contractor” for Eckhart. The group then takes the rank name from this ladder. Such a rank only counts as reached if the loaded logs alone already show that much reputation on this ladder; otherwise there is no status. If a title only pays into another ladder, its name is after the amount.
- **Warning about lost reputation.** According to the game data the supply missions of CFP and Headhunters cost 190,500 reputation with the rival when completed (24 missions on each side). In the overview they carry the mark “⚠ costs reputation with …”.
- **Decay shown, not calculated.** Of the ladders in the table only that of the Civilian Defense Force decays according to the game data (−50, −200 and −800 XP per 24 h, depending on the rank). The card says so; it has not been checked in the game.

### Known
- Not checked in the game: whether reputation on the contractor ladder for Covalex really does not appear in the Covalex bar of the mobiGlas. How to check: compare the bar before and after a Covalex delivery.
- Personal reputation (“affinity”) and losses on failure are still left out. Ruto and Tar Pits are still missing until a mission for them turns up in the log.

## [1.56.0] – 2026-12-05

### Changed
- **Reputation tab: missions and reputation amounts now come from the game data instead of the notes in the community translation.** The new tool `werkzeuge/spieldaten/ruf_bauen.py` reads the contract generators from `Data.p4k` (4.10.3): organisation, reputation on completion, minimum rank with rank name, title and text key. With that the table knows 771 instead of 510 mission titles. Ling Family Hauling shows 8 titles instead of 1 in “Missions by rank”.
- **Completed missions are matched by the contract ID.** The “Sessions” tab also reads the marker lines of the log (`contractDefinitionId`, contract name). The reputation tab first takes the ID, then the contract name (logs of older patches), only then the title. With Robert's logs since May (580 completed missions) 404 instead of 328 get a reputation value. Equal titles with different difficulty now give the exact amount instead of a range (Vaughn: 100 instead of 100–250).
- “Missions by rank” names the rank from the game data. If the minimum rank belongs to another ladder than the estimated one (Ling: transport ladder), there is no “unlocked / next” – the comparison would be wrong.
- The session cache is rebuilt once (the marker lines are missing in the old entries).
- **Saved mission texts:** the new titles have texts of their own. If you saved the language file with “📄 Pick language file …”, pick it again once; if a text is missing, the window now says so.

### Known
- For Covalex, Eckhart Security, Red Wind Linehaul and Northrock Service Group many missions pay, according to the game data, into another reputation ladder than the one the table has for the organisation. For now they count as well (as before); the separation by ladder is still open.
- For CFP and Headhunters the notes sometimes named higher values (for example 75 instead of 25). Assumption: the translators counted the hidden personal reputation (“affinity”) as well. Factors learned from earlier alignments can therefore shift.

## [1.55.5] – 2026-12-05

### Fixed
- **Mission texts in the reputation tab stayed away although the language file was in the connected folder (continued from 1.55.4).** The real cause: Chrome does not hand out files ending in `.ini` from a folder connected with “Remember folder”. Access to `global.ini` fails with “Name is not allowed”, and the file is missing from the folder listing. Checked on 5 Dec 2026 in Chrome 158 with the real folder; the `.json` files next to it could be read. 1.55.4 changed nothing about that.
- Now the page recognises this case and says so. New is **“📄 Pick language file …”**: pick the `global.ini` once, then the browser saves the mission texts from it (only the texts of the reputation table) and shows them even after a restart. Below the switch it says from which file and from when the texts are; pick it again after an update of the translation. If you load the folder with “Load log folder …”, you get the file directly as before, and its texts are saved too.

## [1.55.4] – 2026-12-05

### Fixed
- **Mission texts in the reputation tab: “language file missing” although it is there.** The page looked for the language file (`LIVE\data\Localization\…\global.ini`) only once, when reading the folder. But the file can change during a session: on 5 Dec we saw the folder `Localization` being created anew and the file being replaced later, presumably by the launcher or a translation tool. If it was missing at that moment, it stayed “missing” for the whole session. If it was replaced, Chrome no longer let the old version be read. Now the page looks for the file again on every automatic read (every 30 s) and redraws the reputation tab when it appears, disappears or changes. It looks once more before reporting “missing” and after a read error. A click on the grey switch “Show mission texts” also looks again.
- **Clearer message if there really is no language file:** if the folder is connected, the message now says that the file only exists with a translation installed, instead of guessing that the wrong folder was loaded.
- For the player cockpit the page reports whether the language file was found and in which language.

## [1.55.3] – 2026-12-03

### Changed
- **Shard names: 2 more shards recognised** (`use1b_300` stoic_exposure, `use1b_330` brilliant_size). They come from 11 login screenshots of 2 and 3 Dec 2026. The table now knows 31 shards for build 13165946. The eight other pictures showed known shards, and all eight matched the table: no pair contradicts another.

## [1.55.2] – 2026-12-02

### Fixed
- **Sessions stayed empty while the game was running.** Reading the remembered log folder (in the player cockpit too) could fail because of a single file. Chrome refuses to read a file that changed after it was opened, and Game.log changes all the time while you play. After that the list stayed empty, and reading counted as “busy”: later attempts no longer ran either. The balance changes came from another file and kept appearing. Now the page reads such a file again up to three times. If that fails, it only leaves out this file, names it in the status line and tries again at the next read. The previous list stays, and reading no longer gets stuck.

## [1.55.1] – 2026-12-02

### Changed
- **Shard names: 11 more shards recognised.** New pairs from 19 login screenshots from 25 Nov to 2 Dec 2026, among them for the first time the region `ape1a` (Asia). The table now knows 29 shards for build 13165946. Two known entries were confirmed unchanged after eleven days (`euw1b_030` knowledgeable_solar_system, `use1b_240` spirited_hypothesis). No pair contradicts another.

## [1.55.0] – 2026-12-02

### Changed
- **Asking for container sizes only if you want it:** if the Game.log does not name the containers of a purchase, the cargo ledger used to ask (“3 × 8, 1 × 4”). “Take over automatically” could not book such a line either. Now the ledger spreads the purchased amount itself over the largest containers the place accepts. Line and journal show this with “containers estimated”. If you want to keep the real sizes, switch on **ask for container sizes** next to “take over automatically”, then the ledger asks as before. If the log names the containers, they apply in both cases.
- With estimated containers a sale from the log no longer fails because of the container size. If no matching container at the place is enough, the ledger opens the smallest larger one. What was not sold stays there in smaller containers.

## [1.54.0] – 2026-12-02

### Added
- **Places lead into the cargo ledger:** buy and sell places in Routes, “All commodities” (including the detail rows) and the two lists by place are links if the ledger knows the place. The matching is the same as for purchase reminders (name of the place in the shop text, in the same system). A difference of one letter is tolerated, such as “Sheperd´s Rest” in the price data for “Shepherd's Rest”. A click opens the place in the ledger, in the player cockpit under Cargo → Cargo ledger. State of the data: 74 of 74 place cells linked in routes, 471 of 472 by buy location and 1,367 of 1,433 by sell location. The ledger does not have the remaining places, for example Grim HEX.
- In the commodity table a click on a place no longer also opens the row.

## [1.53.1] – 2026-12-02

### Changed
- **Real-money items in the storage value:** paints are almost only available for real money (19 of 1,042 can be bought in the game). Without an in-game price they therefore no longer count as “without a price”. They are shown separately as “N real money, no in-game value” and are not part of the sum. Paints with a shop price still count. The rule is in one place (`ECHTGELD`: catalogue groups and single keys) and can be extended for further real-money items.

## [1.53.0] – 2026-12-02

### Added
- **Storage value in the inventory (stage G5 of the “items” concept).** The full list and every place show “≈ … aUEC”. For each entry this counts:
  1. your own purchase price from the log, if the item was bought that way,
  2. otherwise the item's cheapest shop price. The build fetches the offers UEX reports through the Star Citizen Wiki API (class name = catalogue key). Today 2,685 catalogue entries have a price, among them 431 of 807 ship components, 1,895 of 4,396 armour parts and 161 of 620 weapons. Paints and resources have none.
  3. for resources the best sell price per SCU from the trade data (amount in cSCU).
  Entries without any price are shown next to it as “N entries without a price”, so the sum does not pretend to be complete. The tooltip names source and date.
- `gegenstand_preise.py` fetches the shop prices on every build (about 14 s). If that fails, the last saved state in `gegenstaende_preise.json` applies. The prices are in the catalogue file, which the inventory loads anyway.

## [1.52.0] – 2026-12-02

### Changed
- **Fewer questions (stage G4): storage number automatic.** In 534 logs each of the 76 places had exactly one storage number. So if the place of the session is known, the inventory assigns the number to this place without asking “Storage no. … – which station?” and remembers it when you take over. It only asks if the place of the session is unknown. This also applies to SCU boxes opened in storage.

## [1.51.0] – 2026-12-01

### Added
- **Inventory for the other planners (stage G3):** after every save the inventory also stores its stock as `sc_inventar_v1`: English catalogue name, amount (for resources in cSCU), quality band and place. Blueprint planner (from 1.11.0) and Wikelo planner (from 1.9.0) read it and count it as stock. On jaegerfeld.github.io and in the cockpit the pages share the same storage. If the inventory has catalogue entries, the page loads the catalogue for this shortly after the start so that the names arrive in English.

## [1.50.0] – 2026-12-01

This is based on three test runs by Robert on 1 Dec 2026 (MIC-L1, Port Tressler, Levski).

### Added
- **Freight elevator with names:** the elevator lays out stacks you take out one by one. Every piece you pick up is in the log with its class (`Type[Store]` without a source). These pick-up lines after an elevator order now count as its items, until the next order, a change of place or after 10 minutes. In the test run that gave exactly 5× Godmother Sandwich and 9× Scalpel magazine. Over all 534 logs the number of elevator orders with names doubled from 13 to 26. If the game reports a pick-up as failed, it is dropped.
- **Choose where a purchase goes:** a purchase goes where you choose at the kiosk: into the station's storage or carried (backpack, chest or leg armour). The log does not name the destination. A query of the backpack after the purchase matched in two cases, not in the third. That is why the inventory asks “Into storage” or “Carried” for every purchase. What you carry does not change the storage, it only counts when you store it. Purchases are no longer taken over automatically.

- **Remember SCU boxes:** what you put into a box or take out is in the log with box number, item and amount. From that the inventory remembers the content of every box, without asking. If you later open the box at a storage terminal, it is ready to be taken over there (“📦 Box 1 SCU opened in storage: …”). Its content then counts in this storage. If it was in another storage before, it is subtracted there. If you move things at the terminal between the counted box and the same storage, the stock does not change. If you take the box out again by freight elevator, you can choose it among the unnamed stacks, and it takes its content along.
- **Important only:** a switch in the matching box (default: on) hides movements that only concern consumables: ammunition and grenades, food, drinks, medicine. Components, resources, weapons, armour and Wikelo or blueprint items stay. “Take over all” and “automatically” only apply to what is shown.

### Fixed
- **“Entities” counts stacks, not pieces:** an elevator order with “Entities: 3” used to say “3 items without a name”, in the test run it was 14 pieces in 3 stacks. Now it says “3 stacks without a name”, and for every stack you enter the number of pieces next to the item.
- **Purchases counted twice:** a purchase into the backpack used to be booked into storage and a second time when you stored it.

### Known limits
- **Storing through the freight elevator** writes not a single line to the log, neither for loose items nor for a box nor for components. Proven in two test runs in Levski. In the second, 20 coolers were brought up (“Entities: 6”, no names) and sent straight back down, without a line. Such an order therefore appears as taking out. The line tells you to drop it if the items were stored again.
- How a box gets into storage is not in the log. Only when you open it at the storage terminal does the page see where it is. The page does not know what went into a box before matching was turned on.
- Items you take at the terminal straight from storage to your equipment (`Type[Interaction]`) do not count as taking out yet.

## [1.49.2] – 2026-12-01

### Fixed
- **Stacks at the storage terminal** counted as 1, no matter how many were in them (such as 2 ParaMed Refill taken out at once). The amount is in the log in the line “Inventory Mgmt Request Queued” of the same request (`amount[N]`). It now applies if exactly one item is moved. If several are moved at once, the game names no amount there, then every entry counts once.
- **Failed storage movements** (the game reports `Result[Failed]`, 83 of more than 10,000 in the logs checked) are dropped.

## [1.49.1] – 2026-12-01

### Fixed
- **Purchases from newer logs** were not recognised: depending on the shop, the game writes purchases as `ShopUIProvider::SendShopBuyRequest` or as `ShoppingProvider::SendStandardItemBuyRequest` (both since May 2026 in the same logs, without duplicates). Until now only the second counted, now both do. If the shop refuses a purchase (answer is not “Success”), it is dropped again.
- **Taking out through the freight elevator** hardly ever arrived: only for 13 of 670 elevator orders in the logs checked does the game name the items. Now every order appears with its number. You pick missing names from the stock of this storage, or you choose “not in the inventory”.
- **Movements shortly before the update** stayed invisible because the inventory only counted from the moment the new version was opened. Now it counts from 24 hours before the update or before turning it on (but not before matching was first turned on).

## [1.49.0] – 2026-12-01

### Added
- **Inventory from the Game.log (stage G2 of the “items” concept).** The “Sessions” tab now recognises in the log:
  - **Purchases in a shop** (`SendStandardItemBuyRequest`): item, number, price. The place is the place of the session at the time of purchase.
  - **Storing and taking out at the storage terminal** (`Inventory Management Move` between backpack/body and station storage), with all items moved.
  - **Taking out through the freight elevator**: only the items the elevator hands out right after an order (as many as the order names, within 60 s). Other spawns, such as your equipment at login, are left out.
- The **inventory** shows these movements at the top to be taken over, with the same switch as the cargo matching (G-D4): one by one, all (in order of time) or automatically. Dropping hides a movement, undo takes back a takeover.
  - The game names the station storage only as a number. You choose the station for it once (suggestion: place of the session) and the page remembers it (G-D6). Remembered numbers are in the ledger's state and go into the file too.
  - If an item you took out is missing from the inventory, the page asks whether it was there before (G-D7).
  - Purchases remember the price per piece.
  - Counting starts when matching is turned on. If you already have it on, you get movements from this update on, so that not all old movements turn up at once.
  - In the inventory the cargo box is hidden.

### Known limits
- **Storing through the freight elevator** is not recognised: the game only writes a number for it, no items (test run G-D5 open).
- A request the game refuses still appears as a movement. For stacks the page counts the entries, not the content.
- Items outside the catalogue (for example keycards, comp-boards, scrip) appear with their class name made readable. Cross-check over 534 logs: 95% of the class names are in the catalogue.

## [1.48.0] – 2026-12-01

### Added
- **Inventory with a catalogue from the game (stage G1 of the “items” concept).** The switch “Items” in the cargo ledger is now called **Inventory**.
  - When you add something, a catalogue from the game data suggests matching items: 7,839 entries from patch 4.10.3, grouped into weapons & attachments, armour & clothing, food/drink/medicine, tools & gadgets, ship components, paints, resources and other. Every suggestion shows group, subtype or size and grade. The best 40 hits are at the top, an exact name first. Spaces and hyphens don't matter.
  - **Resources with a quality band:** if the item is a resource with bands (56 resources), you choose the band (0–399, 400–599 … 999–1000), otherwise the quality remains free text.
  - Entries remember their catalogue key (class name as in the Game.log) and show name and group in the chosen language. Paints show their English name because only that names the ship.
  - Existing entries are assigned to the catalogue where the name matches unambiguously. Free text is still possible and is in the filter under “Not in the catalogue”.
  - Above the full list, group buttons filter by group.
- **Game data tools** in `werkzeuge/spieldaten/`: `p4k.py` (reads single files from Data.p4k), `dcb.py` (game database Game2.dcb) and `katalog_bauen.py` (builds `gegenstaende_katalog.json`, anew for every patch). The build puts the catalogue next to the page as `gegenstaende_katalog.js`; the page only loads it when the inventory is first opened.

## [1.47.0] – 2026-12-01

### Added
- **Sessions: folder “StarCitizen” instead of LIVE.** “Remember folder …” now also takes the folder `StarCitizen` (above it). The page then reads the logs from `LIVE` (otherwise `PTU`) and finds the recorder's balance file in `SC-Cockpit\kontostand.jsonl` by itself. A balance file chosen separately still takes precedence.
- **Read again automatically.** With a remembered folder and permission the tab reads the balance file every 15 seconds and the logs every 30 seconds, each only if a file has changed and the page is visible. “Read again” is no longer needed for that.
- TELEMETRIE.md/TELEMETRY.md, ANLEITUNG and MANUAL describe the folder `StarCitizen` and the automatic reading.
- Interface for the data sources of the SC Cockpit (from 0.25.0): state of the sources, set a folder, all permissions in one click, balance from the folder or as a file of its own, files from `SC-Cockpit\` (for `zustand.json`).

### Fixed
- In the SC Cockpit the tabs Sessions and Reputation looked for their elements in the whole document. If reading was still running while another area was already open, there were errors in the console (“Cannot read properties of null”). Both now look in their own view.

## [1.46.0] – 2026-12-01

### Added
- **Balance recorder: live state for the on-board display.** Next to `kontostand.jsonl` the recorder writes `zustand.json` about every 2 seconds, the latest state from the telemetry stream: ship class, fuel and flight values, weapons, countermeasures, vitals, attitude, balance and surroundings. The SC Cockpit defines what the fields mean (from 0.24.0). Object names with an ID and the seat name are not written. If the stream ends, the file says `"verbunden": false`.
- **Autostart with Windows.** At the first start the recorder asks once whether it should start with Windows automatically. If yes, it creates an entry in the startup folder that starts the recording minimised and points to the current folder at every start. New in the package: `Rekorder_Autostart.bat` to change it, plus `--autostart fragen|an|aus`.

### Changed
- The recorder's decoder now also reads floating-point numbers and repeated fields (before only integers and text).
- TELEMETRIE.md/TELEMETRY.md and `werkzeuge/README.md` describe `zustand.json`, the autostart and how to remove both again.

## [1.45.0] – 2026-12-01

### Added
- **Summary of the last session for the SC Cockpit.** At every read the **Sessions** tab stores a small summary of the latest session in the browser (`sc_bord_v1`): shard, place, ship, jurisdiction, losses, the purchases and sales with commodity and place and, if the balance file is loaded, balance, profit of the session, profit today and the last balance changes with the reason. The on-board display of the SC Cockpit (from 0.23.0) shows balance changes, runs and session from it. The data stays in the browser, nothing is sent.

## [1.44.0] – 2026-12-01

### Added
- **All commodities from the log with their names from the start.** The table `waren_kennnummern.json` now knows the IDs (`resourceGUID`) of all 201 commodities in the game instead of three. Read from the game data of patch 4.10.3 (`Data.p4k` → `Game2.dcb`, records `ResourceType`), with the name from the game's translation; where there is one, the ledger's UEX name is used so that taking over finds the commodity. So purchases and sales in the cargo ledger and the labels in the balance history no longer need a choice or a price suggestion to know the commodity. The SC Cockpit picks up the table with its next build.

## [1.43.0] – 2026-12-01

### Added
- **Cargo ledger: commodity names lead to all buy and sell places.** A click on the name of a commodity at a place or on the ship (for example “Beryl”) opens **All commodities**: filters reset, search set to this commodity, its row opened with all buy places (cheapest first) and sell places (highest first). Until now there was only “all sell places ↗” for this, and only if the sell price came from star-head. In the SC Cockpit the name opens the tab **Routes & commodities** (from cockpit 0.22.0). A link only appears for commodities that have trade prices; the others (for example raw materials not traded at a terminal) stay plain text.

## [1.42.0] – 2026-12-01

### Added
- **The balance recorder moves along with the game.** The game can move to another drive or another place at any time. Until now the recording then began at the new place with an empty file, and the history stayed at the old place.
  - The recorder remembers the file it last wrote to (in `%APPDATA%\SC-Cockpit\rekorder.json`). If the target is somewhere else at the start, it takes its entries over into the new file once, sorted by time, every line once, and says so in the window. The old file stays.
  - If the folder chosen with `Kontostand_Speicherort_waehlen.bat` is missing, it writes next to the LIVE folder it found and names the reason instead of writing into nowhere.
  - A newly chosen folder takes over the previous entries even if there is already a file there (merged instead of skipped).
- **Sessions tab: hint for an outdated balance file.** If the loaded file ends more than 10 minutes before the start of the latest session, the page says so and how to find the right file (the recorder's window shows it).

## [1.41.3] – 2026-12-01

### Fixed
- **Purchases and sales of the running session were missing when the game writes to `Game(1).log`.** If Star Citizen cannot move the old `Game.log` aside at the start, it writes the new session to `Game(1).log`. The **Sessions** tab, and with it the matching in the cargo ledger, only read `Game.log` and `logbackups`. Now they also read `Game(1).log`, `Game(2).log` and so on; the loading line names the files read. If the same session later also turns up in `logbackups`, it counts once.
- **Remember a folder anew.** Once a folder was remembered, “Remember folder …” disappeared. After moving the game or with a wrongly remembered folder there was no way to change it. Now the button is then called “Remember other folder …”.

## [1.41.2] – 2026-12-01

### Fixed
- **“🔓 Allow access” gave no feedback.** After reloading, the browser asks once for remembered files and folders. If it refused, if the prompt was closed or if the browser did not allow it at all, the page stayed as it was: padlock still there, not a word. Now “Asking the browser for permission …” appears next to the button at once and then the result with the next step, for example “No access … Click 🔓 again, or use “Load log folder …””. This applies to the log folder and the balance file in the **Sessions** tab and to the storage file in the **Cargo ledger**.
  - Balance file: if the browser gives no access, the file picker no longer opens unasked; the message says how to pick the file again.
  - Log folder: after a refusal “Load log folder …” is the highlighted button again.
- **The notice about the storage file in the cargo ledger did not wrap.** A general rule for warnings kept the text on one line; long notices ran off the screen on the right, and the button next to them was out of sight. Now the text wraps.

## [1.41.1] – 2026-11-30

### Added
- **Links to the quick guide** “Telemetry & cargo ledger” on the [guides page](https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html): in the **Sessions** tab next to “detailed manual”, in the **Cargo ledger** in the matching box (with matching turned off, “How it works ↗”), in TELEMETRIE.md/TELEMETRY.md under “More on this” and in the manual at the section “Taking over purchases and sales from the game”. English links open the English view (`?lang=en`).

## [1.41.0] – 2026-11-30

### Added
- **Commodity from the log: recognised by price and remembered.** For purchases and sales the Game.log only names an ID of the commodity (`resourceGUID`), no name. Until now the ledger knew three commodities for certain and the rest only if the shop offered few commodities.
  - **Price:** if the price per SCU at this place matches exactly one commodity in the price data (first exactly to ±1 aUEC, otherwise ±0.5%), the line preselects it and says “Commodity recognised by price: … (price data from …)”. You take over such lines one by one; **Take over all** and the automatic mode leave them because community prices can be days old.
  - **Remembering:** every takeover remembers which commodity belongs to which ID (in the browser, `scha_guidmap_v1`). From then on the ledger recognises this commodity at once, and the **Sessions** tab uses it to label balance changes. The commodity can still be changed in the line.
  - **Fixed table `waren_kennnummern.json`:** every build (trade planner and SC Cockpit) takes it along, so purchases and sales know these commodities from the start. Until now the three checked IDs (Taranite, Gold, Ranta Dung) were in the code; now they are there, with source, date and game version.
  - **copy remembered commodity ids** at the bottom of the box copies the remembered entries in exactly the format of this file. Inserted directly below `"kennnummern": {`, they apply to everyone from the next build on; a comma at the end does no harm, with duplicates the lower entry applies. So the table fills up bit by bit.
- The price data per place goes into the ledger data (`px`) so that this works in the SC Cockpit too.

## [1.40.0] – 2026-11-30

### Changed
- **After loading you can see what was loaded.** Every spot where you load a file or a folder now shows a lasting line right next to it with ✓, name and content (for errors ⚠ with the name):
  - **Sessions**, log folder: “✓ Loaded: folder “LIVE” – Game.log + 12 files from logbackups · 13 sessions · 20:18”; if there are more than 25, it adds “the latest 25 of …”.
  - **Sessions**, balance file: “✓ Loaded: 💰 kontostand.jsonl · … entries · last …”.
  - **Cargo ledger**, import JSON: below the buttons “Last imported: “file” on … (… ships, … items)”, even after reloading the page. The linked storage file was already shown there.
  - **Reputation**, align from screenshots: source (folder or file) in the message, file name in every row; a single screenshot names the picture.
- No browser shows a full path (a protective rule of the browsers); what you see is the file and folder name.

## [1.39.0] – 2026-11-30

### Added
- **Detailed description of the telemetry:** [TELEMETRIE.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRIE.md), in English [TELEMETRY.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md). It keeps the two sources apart (the game's live data stream and Game.log) and says which feature needs which. It also has a tutorial in five parts (set up, record, balance history, measure a run, trades into the ledger), all settings with their effect, troubleshooting by the recorder's messages, privacy, switching off and removing, and the known limits. What was measured, documented or assumed is marked in each case.
- Both files are in the download package `SC_Kontostand_Rekorder.zip`. The **Sessions** tab, `werkzeuge/README.md` and the manual link to them.

### Fixed
- Manual: `Kontostand_Speicherort_waehlen.bat` is directly in the package's folder, not under `werkzeuge\`.

## [1.38.1] – 2026-11-30

### Fixed
- **Cargo ledger: “Park a ship here” could not be used.** The list opened, but every click redrew the view of the place and closed it again without a choice. The same happened to the input field for reminders at a place. Now only the buttons open a place, the fields inside it stay usable. This also applies in the SC Cockpit (Cargo → Cargo ledger).

## [1.38.0] – 2026-11-30

### Added
- **Balance recorder as a download.** [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip) contains everything you need to record the telemetry without knowing the repository: the new `Telemetrie_einrichten.bat`, `Kontostand_aufzeichnen.bat`, `Kontostand_Speicherort_waehlen.bat`, the program, the manual and the license. The **Sessions** tab has the button **⬇ Balance recorder (Windows)** for it, in the SC Cockpit it is under Pilot → Sessions as well. The package is created anew on every build.
- **`Telemetrie_einrichten.bat`** sets everything up once: a Python environment of its own under `%USERPROFILE%\.venvs\sc-telemetrie`, in it `grpcio`, and the game's telemetry (`GRPC_CLIENT_SERVER_ENABLED=true`). If Python is missing, it says where to get it. Afterwards you have to restart the RSI Launcher yourself through its icon in the notification area; the window reminds you.

## [1.37.0] – 2026-11-30

### Added
- **Cargo ledger: take over purchases and sales from the Game.log.** When the “Sessions” tab reads the log folder, the purchases and sales recognised at the commodity terminal go into the ledger, into the box **📒 Recognised in the log**. There you take them over one by one or with **Take over all**; every takeover is in the journal and can be undone.
  - **Convention:** purchased goods are in the station's inventory, sold goods come from there. You still do the loading between station and ship yourself.
  - **Counted from the moment you turn it on** (**Turn on**). Older trades from the logs are not booked afterwards, and no trade is booked twice.
  - The ledger reads the **containers** from the log: from the difference in the number of containers before and after the purchase. If that is not clear, the line asks (“number × size”, for example “3 × 8”).
  - The **purchase price per SCU** is booked too, so the profit estimate is right without typing.
  - **Traded directly at the ship** (in the log `autoLoading`) always asks whether ship or station is meant. The line also asks if commodity or place are unclear.
  - If, according to the ledger, there is less at the place than was sold, it books out what is there and writes a note in the journal. There is no negative stock.
  - **take over automatically** books everything that needs no input as soon as the log folder is read. Undo works here too.

## [1.36.0] – 2026-11-30

### Changed
- **Balance recording: storage place.** The file `kontostand.jsonl` is now next to Star Citizen's LIVE folder, that is under `…\StarCitizen\SC-Cockpit\`. The program looks for the folder in the usual places on all drives. If it does not find it or is not allowed to write there, it uses `%LOCALAPPDATA%\SC-Cockpit\`. You set a place of your own with the new `werkzeuge\Kontostand_Speicherort_waehlen.bat`: choose a folder, done, the program remembers the choice. At the start the window shows where it writes and why.
- Until now the file was under `%USERPROFILE%\SC-Cockpit\`. On Windows that is the same folder as a clone of the repository `sc-cockpit`, so the file could be committed there by accident. If there is no file at the new place yet, the program copies the old one there once. The old one stays. Load the new file once in the “Sessions” tab.

## [1.35.0] – 2026-11-30

### Added
- **Sessions: purchases and sales labelled.** If the log folder is loaded in addition to the balance file, every balance change that matches a purchase or sale at the commodity terminal says what it was: “🛒 Purchase 28 SCU Ranta Dung · HDMS-Norgaard”. They are matched by amount (±1 aUEC) and time (at most 90 s apart). The purchase line in the log names the commodity only as an ID. The tab takes the name from the terminal's commodity list right before the purchase. If there are several commodities in it, a small table checked by hand helps (Taranite, Ranta Dung, Gold). If the commodity stays unclear, it says “commodity”.
- **Sessions: measurement.** New box **⏱ Measurement** above the sessions. You start with **Measure from now** or at a balance change with **measure from here** and stop it yourself. It shows all changes in between with label and new balance, at the end the difference. During the measurement Chrome and Edge read the remembered balance file again every 15 seconds. The measurement survives a restart of the page.

## [1.34.0] – 2026-11-29

### Added
- **Sessions: balance history.** With **💰 Load balance file …** the tab reads the `kontostand.jsonl` of the balance recording (1.33.0). The cards “Last time” and “Last crash” then show the balance at the start and at the end of the session with the difference, that is the actual profit or loss including fuel, repairs and rewards. Below, the larger changes can be folded out with time and ship. Changes below 1,000 aUEC are combined into one line. The table of sessions gets the column “Balance” for it. Chrome and Edge remember the file, “Read again” reads it too.

## [1.33.0] – 2026-11-29

### Added
- **Balance recording** (`werkzeuge/Kontostand_aufzeichnen.bat`, step 1 of “profit per run”). The small Python program runs alongside the game and reads Star Citizen's telemetry stream. At every change it writes the aUEC balance with time and ship class to `%USERPROFILE%\SC-Cockpit\kontostand.jsonl`. It does not write player names or IDs, and it sends nothing out. Setup and limits are in `werkzeuge/README.md`. The display in the “Sessions” tab follows as step 2; nothing changes on the page itself yet.

## [1.32.0] – 2026-11-29

### Added
- **Sessions: lost ships.** If one of your own ships is destroyed or disabled in a session, it is listed with the reason (collision, combat, self-destruct …) and time under “Last time” or “Last crash”; the list of sessions counts the losses. If the ledger has cargo on a ship of this model, a button leads straight there (“96 SCU on board per the ledger – check”). The tab recognises your own ships by the character ID in the log; other people's ships are left out.

## [1.31.1] – 2026-11-27

### Fixed
- **Places in the cargo ledger.** “UEX Station” is not a place in the game but an entry by UEX itself (not in the live game) and is now gone from the list of places. Covalex Distribution Centre S4DC05 is on microTech; UEX names no planet for it, the ledger now fills it in itself.

## [1.31.0] – 2026-11-27

### Added
- **Location of the places.** The places of the cargo ledger now carry planet, moon and orbit as UEX names them. Nothing changes in the ledger itself; the SC Cockpit draws its system map from this.

## [1.30.0] – 2026-11-27

### Added
- **Favourites.** Besides the home base you can keep any number of places as favourites (**☆ Add to favourites** at the chosen place). They are in the list of places right after the home base under “★ Favourites”, regardless of search and filter, and likewise in every choice of place.
- **Which ship is parked where?** At a place the block **🚀 Ships here** shows which ships are parked there; **Park a ship here** adds one, **Not here any more** deletes the location. You can park any ship of the fleet, even one without a cargo hold. For a cargo ship the location is also in its own view (**Parked at**). A ship is at exactly one place; the date shows since when.
- The list of places shows “🚀 n ships” at places with parked ships. The filter is now called “with cargo, a ship or a note only”.
- Favourites and locations are included in undo, the storage file, the JSON export and “To the phone”.

## [1.29.0] – 2026-11-27

### Added
- **Home base.** You can set one place as your home base (button **🏠 Set as home base** at the chosen place, in cargo as well as in items). After that the home base is at the very top of the list of places, regardless of search and filter, and in every choice of destination when moving right after your ships. It is marked with 🏠. There is exactly one; **Unset home base** removes the mark. Undo, the storage file, the export and “To the phone” include it.

### Changed
- **Items: choice of place as in the cargo ledger.** The selection field “Place or ship” is gone. Instead you choose a ship on the left or a place on the right as with cargo (with search, system filter and “with items only”); the middle shows the items there and the form to add some. Without a chosen place the middle shows all items with search and grouping.
  - The chosen place applies to cargo and items. A button at the place switches between the two views.
  - For items the list of places shows the number of entries per place, for cargo a hint “🎖 n items”.
  - You move an item through **Edit**: there you can change the place of the entry.

## [1.28.0] – 2026-11-27

### Added
- **Items: suggestion list from the Wikelo planner.** When you add something, the book now suggests the ingredients of all of Wikelo's offers, just as the [Wikelo planner](https://jaegerfeld.github.io/StarCitizen-Wikelo-Planer/app.html) lists them; the list says “Wikelo ingredient” next to them. The names come from its published data in the daily build and change with it. If the file cannot be reached during the build, the page is made without these suggestions; the fixed list and the commodity names stay. You can still enter any other name.

## [1.27.0] – 2026-11-27

### Added
- **Cargo ledger: a book for important items.** Above the ledger there is now the switch **Cargo | Items**. Under “Items” you keep track of what is where if it is not cargo in containers: medals, MG Scrip, things to trade with Wikelo, resources in their quality levels.
  - An entry has an item, a number, a quality (free: a number or a level such as “Pristine” or “Grade AAA”), a place or ship and a note. Only item and place are required. The same item of the same quality at the same place is added up; different qualities stay separate entries.
  - The places and ships are those of the ledger. At the chosen place the cargo view shows how many items are there and jumps to them.
  - Search by name, quality, place and note; you can group the list by item (with total and number of places) or by place.
  - Undo, journal, storage file, JSON export, XLSX export (a sheet of its own, “Gegenstände”) and “To the phone” include the items.
- The suggestion list when adding is a fixed list of common items plus the commodity names. It is not connected to the Wikelo planner; you can enter any other name.

## [1.26.2] – 2026-11-26

### Fixed
- **Game version 4.10.3.** Header, `data.json` and the route overview still said “4.10.2-LIVE” although 4.10.3 has been live since 12 Nov 2026. The prices themselves were up to date (they come from star-head daily); only the game version given was wrong. The screenshot reader and the SC Cockpit pick it up with their next build.

## [1.26.1] – 2026-11-26

### Changed
- **This tool's address now redirects to the SC Cockpit.** The Trade Planner has moved into the [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/): Cargo (routes & commodities, cargo ledger) and Pilot (reputation, sessions). If you open https://jaegerfeld.github.io/StarCitizen-Handels-Planer/, you land in the matching area there; online your data is the same because cockpit and tool use the same browser storage. Links from “To the phone” (`#lb=…`, `#ruf=…`) arrive in the cockpit.
- This page itself can still be reached: https://jaegerfeld.github.io/StarCitizen-Handels-Planer/app.html. Nothing has changed in the tool.

## [1.26.0] – 2026-11-26

### Added
- **Cargo ledger: connection to the cockpit.** The ledger now also runs in the “Cargo” area of the [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/). There it shows the **reminders at a place**: a chosen place lists under “To do here” the open reminders that belong there, for example purchase reminders from the component planner with dealer, ship and price; a ship lists its own. There you can tick reminders off and create new ones for the place or the ship. Places and ships with reminders carry “☑ n reminders” in the lists, the filter “with cargo or a note only” shows them too. In the trade planner itself there are no reminders; nothing changes here.

### Changed
- **Two tabs, one ledger:** if another tab (trade planner or cockpit) saves the ledger, the open ledger takes over this state instead of overwriting it with the older one at the next save. The tab's selection stays; “Undo” starts anew after that.

## [1.25.0] – 2026-11-26

### Added
- **Cargo ledger: notes.** At the bottom of the middle there is a free text field for the chosen place or ship (for example “buy here: 2 × cooler”); without a selection these are general notes. The text is saved as you type. Places and ships with a note carry “📝 Note” in the lists, the filter is now called “with cargo or a note only”.
  - The notes are in the JSON export, in the storage file, in the XLSX (new sheet “Notizen”) and in the package “To the phone”. Files from older versions without notes leave the notes in the browser untouched.
  - “Undo” leaves typed notes alone; only importing, loading a file, taking over from the PC and removing a ship also take the notes back.

## [1.24.0] – 2026-11-25

### Added
- **Sessions: shard names.** Next to the shard ID there is now the name the game shows when you join (for example `focused_launch` for `pub_euw1b_13165946_180`) – in “Last time”, “Last crash” and the list of sessions. The name is not in the log and does not follow from the ID; the matching is a table from 23 screenshots (19–25 Nov 2026, 18 shards, no contradictions). It applies to game version 4.10.3 (build 13165946); after a patch unknown shards only show the ID, as before.

## [1.23.0] – 2026-11-24

### Added
- **Shared fleet with the component planner** (tab “Components” in the ship purchase planner; new `flotte.py`, byte-identical in both repositories): the ships in the cargo ledger are now the same as there. If you add, rename or remove a ship in one tool, the same happens in the other – online, because both pages are on jaegerfeld.github.io; offline copies opened by double-click each have storage of their own.
- Only types with a cargo hold go into the ledger; a ship with cargo on board is never removed from outside. Your existing ledger ships are taken over into the shared fleet at the first start, cargo and journal stay unchanged.

## [1.22.0] – 2026-11-21

### Added
- **“Manual + how-to” button in the header** (before “What's new?”): opens a dialog with tabs – quick guide, step-by-step tutorials and questions – in German and English; it follows the language setting even while it is open. The texts are in `ANLEITUNG.md` and `MANUAL.md` and are baked into the page like the changelog, so they also work in the offline copy.
- Shared header kit 4 (`kopfzeile.py`, byte-identical in all five tools); the small Markdown reader now also knows numbered lists.

## [1.21.0] – 2026-11-21

### Added
- **Reputation: guild colours.** Every guild has a colour of its own (Transport blue, Resources amber, Mercenary red, Bounty purple, Academy green, local boards magenta, no guild grey): as a strip on the left of cards and rows, a light tint at the top of the card, line and heading of the guild. In light mode darker shades of the same colours (contrast 5.3 to 6.9 : 1). Turquoise stays reserved for progress; the guild is still named as text too.
- **Switch “Cards | List”.** The list shows one row per organisation with badge, name, rank, bar and “≈ XP · ≈ … to …” – about 44 instead of 125 px. A click on the row opens the full card.
- **Order “next rank-up first”** (besides “by guild”): all organisations by their share of the current band, without guild groups – at the top is where the next rank-up is closest.
- **Favourites at the top:** organisations marked with a star are in a section of their own before all guilds.
- Guild colour also in the check list of “Align from screenshots …” (coloured dot before the organisation).
- The browser remembers view and order.

### Changed
- **Small guilds share a row:** every guild is as wide as its cards (up to four), several small ones stand side by side.
- **Guild heading on one line:** name and number; the description is in the tooltip.
- **Organisations without an alignment** appear as one line of names per guild instead of empty cards; a click on the name opens the card to align.

### Fixed
- Short names never become a bare number (“Prestige 1” used to be left as “1”).

## [1.20.1] – 2026-11-21

### Changed
- **Reputation, “To the phone”: compact cards on the phone too.** The transferred view shows the same compact card per organisation as the upper half on the PC: badge and name, rank, small badge ladder, bar and “≈ XP · ≈ … to …”.

## [1.20.0] – 2026-11-21

### Changed
- **Reputation: compact cards for a quick overview.** At the top every card only shows what counts for the overview: badge and name, current rank, the ladder as a small row of badges, the bar and a line of numbers (“≈ 15,529 XP · ≈ 22,471 to Head”). A click on the upper half or on ▾ opens the rest: labelled ladder, alignment details and factor, the buttons to align, missions since the alignment and missions by rank. ▴ closes it again; when you align, the card opens by itself.
- The cards are narrower (from 300 px instead of 440 px): three or more side by side on wide screens, one column on the phone.
- Without an alignment the card shows “Not aligned yet”, the number of missions in the logs and the grey ladder.

## [1.19.1] – 2026-11-21

### Fixed
- **Reputation: duplicate cards from old names in the guild list.** 1.13.0–1.15.0 also showed the names from the external guild list (“Covalex Independent Haulers”, “Rayari Inc.”, “Wikelo”). They are gone since 1.15.1, but alignments or stars under these names stayed saved in the browser and appeared as cards of their own. Now they are added to the organisation of the reputation table when loading (Covalex, Rayari Incorporated, Wikelo Emporium); the game knows only one Covalex (log: CovalexIndependentContractors, mobiGlas: COVALEX).
- The one-time notes on the saved state (merged names, converted alignments) now appear right at the first opening and together in the status line.

## [1.19.0] – 2026-11-21

### Fixed
- **Reputation: reading of the mobiGlas tiles corrected – the highlighted tile is the current rank**, its bar the way to the next one; full bars are ranks already passed. Until now it was taken as the next rank, so all states were one rank too low. Confirmed in the game (21 Nov 2026): for Foxwell “Veteran” is highlighted, and the mission “Fuel Container Demolition” (minimum rank Veteran) is offered. The new reading also explains why for organisations with completed missions “Neutral” is highlighted with a partial bar, and the half-full bar for Eckhart.
- **Previous alignments are converted once automatically**: one rank higher, with the same share of the band. A value exactly on the first threshold stays (ambiguous). A new alignment with “Align from screenshots …” is more accurate.
- **Starting factor 1.0 instead of 0.55** (reputation as given in the mission description). The 0.55 came from the wrong reading; with the right one the two Foxwell measurements give 1.2 and 1.7 (exact to 1–2 pixels). The factor learned per organisation replaces the starting value.
- Alignment form: “Rank (highlighted tile)” and “Bar of this tile in %” instead of “Rank reached” / “Bar of the next rank”.

## [1.18.0] – 2026-11-21

### Added
- **Reputation: rank badges.** Every card shows the rank ladder as a row of badges like the tiles in the mobiGlas: ranks reached filled, the current one outlined, the next one dashed, later ones pale. Next to the rank name is the badge of the current rank. Without an alignment the row is grey and shows the ladder. The phone view shows the badges too.
  - Our own drawing for this tool, no graphics from the game: a shield with 1–3 stars, from the fourth rank with wings, above it one or two chevrons, from the seventh a crown. The shape shows the position in the ladder, the same for all organisations.
  - In the row the word most ranks share is dropped (“Senior” instead of “Senior Contractor”); the full name is in the tooltip and at the current rank.

### Fixed
- **Reputation: a click on a mission title silently did nothing** if the mission texts are switched off or the game's language file is missing (for example in a copy of the planner opened locally, which has storage of its own). Now a window says what is missing: switch on “Show mission texts” or load the whole LIVE folder.
- **Grey switch “Show mission texts” without a reason:** without a language file it is locked; until now the explanation only appeared if it had been on before. Now a click on the grey switch shows the reason (and a tooltip names it).

## [1.17.0] – 2026-11-21

### Added
- **Reputation: “Align from screenshots …” – many screenshots at once.** Instead of clicking every organisation one by one: choose screenshots (several at once), choose a whole folder or drag pictures into the window. For every picture the page recognises the organisation from the heading, the rank reached and the bar. Per organisation the newest picture counts; older pictures and those already taken over are not taken over, other pictures are skipped.
  - Before taking over, everything is in a check list: per row a tick, the recognised organisation (can be changed), rank → next rank with percent and XP, time. The button says how many alignments are taken over.
  - Text recognition: tesseract.js 5.1.1 (Apache-2.0), only loaded from jsDelivr at the first alignment of several pictures (fixed version with checksum). Without internet you choose the organisation in every row by hand. The pictures do not leave your computer.
  - The single alignment per organisation stays for fine tuning.
  - Checked with 20 screenshots from Robert's mobiGlas: all organisations and ranks recognised correctly.

### Changed
- **Measuring screenshots more reliably.** The highlighted tile is looked for at the fixed tile positions, as the tile that is clearly greener than all others. The mobiGlas is translucent; a bright background colours all tiles, so a fixed threshold only found the tile in 9 of 20 test pictures. If the tile can only just be made out, the page says so.
- Ladders that start with the tile “Not eligible” in the mobiGlas (cargo, security, bounty, emergency) are taken into account when counting the tiles.
- If the first rank is still highlighted in the mobiGlas (for example “Neutral” with a partial bar), the alignment counts the starting value of the ladder and says so.

### Fixed
- **Rank ladders according to Robert's mobiGlas (21 Nov 2026):** Ling Family Hauling and Northrock Service Group have the contractor ladder, Eckhart Security the security ladder (Security Contractor …), Shubin Interstellar ends at “Head Contractor”. New: Civilian Defense Force with the first responder ladder. The majority rule from 1.16.0 only applies to organisations without a screenshot.
- Rank names with a hyphen and small words spelled correctly („Senior-Gildenmitglied“, „Ersthelfer in Ausbildung“).

## [1.16.0] – 2026-11-20

### Added
- **Reputation: rank ladders from sc-market.space.** Until now the tab only knew the ranks that occur in mission descriptions as minimum or maximum rank; many organisations were therefore only assumed to have the contractor ranks. Now `ruf_daten.py --sc-market` completes the ladders from the public game data interface of sc-market.space (state 4.10-LIVE, game data of 14 Nov 2026). 21 of 22 organisations in the reputation table now have a documented ladder:
  - **Contractor ladder confirmed** for Adagio, InterSec, FTL Courier, Dead Saints, Highpoint, United Wayfarers Club, newly documented for Vaughn, Hockrow Agency and Rayari.
  - **Cargo ladder** (Trainee 0 · Rookie 50 · Junior 250 · Member 5,250 · Experienced 27,750 · Senior 77,750 · Master 237,750) for Covalex, Red Wind Linehaul and Ling Family Hauling.
  - **Recco Battaglia** complete up to Prestige 3 (new: Prestige 1 at 10,800, Prestige 2 at 30,000).
  - **Bounty Hunters Guild** (Applicant to Guild Steward, 480,000) and **Wikelo** (New Customer · Very Good Customer 340 · Very Best Customer 999).
  - German rank names from the game's language file; Northrock Service Group stays without a ladder (its missions are spread over several careers without a clear majority).
- The mobiGlas shows one ladder per organisation (checked by Robert); for organisations with missions in several careers (for example Covalex: cargo and contractor) the ladder most missions go to applies.

### Changed
- The reputation table is built reproducibly (fixed order for equal mission titles).

## [1.15.1] – 2026-11-20

### Fixed
- **Reputation: no more duplicate organisations.** Covalex, Rayari and Wikelo had other names in the guild list than in the reputation table and could appear twice; now the names of the table apply.
- **All organisations of the reputation table are shown**, even without a rank ladder and without a mission in the log (newly visible for example Vaughn, Red Wind Linehaul) – now 23.
- **Missions with two clients** (“Headhunters, Citizens For Prosperity”) are separated in the reputation table and count for both organisations.

## [1.15.0] – 2026-11-20

### Added
- **“To the phone …” in the tabs “Reputation” and “Cargo ledger”.** Star Citizen does not run on the phone, there are neither logs nor screenshots there. So the PC shows a QR code (and the link to copy) with the current state; scanning it with the phone camera opens the online page with this state.
  - **Reputation:** rank and bar of the aligned organisations, by guild; the phone only displays the state (“State from the PC · time · view only”) until you end the view.
  - **Cargo ledger:** ships and cargo; the phone takes them over as its ledger (asks first if there is already something there; undo possible).
  - The state is compressed behind the “#” of the link; this part is never sent to a server and is removed from the address bar after opening. If it is too big for a QR code, there is still the link to send to yourself.
  - QR code: qrcode-generator 1.4.4 (Kazuhiko Arase, MIT), only loaded from jsDelivr when the dialog is opened (fixed version with checksum); offline there is only the link.

## [1.14.0] – 2026-11-20

### Changed
- **Reputation: more compact.** The cards of the organisations stand side by side on wide screens (two per row, more on very wide ones), below each other on narrow ones.
- **Guilds can be folded:** a click on the guild heading folds it in or out; the state stays in the browser. The heading shows how many organisations are aligned.
- The button to align has the same weight on all cards (before, it was highlighted on every card without an alignment).

## [1.13.0] – 2026-11-20

### Changed
- **Reputation: sorted by guild, all organisations from the start.** From Alpha 5.0 on the clients are organised in guilds. The tab groups them accordingly: Transport Guild, Resources Guild, Mercenary Guild, Bounty Hunter Guild, Academy of Science, local/personal boards (division according to the guild list, state 5.0 PTU). Whoever is not yet assigned to a guild on the 5.0 test server (for example Foxwell Enforcement, checked by Robert on 20 Nov on the PTU) appears under “No guild assigned”.
- All known organisations are visible at once, even without loaded logs; aligning also works without logs. New switch “Hide not aligned” (favourites stay visible).
- Organisations without a known rank ladder get the contractor ranks, clearly marked as “assumed”.

## [1.12.0] – 2026-11-20

### Added
- **Reputation: missions by rank.** For every organisation an overview to fold out of all known missions, ordered by the rank from which they are unlocked, with the reputation value. After the alignment it is marked what is unlocked, what comes next (with the XP still to go) and what comes later. Missions without a rank are collected at the end.
- **Mission texts, optional** (switch “Show mission texts”, off = default): a click on a mission opens its description in a window. The text comes at runtime from the game's language file (`data\Localization\…\global.ini`) in the loaded folder `LIVE`; the page itself contains no mission texts. Without a language file the switch stays grey, with a hint.

### Fixed
- Missions with a name in the title (for example “Orange Level Contract: MISC Freelancer MAX Needs Assistance”, in the table “~mission(Ship) Needs Assistance”) are now recognised and counted. Placeholders appear as [Ship].

## [1.11.0] – 2026-11-20

### Added
- **Reputation: alignment by screenshot.** In the alignment form choose “Read screenshot …” or drag in a screenshot of the mobiGlas page “Reputation”. The page counts the full bars (= ranks reached), finds the highlighted tile (= next rank) and measures its bar to a fraction of a pixel; it takes the time from the file name. Rank, percent and time are filled in, a preview shows the measured bar framed in red – check and take over. Checked with six screenshots: at most 2 percentage points off the measurement by hand, the highlighted tile was right every time. The picture is only read in the browser.

## [1.10.0] – 2026-11-20

### Added
- **“Reputation” tab:** estimates the reputation per organisation as a bar to the next rank. The game writes no reputation points to the log; so the tab calculates: state from the mobiGlas (align once: rank reached + how far the bar of the next rank is filled) + reputation of the missions completed after that according to the mission description × factor.
  - Missions, result (completed, failed, abandoned), organisation and “shared” come from the same logs as in the “Sessions” tab.
  - The reputation points given and the rank thresholds come from a table that `ruf_daten.py` builds from the notes in the German community translation (only numbers, titles, rank names; state 4.10.3: 510 mission titles, 14 organisations). Title and description are paired exactly.
  - The factor is learned per organisation from two alignments; until then 0.55 applies (measured with Foxwell, 19/20 Nov: about half of the points given arrived).
  - Shared missions count as a range (half to full, hatched in the bar), missions without a value and failures with 0, but they are shown. Favourites with a star at the top.
  - Alignments and favourites stay in the browser.

### Changed
- Sessions: the log evaluation now also reads the missions; that is why the cache is rebuilt once.

## [1.9.2] – 2026-11-19

### Fixed
- **Sessions: GrimHEX and the jump gates Stanton–Nyx are recognised.** The game log calls GrimHEX just that instead of “Green Imperial Housing Exchange” and the two gates after the future systems: `RR_JP_NyxCastra` = Stanton Gateway (Nyx), `RR_JP_StantonMagnus` = Nyx Gateway (Stanton), checked in the game. This only applies as long as Castra and Magnus are not in the game and is checked again with every patch.

## [1.9.1] – 2026-11-19

### Fixed
- **Sessions: a log folder under `C:\Programme` could not be opened.** Chrome blocks system folders for remembering a folder. “Load log folder …” now uses the normal folder selection field, which works there (Chrome asks “Upload files?”; the files stay on your computer). “Remember folder …” stays as an extra for installations outside `C:\Programme`. The folder `logbackups` alone is accepted too. A notice box clearly says that the folder then has to be loaded again on every visit; after loading the status line says so too.
- Hidden buttons in the “Sessions” tab (for example “Read again” without a remembered folder) no longer appear.

## [1.9.0] – 2026-11-19

### Added
- **New tab “Sessions”:** reads Star Citizen's game logs (folder `StarCitizen\LIVE` or `PTU`: `Game.log` and `logbackups`) directly in the browser and shows the last 25 sessions with start, duration, end (normal or **crashed**), last server/shard with region and IP, last place, last ship and jurisdiction.
- At the top are **“Last crash”** and **“Last time”** as cards of their own, the shard name can be copied. Meant for the question after a crash: where was I, on which shard, is the cargo maybe still there?
- Where possible the last place is matched with a place in the cargo ledger (rest stops, jump gates, cities, outposts); a click opens it there.
- Chrome/Edge remember the folder (after reloading “Allow access” once); other browsers choose it through a folder selection field. The logs do not leave your computer.

## [1.8.0] – 2026-11-19

### Added
- **Cargo ledger, repacking:** cargo can be repacked fully or in part into another container size, for example 20 × 1 SCU into 1 × 16 + 1 × 4 SCU. There are only the real sizes 1, 2, 4, 8, 16, 24 and 32 SCU; what does not fit exactly goes into smaller containers. Preview before repacking, undo possible.
- **Free choice of storage place:** under “Storage …” you can link the ledger to a JSON file, for example on a USB stick or in a shared folder; every change is written there, a copy stays in the browser. If the file has been changed elsewhere in the meantime, the ledger asks instead of overwriting. Works in Chrome and Edge; in other browsers there is still JSON export and import.
- **Search results with value** and profit per commodity and per place.

### Fixed
- **Nyx was missing in the cargo ledger.** UEX only marks freight elevators in Nyx at old, closed terminals. Now places with a commodity terminal or freight centre count too: Levski, Pyro Gateway, Stanton Gateway and the four People's Service Stations are in, plus some trading posts in Stanton and Pyro (116 instead of 102 places).

## [1.7.0] – 2026-11-19

### Added
- **Cargo ledger, search:** “Find a commodity in the ledger” shows every station and every ship with this commodity including containers; a click jumps there.
- **Storage value:** value per item, per place, per ship and in total, by the best sell price from this page's data (star-head), otherwise the UEX average. Items without a known sell price (for example ores before refining) are named instead of silently left out.
- **Purchase price (optional)** when booking in, with a profit estimate; items with different purchase prices stay separate.
- **Best sell place** per commodity, with a jump to “All commodities” for all sell places.
- **XLSX export** extended by purchase and sell price, best sell place, value and profit.

## [1.6.0] – 2026-11-18

### Added
- **New tab “Cargo ledger”:** keeps track of which commodity is in which containers at which station or on which of your ships. On the left your ships with a fill bar, on the right all places with a freight elevator by system and planet, in the middle the chosen place with its cargo.
- **Moving** by drag and drop or by click/tap, asking for the amount as a number of containers or SCU; **booking in** and **booking out**.
- **Overload** can be switched per ship (default +1/3 of the cargo hold). Warnings for a full ship, a container that is too big, illegal or volatile goods; they never block.
- **Journal** of every booking with **undo** (button or Ctrl+Z).
- **Saving** in the browser, **JSON export** (can be read back in) and **XLSX export** (stock, ships, journal).
- Master data (places, commodities, ships with cargo hold and container sizes) from the UEX API, embedded in the daily build.

## [1.5.2] – 2026-11-10

### Changed
- **“More tools” now also lists the new ship purchase planner.** The shared files `kopfzeile.py` and `sc_design.py` now apply to five tools.

## [1.5.1] – 2026-11-01

### Changed
- **Comments and docstrings** follow the standard of [situation-report](https://github.com/Jaegerfeld/situation-report): a header block with author, license and purpose in every source file, English docstrings in Google style with `Args`/`Returns`/`Raises`, `#:` comments on constants, one sentence above every JavaScript function of the page. Nothing changes in behaviour.
- New file `CONTRIBUTING.md` with the shared rules of all four SC tools (checks, comments, versions, shared files).

## [1.5.0] – 2026-11-01

### Added
- **Shared design** of all four SC tools in `sc_design.py` (identical in all four repositories, like `kopfzeile.py`): colours for light and dark, fonts (Rajdhani for headings, Exo 2 for text), buttons, input fields, focus frames, delete button style.
- **Phone and tablet:** on narrow screens (below 920 px) tools with several areas show tabs at the top instead of columns side by side; the main content comes first. On touch devices buttons, fields and checkboxes are at least 44 px. No more sideways scrolling at 390 px width; wide tables only scroll inside their frame.
- More compact header on the phone: the one-liner is cut to two lines, “More tools” folds out.

### Fixed
- The cargo hold group (ship, SCU) wraps on narrow screens; before, the page scrolled sideways at phone width.

## [1.4.0] – 2026-11-01

### Added
- **“What's new?”** in the header: shows this changelog in a dialog, with the current version in the title and a link to the file on GitHub. The text is taken from `CHANGELOG.md` at build time and also works in the offline copy. Close it with Esc, a click outside or ✕.

### Changed
- **Uniform header** in all four SC tools (blueprint, Wikelo and trade planner, screenshot reader): kicker, title with version, one-liner, action row (language DE | EN with the active language visible, light/dark, “What's new?”, tool actions, “Load latest build”), a separate row “More tools” with the same targets in the same order, data line. The source is `kopfzeile.py`, identical in all four repositories.

## [1.3.0] – 2026-10-28

### Added
- **Own data:** exports of the [SC Screenshot Reader](https://github.com/Jaegerfeld/StarCitizen-Screenshot-Auswerter) (`auswertung.json`) in the folder `eigene_daten/` – or through `--eigene <Datei|Ordner>` – are mixed into the star-head data during the build: same shop + commodity + kind is replaced, new ones are added, rows “to check” stay out. Routes, commodity overview and the views by place use them; in the commodity detail table and the status line these rows are marked as “own data”.

## [1.2.0] – 2026-10-25

### Changed
- **By sell location / By buy location:** systems as a **multiple choice** (checkboxes Stanton · Pyro · Nyx) instead of a dropdown – for example Pyro and Stanton together. Nothing ticked = all systems.

## [1.1.0] – 2026-10-25

### Changed
- **By sell location / By buy location** are flat, sortable tables (one row per place and commodity, place as the first column) instead of groups to fold out – so you can sort by margin, date and place.
- New filter **Sell location / Buy location** (dropdown) next to search and system; row counter.

## [1.0.0] – 2026-10-25

### Added
- First version of the **SC Trade Planner** (standalone HTML, runs offline), built from the star-head data.
- **Routes:** legal bulk routes (stock to buy ≥ 100 SCU), highest margins overall, illegal routes – with investment and profit per load for the chosen cargo hold (Cutlass Black 46, Freelancer 66, Mercury Star Runner 114 SCU or a value of your own) and a warning if the stock is smaller than the cargo hold.
- **All commodities:** best buy/sell place, margin, stock; search, filter, sorting; details per commodity with all buy and sell places.
- **By sell location / By buy location:** grouped views as in the Excel file.
- **Daily build** through GitHub Actions (05:00 UTC); the button “Load latest build (GitHub)” loads the `data.json` of the last build from Pages instead of star-head directly.
- **Downloads** in the online version: Excel (`SC_Waren_Handelsuebersicht.xlsx`), routes as Markdown, `data.json`.
- `handel_core.py` as the only place for the business logic; the local pipeline `update_starhead.py` uses the same functions (comparison run 25 Oct 2026: route tables and views by place identical).
